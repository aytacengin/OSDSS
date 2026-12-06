import copy
import unittest

from drone_service.board_model import BoardModel


def model_fixture():
    def pin(component, name, x, y, net, resolved=True):
        return {"component_id": component, "name": name, "x_mil": x, "y_mil": y,
                "net_id": net, "net_name": "GND" if net in (7, 8) else None,
                "net_resolved": resolved, "side": "unknown"}
    return {"filename": "synthetic.pcb", "components": [
        {"id": 1, "reference": "R1", "labels": [], "side": "unknown"},
        {"id": 2, "reference": "U1", "labels": [], "side": "unknown"},
        {"id": 3, "reference": "R1", "labels": [], "side": "unknown"},
        {"id": 4, "reference": "NO_PINS", "labels": [], "side": "unknown"}],
        "pins": [pin(1, "1", -20, -10, 7), pin(1, "2", 20, -10, 8),
                 pin(2, "1", -20, 30, 7), pin(2, "2", 20, 30, 999, False),
                 pin(2, "3", 40, 30, 0), pin(3, "1", 40, -10, 0),
                 pin(3, "2", 60, -10, 8)],
        "nets": [{"id": 7, "name": "GND"}, {"id": 8, "name": "GND"}, {"id": 0, "name": "unassigned"}],
        "test_pads": [{"name": "TP1", "x_mil": -40, "y_mil": 30, "net_id": 7,
                       "net_name": "GND", "net_resolved": True, "side": "unknown"}],
        "geometry": {"included": True,
            "lines": [{"layer": 1, "x1_mil": -50, "y1_mil": -30, "x2_mil": 70, "y2_mil": -30},
                      {"layer": 16, "x1_mil": -50, "y1_mil": 50, "x2_mil": 70, "y2_mil": 50}],
            "arcs": [{"layer": 28, "x_mil": 0, "y_mil": 0, "radius_mil": 60,
                      "start_degrees": 0, "end_degrees": 90}]}}


class BoardModelTests(unittest.TestCase):
    def setUp(self):
        self.model = BoardModel(model_fixture())

    def test_pin_selects_exact_net_and_test_pad(self):
        selection = self.model.select_pin("pin:0")
        self.assertEqual(selection["pin_ids"], ["pin:0", "pin:2", "pad:0"])
        self.assertEqual(selection["component_ids"], [1, 2])
        self.assertEqual({edge["from_pin"] for edge in selection["links"]}, {"pin:0"})

    def test_identical_net_names_do_not_merge_ids(self):
        self.assertEqual(self.model.select_net(8)["pin_ids"], ["pin:1", "pin:6"])

    def test_zero_and_unresolved_pins_have_no_connections(self):
        for identifier in ("pin:3", "pin:4", "pin:5"):
            selection = self.model.select_pin(identifier)
            self.assertEqual(selection["links"], [])
            self.assertEqual(selection["pin_ids"], [identifier])
        self.assertEqual(self.model.select_net(0)["links"], [])

    def test_component_does_not_short_its_different_nets(self):
        result = self.model.select_component(1)
        self.assertEqual({n["id"] for n in result["nets"]}, {7, 8})
        for edge in result["links"]:
            self.assertEqual(self.model.pins[edge["from_pin"]]["net_id"], self.model.pins[edge["to_pin"]]["net_id"])

    def test_duplicate_component_references_remain_distinct(self):
        result = self.model.search("R1")
        self.assertEqual({c["id"] for c in result["items"]}, {1, 3})
        self.assertEqual(self.model.select_component(3)["own_pin_ids"], ["pin:5", "pin:6"])

    def test_layer_switch_only_filters_geometry(self):
        self.model.set_layer_visible(1, False)
        self.assertEqual([x["layer"] for x in self.model.geometry()["lines"]], [16])
        self.assertEqual(self.model.select_pin("pin:0")["pin_ids"], ["pin:0", "pin:2", "pad:0"])
        self.model.set_layer_visible(1, True)
        self.assertEqual(len(self.model.geometry()["lines"]), 2)

    def test_no_pins_has_no_invented_position_or_connections(self):
        selection = self.model.select_component(4)
        self.assertEqual(selection["links"], [])
        self.assertEqual(selection["own_pin_ids"], [])
        self.assertEqual(self.model.component_geometry(4), {"lines": [], "arcs": []})

    def test_component_source_geometry_is_returned_without_inference_or_mutation(self):
        source = model_fixture()
        geometry = {"included": True, "lines": [{"layer": 17, "x1_mil": 1, "y1_mil": 2,
                    "x2_mil": 3, "y2_mil": 4}], "arcs": []}
        source["components"][0]["body_geometry"] = geometry
        model = BoardModel(source)
        self.assertEqual(model.component_geometry(1), geometry)
        model.component_geometry(1)["lines"].clear()
        self.assertEqual(len(model.component_geometry(1)["lines"]), 1)

    def test_invalid_selection_and_layer_are_explicit(self):
        for function, args in ((self.model.select_pin, ("missing",)),
                               (self.model.select_component, (99,)),
                               (self.model.select_net, (999,)),
                               (self.model.set_layer_visible, (99, True)),
                               (self.model.set_layer_visible, (1, "yes"))):
            with self.assertRaises(ValueError):
                function(*args)
        with self.assertRaises(ValueError):
            self.model.select_net(8, anchor_pin="pin:0")

    def test_source_and_returned_selections_are_independent(self):
        source = model_fixture()
        model = BoardModel(source)
        source["components"][0]["reference"] = "changed"
        selection = model.select_component(1)
        selection["component"]["reference"] = "also changed"
        self.assertEqual(model.select_component(1)["component"]["reference"], "R1")

    def test_search_reports_truncation_and_requires_geometry(self):
        result = self.model.search("GND", limit=1)
        self.assertEqual((len(result["items"]), result["total"]), (1, 2))
        source = model_fixture()
        source["geometry"]["included"] = False
        with self.assertRaises(ValueError):
            BoardModel(source)
