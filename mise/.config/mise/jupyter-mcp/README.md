# JupyterLab MCP

Optional personal authoring tooling for the EVE Market portfolio. Portfolio
analysis remains reproducible without it.

## Operator workflow

1. Create the server environment once (or after its lock changes):

   ```sh
   UV_PROJECT_ENVIRONMENT=~/.local/share/jupyter-mcp/venv uv sync --locked --project ~/.config/mise/jupyter-mcp --python 3.13.15
   ```

   This is the locked server project only. Do not make it a root workspace or
   sync/copy the EVE Market analysis environment into it.
2. From the EVE Market checkout, start the foreground Lab task:

   ```sh
   mise run jupyter:lab
   ```

   The project supplies the repository root, experiments interpreter, kernel
   name `eve-market-experiments`, and display label
   `EVE Market — experiments`. The task registers that existing analysis
   environment without synchronizing or modifying its dependencies. It also
   refreshes a project-scoped `python3` compatibility alias in the user cache.
3. Open Lab at `http://127.0.0.1:8899` when browser interaction is useful.
   From another Twingate-connected device, use
   `http://<workstation-address>:8899/lab` after configuring the access boundary
   described below.
   MCP can create a fresh project kernel with `kernel_id="NEW"`; selecting and
   starting the named kernel in Lab first is optional. For an existing notebook
   session, MCP can attach to its running kernel instead.
4. In OpenCode, run `/mcps`, select `jupyter`, and choose **Connect**. Return
   to `/mcps` and choose **Disconnect** when finished. The global `jupyter` MCP
   entry is deliberately disabled and runs locally through:

   ```sh
   mise exec -- ~/.config/mise/jupyter-mcp/connect-mcp
   ```

   EVE Market sets `REQUEST_TIMEOUT=60` and
   `WEBSOCKETS_MAX_BODY_SIZE=67108864` in its project `mise.toml` under
   `[env]`. Launching the connector from that repository picks them up through
   `mise exec`. These settings apply to mise-managed commands in that project,
   not globally; there is no separate global MCP task.

The MCP transport is local Datalayer stdio with no authentication token and no
`mcp-remote` transport. The integrated `/mcp` extension may remain installed,
but this connection does not rely on it.

