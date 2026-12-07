"""Direct static download configuration checks; no live requests."""
from pathlib import Path
import unittest
from drone_service.application_updates import CUSTOMER_DOWNLOAD_URL
ROOT = Path(__file__).resolve().parents[1]
class CustomerDownloadTests(unittest.TestCase):
    def test_customer_download_is_a_local_static_file(self):
        route = ROOT / "server/download"
        text = (route / ".htaccess").read_text()
        self.assertEqual(CUSTOMER_DOWNLOAD_URL, "https://djiservicetool.com/api/download/customer.exe")
        self.assertNotIn("RewriteRule", text)
        self.assertNotIn("github.com", text)
        self.assertFalse((route / "customer.php").exists())
        self.assertIn('filename=customer.exe', text)
        self.assertIn('no-cache, must-revalidate', text)
if __name__ == '__main__':
    unittest.main()
