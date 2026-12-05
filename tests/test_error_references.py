import unittest
from drone_service import load_profile
from drone_service.profiles import reference_catalog


class CameraErrorReferenceTests(unittest.TestCase):
    def test_10016_metadata_does_not_enable_hardware_or_transfer_to_mini4k(self):
        review = reference_catalog()['error_10016_review']
        routes = {row['model_code']: row for row in review['model_routes']}
        self.assertEqual(set(routes), {'WM231', 'WM232', 'WM162', 'WA140'})
        for row in routes.values():
            profile = load_profile(row['profile_id'])
            self.assertEqual(profile.model_code, row['model_code'])
            cap = profile.capability('gimbal_errors', 'clear_after_repair')
            self.assertEqual(cap.status, 'planned')
            self.assertFalse(cap.verified_for('any-firmware'))
            self.assertEqual(cap.firmware_versions, ())
        self.assertEqual(load_profile('mini-4k').capability('gimbal_errors', 'clear_after_repair').reference.state, 'unmapped')
        self.assertFalse(routes['WM162']['source_live_flag'])
        self.assertTrue(routes['WA140']['source_live_flag'])


if __name__ == '__main__':
    unittest.main()