The server project pins `jupyter-nbmodel-client` to Git revision
`87592e723660594e9b6f4008a727d9118db2ea3e`, which fixes silent unsuccessful
initial synchronization being returned as an empty notebook by raising an
explicit connection/synchronization error ([upstream PR #67](https://github.com/datalayer/jupyter-nbmodel-client/pull/67)).
The project limits and timeouts provide precautionary headroom; the original
incident trigger is still not established. Migrate only to a published release
containing this fix: remove the Git source, update the lock, and revalidate the
replacement.

## Runtime contract

- Lab binds to `0.0.0.0:8899`, runs in the foreground, does not open a
  browser, and does not choose a fallback port or kernel. Launching Lab alone
  does not start a kernel.
- Workspace UI state is always disposable. Every launch gets a fresh private
  temporary directory through `JUPYTERLAB_WORKSPACES_DIR`, overriding any inherited
  value. Tabs, layout, and workspace selection can persist during that server's
  lifetime, but are not restored on the next launch. There is no persistence flag.
  The launcher removes only its own directory after the server exits, including
  on handled HUP, INT, and TERM signals, while preserving the exit status.
  Forced termination such as SIGKILL can leave an unused temporary directory.
  Notebook files and outputs, collaboration history, trust, settings, and
  kernelspecs are not reset. Previously saved workspace directories are neither
  loaded nor deleted by normal launches.
- Every project using `launch-lab` gets a `python3` kernelspec pointing to its
  supplied absolute analysis interpreter, with its supplied display label. The
  explicit project kernelspec remains registered too. The generic `python3`
  name is a compatibility alias, not the server environment's interpreter.
  Supply a distinct project-specific `--kernel-name`; `python3` is reserved for
  the cached alias and rejected as the explicit name.
- The alias lives at
  `${XDG_CACHE_HOME:-$HOME/.cache}/jupyter-mcp/projects/<repo-key>/share/jupyter/kernels/python3/kernel.json`.
  The key is the SHA-256 of the canonical repository path. On each launch, the
  launcher regenerates the spec and prepends its `share/jupyter` directory to
  `JUPYTER_PATH` for the Lab child process, preserving any inherited entries
  afterward. It does not overwrite the server environment's `python3` spec or
  change the parent shell's environment. Cache contents can be regenerated.
- All future `python3` starts on that server use the active project's analysis
  environment, including starts from existing notebooks requesting `python3`.
  Already-running kernels are not switched. To change projects, stop the current
  server deliberately and launch the next repository's mise task.
- Lab has no token or password authentication. Twingate and the host firewall
  provide the remote access boundary: any process that can reach the port can
  execute code as this user. Local MCP continues to use `127.0.0.1:8899`.
- Startup refuses to proceed if the normal Jupyter runtime registry reports an
  existing server. It reports rather than stops that server. It also checks the
  fixed port. Do not blindly rerun when the existing analysis session is
  unknown; inspect it and choose the recovery action.
- Recreating the server environment is safe: the next Lab launch registers the
  named analysis kernel and cached alias again. An existing process must be
  stopped and restarted manually to use this configuration; no service is
  restarted automatically.

## Twingate browser access

The workstation firewall and Twingate Resource are operator-configured; the
launcher does not change either. Before starting the network-facing server:

1. Keep the workstation firewall's default-deny inbound policy and loopback
   allowance. Mirror the existing OpenCode rules for TCP `8899`, restricted to
   the three QEC Connector source addresses, the workstation's LAN interface,
   and its LAN destination address. Do not add a general LAN allowance.
2. In the existing QEC Remote Network, configure a Twingate Resource for the
   workstation address, restricted to TCP `8899`, and grant the intended access
   group. The Connectors must have routing and permission to reach this address.
3. Save ongoing work and deliberately restart the foreground Lab task to pick
   up configuration changes. Open `http://<workstation-address>:8899/lab` from
   a Twingate-connected device and verify notebook execution and reconnects.
4. Verify that local MCP still works and that a non-allowed LAN source cannot
   connect directly. Confirm that connections arrive from the allowed Connector
   addresses; intervening NAT can change the source address the firewall sees.

HTTP and kernel WebSockets share TCP `8899`; kernel ports do not need exposing.
Jupyter Server enables remote Host-header access by default when bound to
`0.0.0.0`. Keep its default same-origin and XSRF checks enabled; no wildcard CORS
allowance is needed for a browser using the Lab server's own URL.

The shared configuration applies to every repository using `launch-lab`, not
only EVE Market. Do not forward this unauthenticated port outside the chosen
Twingate/firewall boundary.

## Repo-scoped notebook trust

The EVE Market task opts in with `--trust-repo-notebooks`. The shared launcher
defaults to normal Jupyter trust checks for other projects unless their invocation
also supplies this flag.

For an opted-in repository, the server marks notebook outputs trusted on load and
uses Jupyter's normal signature store to sign them on save. Externally edited
notebooks are trusted when loaded again, without a separate manual Trust action.
The canonical trusted root must match the server's root, and symlinks pointing
outside that root retain normal trust checks. Inherited `JUPYTER_MCP_TRUSTED_ROOT`
values are cleared; only the launcher's explicit opt-in sets the child process's
trusted root.

This permits saved HTML/JavaScript outputs from any notebook in the opted-in repo,
including outputs introduced by a checkout or pull. It does not execute Python
cells automatically or change authentication. The policy is local server
configuration, not a portable trust exemption committed in notebooks.

After changing this policy, save your work, stop the foreground server, and run
`mise run jupyter:lab` again. Reopen the notebook to reload saved-output trust;
there is no automatic restart or live change to already-open documents.

Use JupyterLab for live MCP work. Ordinary VS Code work remains usable, but
there is no promise of synchronized VS Code/MCP editing; avoid concurrent
external edits to the active notebook. When creating cells through MCP, use
the returned cell ID or index rather than assuming a notebook position.

## Troubleshooting

- **Server environment missing or lock mismatch:** run the locked `uv sync`
  command above. The launcher invokes its server by absolute Python path, so it
  does not dispatch through the analysis environment's `PATH`.
- **Existing server or occupied port:** preserve an unknown analysis session;
  decide whether to reconnect to it or stop it deliberately before launching a
  new Lab instance.
- **MCP cannot attach:** ensure Lab is still running, then run `/mcps`, select
  `jupyter`, and choose **Connect**.
- **Old tabs after a server restart:** reload any browser page left open from the
  previous server. Disposable server-side workspaces do not close documents held
  by an already-running browser page or fix collaboration-library lifecycle races.
- **Wrong environment:** inspect the running kernel, not just its name: `python3`
  is expected for MCP-created kernels. Confirm that Lab was started by this
  project's mise task after the launcher update. A previously running server
  does not acquire the new search path automatically. Registration failures
  abort launch rather than falling back to the server interpreter.

## Launcher tests

Run the isolated standard-library tests without starting Jupyter:

```sh
python -m unittest discover -s ~/.config/mise/jupyter-mcp -p 'test_launch_lab.py'
```

The tests use temporary fake server/analysis entrypoints to check cache scoping,
search-path precedence, spec refresh, trust opt-in isolation, and refusal to launch
on failure. They also check fresh private workspace directories, inherited-path
isolation, cleanup on normal/error exits and handled signals, and preservation of
previously saved workspaces.

Run the complete launcher, server-configuration, and trust-policy tests in the
locked server environment:

```sh
~/.local/share/jupyter-mcp/venv/bin/python -m unittest discover -s ~/.config/mise/jupyter-mcp -p 'test_*.py'
```

The trust tests use in-memory notebooks and signatures; they do not start a server
or modify analysis notebooks. They cover load/save hooks, external edits, default
signature verification, root mismatch, and symlink boundaries.
The server-configuration tests check the network binding, disabled authentication,
and retained browser protections without starting a server.

## Verification status

Disposable-workspace acceptance passed on 2026-10-30 with two real Lab launches
using an isolated home, project, and runtime directory. Each launch started with
an empty workspace list, saved UI state through the workspace API, and removed its
private workspace directory after shutdown. The second launch did not restore the
first launch's UI state. An inherited workspace directory remained unchanged; no
notebooks or kernels were used.

Passwordless backend acceptance passed: 18 MCP tools, two recorded executions,
saved text/image outputs, and stdio/server restart reconnects without rerunning
cells. The check kept Jupyter's default XSRF protection enabled.

Project-default acceptance passed on 2026-10-30 through `mise run jupyter:lab`
and the connected Jupyter MCP: Lab initially had no running kernels;
`use_notebook(..., mode="create", kernel_id="NEW")` started `python3` displayed
as **EVE Market — experiments**. A disposable notebook confirmed
`sys.executable == /home/rnoh/Work/eve-market/experiments/.venv/bin/python`
and successfully imported Polars 2.0.0. The validation kernel and server were
stopped afterward. The git-ignored evidence notebook remains at
`logs/jupyter-mcp-kernel-acceptance-20261030-a7f4.ipynb` in the EVE Market checkout.

Manual acceptance remains: an actual OpenCode `/mcps` UI connection, and browser
rendering, interactions, widgets, Plotly, and PyGWalker. Connect MCP and exercise
those browser-facing behaviors; manual named-kernel selection is no longer
required for `NEW`.
