c.ServerApp.ip = "127.0.0.1"
c.ServerApp.port = 8899
c.ServerApp.port_retries = 0
c.ServerApp.open_browser = False

# This is a passwordless loopback-only service. Do not expose or forward this
# port: any process that can reach it can execute code as this user.
c.IdentityProvider.token = ""
c.PasswordIdentityProvider.hashed_password = ""

# Errors remain visible to the foreground operator.
c.ServerApp.log_level = "WARN"

# Do not select a document or start a kernel. The operator does that in Lab
# before an MCP client attaches.
c.JupyterMCPServerExtensionApp.document_id = ""
c.JupyterMCPServerExtensionApp.start_new_code_sandbox = False
c.JupyterMCPServerExtensionApp.open_notebook_in_ui = False
