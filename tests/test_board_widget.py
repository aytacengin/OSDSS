"""Headless widget integration tests; no physical desktop is controlled."""
import os
os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
import unittest
import importlib.util
import math

if importlib.util.find_spec("PySide6") is not None:
    from PySide6.QtCore import Qt, QPointF, QPoint
    from PySide6.QtGui import QColor, QWheelEvent
    from PySide6.QtTest import QTest
    from PySide6.QtWidgets import QApplication, QPushButton
    from drone_service.board_widget import BoardWidget, _source_paths, _pad_path
else:
    BoardWidget = None

from drone_service.board_model import BoardModel
from test_board_model import model_fixture


@unittest.skipIf(BoardWidget is None, "Install the optional board-ui dependencies")
class BoardWidgetTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.app = QApplication.instance() or QApplication([])

    def setUp(self):
        self.widget = BoardWidget(language="tr")
        self.widget.resize(1100, 700)
        self.widget.load_model(BoardModel(model_fixture()))
        self.widget.show()
        self.app.processEvents()
        self.widget.fit_board()
        self.app.processEvents()

    def tearDown(self):
        self.widget.close()
        self.widget.deleteLater()
        self.app.processEvents()

    def test_click_pin_emits_relationships(self):
        observed = []
        self.widget.selection_changed.connect(observed.append)
        item = self.widget._pin_items["pin:0"]
        point = self.widget.view.mapFromScene(item.scenePos())
        QTest.mouseClick(self.widget.view.viewport(), Qt.MouseButton.LeftButton, pos=point)
        self.assertEqual(self.widget.selection["kind"], "pin")
        self.assertEqual(self.widget.selection["pin"]["id"], "pin:0")
        self.assertEqual(observed[-1]["component_ids"], [1, 2])
        self.assertFalse(self.widget._links.path().isEmpty())

    def test_component_label_click_keeps_net_groups_distinct(self):
        self.widget.label_mode.setCurrentIndex(self.widget.label_mode.findData("always"))
        item = self.widget._component_items[1]
        point = self.widget.view.mapFromScene(item.mapToScene(item.boundingRect().center()))
        QTest.mouseClick(self.widget.view.viewport(), Qt.MouseButton.LeftButton, pos=point)
        self.assertEqual(self.widget.selection["kind"], "component")
        self.assertEqual({n["id"] for n in self.widget.selection["nets"]}, {7, 8})

    def test_auto_labels_leave_overview_clear_and_selection_remains_identifiable(self):
        self.assertEqual(self.widget.label_mode.currentData(), "auto")
        self.assertTrue(all(not item.isVisible() for item in self.widget._component_items.values()))
        self.widget.select_component(1)
        self.assertTrue(self.widget._component_items[1].isVisible())
        self.assertFalse(self.widget._component_items[2].isVisible())
        self.widget.clear_selection()
        self.assertFalse(self.widget._component_items[1].isVisible())

    def test_hover_reveals_component_and_off_mode_overrides_it(self):
        self.widget._hover("pin", "pin:0")
        self.assertTrue(self.widget._component_items[1].isVisible())
        self.widget.label_mode.setCurrentIndex(self.widget.label_mode.findData("off"))
        self.assertFalse(self.widget._component_items[1].isVisible())

    def test_label_screen_size_does_not_grow_with_zoom(self):
        self.widget.label_mode.setCurrentIndex(self.widget.label_mode.findData("always"))
        item = self.widget._component_items[1]
        before = self.widget.view.viewportTransform().mapRect(item.sceneBoundingRect()).height()
        self.widget.view.scale(8, 8)
        self.widget._zoom_changed()
        after = self.widget.view.viewportTransform().mapRect(item.sceneBoundingRect()).height()
        self.assertAlmostEqual(before, after, places=5)
        self.assertLess(after, 30)

    def test_pin_markers_stay_small_at_high_zoom_and_remain_clickable(self):
        pin = self.widget._pin_items["pin:0"]
        position = pin.scenePos()
        self.widget.label_mode.setCurrentIndex(self.widget.label_mode.findData("off"))

        def screen_size():
            return pin.deviceTransform(self.widget.view.viewportTransform()).mapRect(pin.boundingRect()).size()

        normal = screen_size()
        self.assertLessEqual(normal.width(), 4.1)
        self.assertLessEqual(normal.height(), 4.1)
        for factor in (8, 16, .01):
            self.widget.view.scale(factor, factor)
            self.widget._zoom_changed()
            self.widget.view.centerOn(position)
            self.app.processEvents()
            self.assertAlmostEqual(screen_size().width(), normal.width(), places=5)
            self.assertEqual(pin.scenePos(), position)
        self.widget.view.scale(100, 100)
        self.widget._zoom_changed()
        self.widget.view.centerOn(position)
        self.app.processEvents()
        point = self.widget.view.mapFromScene(position)
        QTest.mouseClick(self.widget.view.viewport(), Qt.MouseButton.LeftButton, pos=point)
        self.assertEqual(self.widget.selection["pin"]["id"], "pin:0")
        self.assertEqual(self.widget.selection["component_ids"], [1, 2])
        selected = screen_size()
        self.assertGreater(selected.width(), normal.width())
        self.assertLessEqual(selected.width(), 6)
        self.assertLessEqual(selected.height(), 6)
        self.widget.view.scale(10, 10)
        self.widget._zoom_changed()
        self.assertAlmostEqual(screen_size().width(), selected.width(), places=5)
        self.assertEqual(pin.scenePos(), position)
        self.widget.clear_selection()
        self.assertAlmostEqual(screen_size().width(), normal.width(), places=5)

    def test_fit_after_layout_and_resize_uses_the_real_viewport(self):
        self.widget.resize(1400, 950)
        self.app.processEvents()
        self.app.processEvents()
        projected = self.widget.view.mapFromScene(self.widget.scene.sceneRect()).boundingRect()
        viewport = self.widget.view.viewport().rect()
        self.assertGreater(max(projected.width() / viewport.width(), projected.height() / viewport.height()), 0.95)
        self.assertLessEqual(projected.width(), viewport.width() + 2)
        self.assertLessEqual(projected.height(), viewport.height() + 2)

    def test_layer_checkbox_updates_scene_without_hiding_unknown_pins(self):
        self.widget.view_mode.setCurrentIndex(self.widget.view_mode.findData("routing"))
        row = self.widget.layer_list.item(0)
        row.setCheckState(Qt.CheckState.Unchecked)
        layer = row.data(Qt.ItemDataRole.UserRole)
        self.assertFalse(self.widget._layer_items[layer].isVisible())
        self.assertTrue(self.widget._pin_items["pin:0"].isVisible())
        self.widget.set_layer_visible(layer, True)
        self.assertEqual(row.checkState(), Qt.CheckState.Checked)
        self.assertTrue(self.widget._layer_items[layer].isVisible())

    def test_quarter_turns_preserve_source_selection_hittest_and_fit(self):
        self.widget.label_mode.setCurrentIndex(self.widget.label_mode.findData("off"))
        pin = self.widget._pin_items["pin:0"]
        original_position = QPointF(pin.scenePos())
        self.widget.select_pin("pin:0")
        for angle in (90, 180, 270, 0):
            with self.subTest(angle=angle):
                self.widget.rotate_right_button.click()
                self.app.processEvents()
                self.assertEqual(self.widget.rotation_degrees, angle)
                self.assertEqual(pin.scenePos(), original_position)
                self.assertEqual(self.widget.selection["pin"]["id"], "pin:0")
                for mode in ("routing", "assembly"):
                    self.widget.view_mode.setCurrentIndex(self.widget.view_mode.findData(mode))
                    self.widget.fit_board()
                    self.assertEqual(self.widget.rotation_degrees, angle)
                projected = self.widget.view.mapFromScene(self.widget.scene.sceneRect()).boundingRect()
                viewport = self.widget.view.viewport().rect()
                self.assertLessEqual(projected.width(), viewport.width() + 2)
                self.assertLessEqual(projected.height(), viewport.height() + 2)
                point = self.widget.view.mapFromScene(original_position)
                self.widget.clear_selection()
                QTest.mouseClick(self.widget.view.viewport(), Qt.MouseButton.LeftButton, pos=point)
                self.assertEqual(self.widget.selection["pin"]["id"], "pin:0")
                self.assertEqual(self.widget.selection["component_ids"], [1, 2])
        self.widget.rotate_left_button.click()
        self.assertEqual(self.widget.rotation_degrees, 270)
        with self.assertRaises(ValueError):
            self.widget.load_file("missing-rotation-test.pcb")
        self.assertEqual(self.widget.rotation_degrees, 270)
        self.widget.load_model(BoardModel(model_fixture()))
        self.assertEqual(self.widget.rotation_degrees, 0)
        self.assertAlmostEqual(self.widget.view.transform().m12(), 0)

    def test_rotated_view_keeps_wheel_zoom_and_upright_label_size(self):
        self.widget.label_mode.setCurrentIndex(self.widget.label_mode.findData("always"))
        self.widget.rotate_right()
        self.app.processEvents()
        item = self.widget._component_items[1]
        device = item.deviceTransform(self.widget.view.viewportTransform())
        self.assertAlmostEqual(device.m12(), 0, places=5)
        self.assertAlmostEqual(device.m21(), 0, places=5)
        self.assertGreater(device.m11(), 0)
        before = device.mapRect(item.boundingRect()).size()
        transform = self.widget.view.transform()
        old_scale = math.hypot(transform.m11(), transform.m12())
        point = self.widget.view.viewport().rect().center()
        event = QWheelEvent(QPointF(point), QPointF(self.widget.view.viewport().mapToGlobal(point)),
                            QPoint(0, 0), QPoint(0, 120), Qt.MouseButton.NoButton,
                            Qt.KeyboardModifier.NoModifier, Qt.ScrollPhase.NoScrollPhase, False)
        QApplication.sendEvent(self.widget.view.viewport(), event)
        self.app.processEvents()
        transform = self.widget.view.transform()
        self.assertGreater(math.hypot(transform.m11(), transform.m12()), old_scale)
        after = item.deviceTransform(self.widget.view.viewportTransform()).mapRect(item.boundingRect()).size()
        self.assertAlmostEqual(before.width(), after.width(), places=5)
        self.assertAlmostEqual(before.height(), after.height(), places=5)
        point = self.widget.view.mapFromScene(item.mapToScene(item.boundingRect().center()))
        QTest.mouseClick(self.widget.view.viewport(), Qt.MouseButton.LeftButton, pos=point)
        self.assertEqual(self.widget.selection["component"]["id"], 1)

    def test_assembly_uses_actual_body_and_pad_geometry_and_routes_on_request(self):
        source = model_fixture()
        points = [(-30, -20), (30, -20), (30, 0), (-30, 0), (-30, -20)]
        source["components"][0]["body_geometry"] = {"included": True, "arcs": [], "lines": [
            {"layer": 17, "x1_mil": a[0], "y1_mil": a[1], "x2_mil": b[0], "y2_mil": b[1]}
            for a, b in zip(points, points[1:])]}
        source["pins"][0]["pad_geometry"] = {"width_mil": 4, "height_mil": 8,
            "shape": "rectangle", "rotation_degrees": 90, "drill_mil": 0}
        self.widget.load_model(BoardModel(source))
        self.app.processEvents()
        self.assertEqual(self.widget.view_mode.currentData(), "assembly")
        self.assertFalse(self.widget._layer_items[1].isVisible())
        self.assertTrue(self.widget._body_items[1][0].isVisible())
        self.assertTrue(self.widget._pad_items["pin:0"].isVisible())
        self.assertFalse(self.widget._pin_items["pin:0"].isVisible())
        pad = self.widget._pad_items["pin:0"]
        self.assertAlmostEqual(pad.path().boundingRect().width(), 8)
        self.assertAlmostEqual(pad.path().boundingRect().height(), 4)
        self.assertEqual(pad.scenePos(), QPointF(-20, -10))
        point = self.widget.view.mapFromScene(QPointF(0, -10))
        QTest.mouseClick(self.widget.view.viewport(), Qt.MouseButton.LeftButton, pos=point)
        self.assertEqual(self.widget.selection["kind"], "component")
        self.assertEqual({net["id"] for net in self.widget.selection["nets"]}, {7, 8})
        point = self.widget.view.mapFromScene(pad.scenePos())
        QTest.mouseClick(self.widget.view.viewport(), Qt.MouseButton.LeftButton, pos=point)
        self.assertEqual(self.widget.selection["pin"]["id"], "pin:0")
        self.widget.view_mode.setCurrentIndex(self.widget.view_mode.findData("routing"))
        self.assertTrue(self.widget._layer_items[1].isVisible())
        self.assertFalse(self.widget._body_items[1][0].isVisible())
        self.assertFalse(pad.isVisible())
        self.assertTrue(self.widget._pin_items["pin:0"].isVisible())
        self.assertEqual(self.widget.selection["pin"]["id"], "pin:0")

    def test_source_outline_fill_preserves_holes_and_does_not_fill_open_strokes(self):
        lines = []
        for points in ([(-50, -50), (50, -50), (50, 50), (-50, 50), (-50, -50)],
                       [(-10, -10), (10, -10), (10, 10), (-10, 10), (-10, -10)]):
            lines.extend({"x1_mil": a[0], "y1_mil": a[1], "x2_mil": b[0], "y2_mil": b[1]}
                         for a, b in zip(points, points[1:]))
        strokes, closed = _source_paths({"lines": lines})
        self.assertTrue(closed.contains(QPointF(30, 0)))
        self.assertFalse(closed.contains(QPointF(0, 0)))
        self.assertFalse(strokes.isEmpty())
        _, open_shape = _source_paths({"lines": lines[:3]})
        self.assertTrue(open_shape.isEmpty())

    def test_pad_rotation_preserves_source_counterclockwise_direction(self):
        path = _pad_path({"width_mil": 4, "height_mil": 8, "shape": "rectangle",
                          "rotation_degrees": 45, "drill_mil": 0})
        self.assertTrue(path.contains(QPointF(2.5, 2.5)))
        self.assertFalse(path.contains(QPointF(2.5, -2.5)))

    def test_short_viewport_keeps_controls_readable_and_reachable_without_growing_host(self):
        self.widget.search.setText("R1")
        self.widget.resize(1100, 280)
        self.app.processEvents()
        self.app.processEvents()
        scroll = self.widget.controls_scroll
        self.assertEqual(self.widget.height(), 280)
        self.assertGreaterEqual(self.widget.search.width(), 120)
        self.assertGreater(self.widget.label_mode.geometry().top(), self.widget.search.geometry().bottom())
        self.assertGreater(scroll.verticalScrollBar().maximum(), 0)
        self.assertGreaterEqual(self.widget.results.height(), 72)
        self.assertGreaterEqual(self.widget.layer_list.height(), 96)
        self.assertGreaterEqual(self.widget.details.height(), 128)
        buttons = scroll.widget().findChildren(QPushButton)
        self.assertEqual(len(buttons), 2)
        for button in buttons:
            self.assertGreaterEqual(button.height(), button.minimumSizeHint().height())
            scroll.ensureWidgetVisible(button)
            self.app.processEvents()
            self.assertTrue(scroll.viewport().rect().intersects(button.rect().translated(button.mapTo(scroll.viewport(), button.rect().topLeft()))))
        scroll.verticalScrollBar().setValue(scroll.verticalScrollBar().maximum())
        self.app.processEvents()
        details_bottom = self.widget.details.mapTo(scroll.viewport(), self.widget.details.rect().bottomLeft()).y()
        self.assertLessEqual(details_bottom, scroll.viewport().height())
        self.assertGreater(details_bottom, 0)
        viewport = self.widget.view.viewport().rect()
        self.assertGreater(viewport.width(), 400)
        self.assertGreater(viewport.height(), 50)
        projected = self.widget.view.mapFromScene(self.widget.scene.sceneRect()).boundingRect()
        self.assertLessEqual(projected.width(), viewport.width() + 2)
        self.assertLessEqual(projected.height(), viewport.height() + 2)

    def test_empty_search_does_not_reserve_sidebar_space_and_matching_results_return(self):
        self.assertFalse(self.widget.results.isVisible())
        self.assertLessEqual(self.widget.controls_scroll.width(), 230)
        self.assertGreater(self.widget.view.viewport().width(), self.widget.width() * .7)
        self.widget.search.setText("R1")
        self.app.processEvents()
        self.assertTrue(self.widget.results.isVisible())
        self.assertEqual(self.widget.results.count(), 2)
        self.widget.search.setText("no-such-component")
        self.app.processEvents()
        self.assertFalse(self.widget.results.isVisible())
        self.assertEqual(self.widget.status.text(), self.widget.words[12])
        self.widget.search.clear()
        self.assertFalse(self.widget.results.isVisible())
        self.assertEqual(self.widget.status.text(), self.widget.words[9])

    def test_light_canvas_drawing_and_selection_roles_keep_visible_contrast(self):
        def luminance(color):
            channels = [color.redF(), color.greenF(), color.blueF()]
            linear = [v / 12.92 if v <= .04045 else ((v + .055) / 1.055) ** 2.4 for v in channels]
            return sum(v * weight for v, weight in zip(linear, (.2126, .7152, .0722)))

        background = self.widget.view.backgroundBrush().color()
        self.assertGreater(luminance(background), .8)

        def contrast(color, surface=background):
            a, b = sorted((luminance(color), luminance(surface)))
            return (b + .05) / (a + .05)

        for item in self.widget._layer_items.values():
            self.assertGreaterEqual(contrast(item.pen().color()), 3)
        for index in range(self.widget.layer_list.count()):
            self.assertGreaterEqual(contrast(self.widget.layer_list.item(index).foreground().color(), QColor("white")), 4.5)
        pin = self.widget._pin_items["pin:0"]
        normal_pin = pin.brush().color()
        normal_label = self.widget._component_items[1].brush().color()
        self.assertGreaterEqual(contrast(normal_pin), 3)
        self.assertGreaterEqual(contrast(pin.pen().color()), 3)
        self.assertGreaterEqual(contrast(normal_label), 4.5)
        self.widget.select_pin("pin:0")
        self.assertNotEqual(pin.brush().color(), normal_pin)
        self.assertGreaterEqual(contrast(pin.brush().color()), 3)
        self.assertGreaterEqual(contrast(self.widget._links.pen().color()), 3)
        self.assertEqual(self.widget._links.pen().style(), Qt.PenStyle.DashLine)
        self.assertGreaterEqual(contrast(self.widget._component_items[1].brush().color()), 4.5)
        self.widget.clear_selection()
        self.assertEqual(pin.brush().color(), normal_pin)
        self.assertEqual(self.widget._component_items[1].brush().color(), normal_label)

    def test_search_and_pin_list_drive_selection(self):
        self.widget.search.setText("R1")
        self.assertEqual(self.widget.results.count(), 2)
        self.widget._result_pick(self.widget.results.item(0))
        row = self.widget.details.topLevelItem(0).child(0)
        self.widget._detail_pick(row, 0)
        self.assertEqual(self.widget.selection["kind"], "pin")

    def test_clear_reload_and_failed_file_load_preserve_valid_state(self):
        self.widget.select_component(1)
        self.widget.clear_selection()
        self.assertTrue(self.widget._links.path().isEmpty())
        with self.assertRaises(ValueError):
            self.widget.load_file("missing-test-board.pcb")
        self.assertIsNotNone(self.widget.model)
        self.widget.load_model(BoardModel(model_fixture()))
        self.widget.select_pin("pin:3")
        self.assertEqual(self.widget.selection["links"], [])
        self.widget.show_links.setChecked(False)
        self.assertFalse(self.widget._links.isVisible())
