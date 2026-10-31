"""Check the network access contract without starting a Jupyter server."""

from pathlib import Path
import runpy
import unittest

from jupyter_server.serverapp import ServerApp
from traitlets.config import Config


CONFIG = Path(__file__).with_name("jupyter_server_config.py")


class ServerConfigTests(unittest.TestCase):
    def setUp(self):
        self.config = Config()
        runpy.run_path(str(CONFIG), init_globals={"c": self.config})
        self.server = ServerApp(config=self.config)

    def test_fixed_network_binding_allows_remote_host_headers(self):
        self.assertEqual(self.server.ip, "0.0.0.0")
        self.assertEqual(self.server.port, 8899)
        self.assertEqual(self.server.port_retries, 0)
        self.assertTrue(self.server.allow_remote_access)
        self.assertFalse(self.server.open_browser)

    def test_authentication_remains_disabled(self):
        self.assertEqual(self.config.IdentityProvider.token, "")
        self.assertEqual(self.config.PasswordIdentityProvider.hashed_password, "")

    def test_browser_protections_remain_enabled(self):
        self.assertFalse(self.server.disable_check_xsrf)
        self.assertEqual(self.server.allow_origin, "")
        self.assertEqual(self.server.allow_origin_pat, "")


if __name__ == "__main__":
    unittest.main()
