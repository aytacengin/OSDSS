"""Backend selection tests; no native libraries or USB devices are used."""

from types import SimpleNamespace
import unittest
from unittest.mock import Mock, patch

from drone_service.transport_backends import USBBackendUnavailable, get_usb_backend


SYSTEM_NAMES = ("usb.backend.libusb1", "usb.backend.openusb", "usb.backend.libusb0")


class TransportBackendTests(unittest.TestCase):
    def modules(self, system=None, packaged=None):
        system = (None, None, None) if system is None else system
        modules = {
            name: SimpleNamespace(get_backend=Mock(return_value=value))
            for name, value in zip(SYSTEM_NAMES, system)
        }
        modules["libusb_package"] = SimpleNamespace(
            get_libusb1_backend=Mock(return_value=packaged))
        return modules

    def test_system_backend_is_preferred_without_loading_the_package(self):
        selected = object()
        modules = self.modules(system=(selected, None, None), packaged=object())
        with patch("drone_service.transport_backends.import_module", side_effect=modules.__getitem__) as load:
            self.assertIs(get_usb_backend(), selected)
        self.assertEqual([call.args[0] for call in load.call_args_list], [SYSTEM_NAMES[0]])
        modules["libusb_package"].get_libusb1_backend.assert_not_called()

    def test_existing_pyusb_system_backend_order_is_preserved(self):
        for position in (1, 2):
            with self.subTest(position=position):
                selected = object()
                systems = [None, None, None]
                systems[position] = selected
                modules = self.modules(system=systems)
                with patch("drone_service.transport_backends.import_module", side_effect=modules.__getitem__) as load:
                    self.assertIs(get_usb_backend(), selected)
                self.assertEqual([call.args[0] for call in load.call_args_list],
                                 list(SYSTEM_NAMES[:position + 1]))

    def test_package_backend_is_used_only_after_system_resolution_fails(self):
        selected = object()
        modules = self.modules(packaged=selected)
        with patch("drone_service.transport_backends.import_module", side_effect=modules.__getitem__) as load:
            self.assertIs(get_usb_backend(), selected)
        self.assertEqual([call.args[0] for call in load.call_args_list],
                         [*SYSTEM_NAMES, "libusb_package"])

    def test_system_load_error_can_fall_back_to_the_packaged_library(self):
        selected = object()
        modules = self.modules(packaged=selected)
        modules[SYSTEM_NAMES[0]].get_backend.side_effect = OSError("missing native dependency")
        with patch("drone_service.transport_backends.import_module", side_effect=modules.__getitem__):
            self.assertIs(get_usb_backend(), selected)

    def test_missing_transport_extra_has_a_clear_error(self):
        error = ImportError("optional package absent")
        with patch("drone_service.transport_backends.import_module", side_effect=error):
            with self.assertRaisesRegex(USBBackendUnavailable, r"\[transport\].*libusb-package") as caught:
                get_usb_backend()
        self.assertIs(caught.exception.__cause__, error)

    def test_empty_package_and_incompatible_native_library_fail_clearly(self):
        for error in (None, OSError("wrong architecture")):
            with self.subTest(error=error):
                modules = self.modules()
                modules["libusb_package"].get_libusb1_backend.side_effect = error
                with patch("drone_service.transport_backends.import_module", side_effect=modules.__getitem__):
                    with self.assertRaisesRegex(USBBackendUnavailable, "compatible native build") as caught:
                        get_usb_backend()
                self.assertIs(caught.exception.__cause__, error)


if __name__ == "__main__":
    unittest.main()
