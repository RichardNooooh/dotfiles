import os
from pathlib import Path

from jupyter_server.services.contents.largefilemanager import AsyncLargeFileManager


class RepoTrustContentsManager(AsyncLargeFileManager):
    """Opt in to trusting notebook outputs only inside this server's repo root."""

    def _trusts_repo_path(self, path):
        configured_root = os.environ.get("JUPYTER_MCP_TRUSTED_ROOT", "")
        if not path or not configured_root or not Path(configured_root).is_absolute():
            return False
        trusted_root = Path(configured_root).resolve()
        if trusted_root != Path(self.root_dir).resolve():
            return False
        # Resolve symlinks, not just the textual prefix of the API path.
        return Path(self._get_os_path(path)).resolve().is_relative_to(trusted_root)

    def mark_trusted_cells(self, nb, path=""):
        if self._trusts_repo_path(path):
            self.notary.mark_cells(nb, True)
        else:
            super().mark_trusted_cells(nb, path)

    def check_and_sign(self, nb, path="", *, _retrying=False):
        if self._trusts_repo_path(path):
            self.notary.mark_cells(nb, True)
        super().check_and_sign(nb, path, _retrying=_retrying)


c.ServerApp.contents_manager_class = RepoTrustContentsManager
c.ServerApp.ip = "0.0.0.0"
c.ServerApp.port = 8899
c.ServerApp.port_retries = 0
c.ServerApp.open_browser = False

# Twingate and the host firewall restrict remote access to the QEC Connectors.
# Any process that can reach this passwordless service can execute code as this user.
c.IdentityProvider.token = ""
c.PasswordIdentityProvider.hashed_password = ""

# Errors remain visible to the foreground operator.
c.ServerApp.log_level = "WARN"

# Do not select a document or start a kernel. The operator does that in Lab
# before an MCP client attaches.
c.JupyterMCPServerExtensionApp.document_id = ""
c.JupyterMCPServerExtensionApp.start_new_code_sandbox = False
c.JupyterMCPServerExtensionApp.open_notebook_in_ui = False
