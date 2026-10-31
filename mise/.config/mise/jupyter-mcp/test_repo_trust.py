"""Exercise the repo trust hooks with real in-memory notebook signatures."""

import os
from pathlib import Path
import runpy
import tempfile
import unittest
from unittest.mock import patch

from nbformat import v4
from nbformat.sign import MemorySignatureStore, NotebookNotary
from tornado.web import HTTPError
from traitlets.config import Config


CONFIG = Path(__file__).with_name("jupyter_server_config.py")


class RepoTrustTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(prefix="jupyter-trust-", dir="/tmp/opencode")
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.repo = self.root / "repository with spaces"
        self.repo.mkdir()
        self.outside = self.root / "outside"
        self.outside.mkdir()
        self.config = Config()
        runpy.run_path(str(CONFIG), init_globals={"c": self.config})
        manager_class = self.config.ServerApp.contents_manager_class
        self.assertIsInstance(manager_class, type)
        self.notary = self.enterContext(NotebookNotary(
            data_dir=str(self.root / "notary"), secret=b"test-only-signing-key",
            store_factory=MemorySignatureStore,
        ))
        self.manager = manager_class(root_dir=str(self.repo), notary=self.notary)
        self.environment = self.enterContext(patch.dict(os.environ, {}, clear=False))
        self.environment.pop("JUPYTER_MCP_TRUSTED_ROOT", None)

    def notebook(self):
        return v4.new_notebook(cells=[v4.new_code_cell(
            "figure", outputs=[v4.new_output(
                "display_data", data={"text/html": "<script>window.example = 1;</script>"},
            )],
        )])

    def enable_trust(self):
        self.environment["JUPYTER_MCP_TRUSTED_ROOT"] = str(self.repo)

    def test_unsigned_output_stays_untrusted_without_opt_in(self):
        notebook = self.notebook()
        self.manager.mark_trusted_cells(notebook, "analysis.ipynb")
        self.assertFalse(notebook.cells[0].metadata.trusted)
        self.manager.check_and_sign(notebook, "analysis.ipynb")
        self.assertFalse(self.notary.check_signature(notebook))

    def test_unsigned_output_is_trusted_on_load_inside_opted_in_repo(self):
        self.enable_trust()
        notebook = self.notebook()
        self.assertFalse(self.notary.check_signature(notebook))
        self.manager.mark_trusted_cells(notebook, "experiments/analysis.ipynb")
        self.assertTrue(notebook.cells[0].metadata.trusted)

    def test_external_edit_is_trusted_when_loaded_again(self):
        self.enable_trust()
        notebook = self.notebook()
        self.manager.check_and_sign(notebook, "analysis.ipynb")
        notebook.cells[0].outputs[0].data["text/html"] = "<script>window.example = 2;</script>"
        self.assertFalse(self.notary.check_signature(notebook))
        self.manager.mark_trusted_cells(notebook, "analysis.ipynb")
        self.assertTrue(notebook.cells[0].metadata.trusted)

    def test_untrusted_outputs_are_signed_on_save_inside_repo(self):
        self.enable_trust()
        notebook = self.notebook()
        notebook.cells[0].metadata.trusted = False
        self.manager.check_and_sign(notebook, "analysis.ipynb")
        self.assertTrue(self.notary.check_signature(notebook))

    def test_symlink_outside_repo_does_not_grant_trust(self):
        self.enable_trust()
        (self.repo / "escape").symlink_to(self.outside, target_is_directory=True)
        self.assert_normal_policy("escape/analysis.ipynb")

    def test_symlink_to_a_file_outside_repo_does_not_grant_trust(self):
        (self.repo / "linked.ipynb").symlink_to(self.outside / "analysis.ipynb")
        self.enable_trust()
        self.assert_normal_policy("linked.ipynb")

    def test_sibling_directory_with_same_prefix_does_not_grant_trust(self):
        sibling = self.repo.with_name(self.repo.name + "-other")
        sibling.mkdir()
        (self.repo / "escape").symlink_to(sibling, target_is_directory=True)
        self.enable_trust()
        self.assert_normal_policy("escape/analysis.ipynb")

    def test_mismatched_server_root_does_not_grant_trust(self):
        self.environment["JUPYTER_MCP_TRUSTED_ROOT"] = str(self.outside)
        self.assert_normal_policy("analysis.ipynb")

    def test_relative_trusted_root_is_not_accepted(self):
        self.environment["JUPYTER_MCP_TRUSTED_ROOT"] = "."
        self.assert_normal_policy("analysis.ipynb")

    def test_missing_path_uses_normal_policy(self):
        self.enable_trust()
        self.assert_normal_policy("")

    def test_parent_traversal_is_rejected(self):
        self.enable_trust()
        with self.assertRaises(HTTPError):
            self.manager.mark_trusted_cells(self.notebook(), "../outside/analysis.ipynb")

    def test_default_policy_still_recognizes_valid_signatures(self):
        notebook = self.notebook()
        self.notary.sign(notebook)
        self.manager.mark_trusted_cells(notebook, "analysis.ipynb")
        self.assertTrue(notebook.cells[0].metadata.trusted)

    def assert_normal_policy(self, path):
        notebook = self.notebook()
        self.manager.mark_trusted_cells(notebook, path)
        self.assertFalse(notebook.cells[0].metadata.trusted)
        self.manager.check_and_sign(notebook, path)
        self.assertFalse(self.notary.check_signature(notebook))


if __name__ == "__main__":
    unittest.main()
