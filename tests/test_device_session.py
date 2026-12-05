import unittest

from drone_service import load_profile
from drone_service.device_session import ConnectionObservation, DeviceIdentity, DeviceMode, DeviceSession, SessionError
from drone_service.transport import Endpoint


class DeviceSessionTests(unittest.TestCase):
    def setUp(self):
        self.identity = DeviceIdentity("WA234", "synthetic-device-A", "synthetic-root/port-2")
        self.session = DeviceSession(load_profile("air-3s"), self.identity)

    def observation(self, generation=1, locator="USB address 17", identity=None, mode=DeviceMode.NORMAL, kind="libusb"):
        identity = identity or self.identity
        return ConnectionObservation(identity, Endpoint(kind, locator, identity.topology), mode, generation,
                                     "synthetic corroborated device identity", "synthetic independent mode observation")

    def test_new_address_and_transport_keep_physical_identity(self):
        self.session.reconnect((self.observation(),))
        self.session.expect_reconnect(DeviceMode.FACTORY)
        self.assertFalse(self.session.ready)
        self.session.reconnect((self.observation(2, "COM7", mode=DeviceMode.FACTORY, kind="serial"),))
        self.assertEqual(self.session.require_ready(DeviceMode.FACTORY).endpoint.locator, "COM7")
        self.assertEqual(self.session.profile.capability("device_modes", "enter_factory").status, "planned")

    def test_same_locator_different_device_is_rejected(self):
        other = DeviceIdentity("WA234", "synthetic-device-B", self.identity.topology)
        with self.assertRaises(SessionError):
            self.session.reconnect((self.observation(identity=other),))
        self.assertFalse(self.session.ready)

    def test_same_id_on_different_topology_needs_reselection(self):
        moved = DeviceIdentity("WA234", self.identity.device_id, "different-root/port-9")
        with self.assertRaises(SessionError):
            self.session.reconnect((self.observation(identity=moved),))

    def test_duplicate_matches_are_ambiguous(self):
        with self.assertRaises(SessionError):
            self.session.reconnect((self.observation(locator="COM3"), self.observation(locator="COM7")))

    def test_stale_and_mixed_discovery_results_are_rejected(self):
        self.session.reconnect((self.observation(),))
        with self.assertRaises(SessionError):
            self.session.reconnect((self.observation(),))
        self.assertFalse(self.session.ready)
        with self.assertRaises(SessionError):
            self.session.reconnect((self.observation(2), self.observation(3)))

    def test_reconnection_does_not_prove_mode_transition(self):
        self.session.reconnect((self.observation(),))
        self.session.expect_reconnect(DeviceMode.FACTORY)
        with self.assertRaises(SessionError):
            self.session.reconnect((self.observation(2),))
        self.assertFalse(self.session.ready)
        self.session.reconnect((self.observation(3, mode=DeviceMode.FACTORY),))
        self.assertTrue(self.session.ready)

    def test_unknown_mode_is_not_ready(self):
        self.session.reconnect((self.observation(mode=DeviceMode.UNKNOWN),))
        with self.assertRaises(SessionError):
            self.session.require_ready()

    def test_disconnect_invalidates_previous_observation(self):
        self.session.reconnect((self.observation(),))
        self.session.disconnect()
        self.assertIsNone(self.session.observation)
        with self.assertRaises(SessionError):
            self.session.require_ready()

    def test_missing_identity_and_mode_evidence_are_rejected(self):
        with self.assertRaises(SessionError):
            DeviceIdentity("WA234", "", "port")
        with self.assertRaises(SessionError):
            ConnectionObservation(self.identity, Endpoint("serial", "COM3", self.identity.topology),
                                  DeviceMode.FACTORY, 1, "identity", "")

    def test_profile_must_match_identity(self):
        with self.assertRaises(SessionError):
            DeviceSession(load_profile("mini-3-pro"), self.identity)

    def test_mode_requirement_does_not_accept_other_observed_mode(self):
        self.session.reconnect((self.observation(),))
        with self.assertRaises(SessionError):
            self.session.require_ready(DeviceMode.FACTORY)


if __name__ == "__main__":
    unittest.main()
