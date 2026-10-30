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
   MCP can create a fresh project kernel with `kernel_id="NEW"`; selecting and
   starting the named kernel in Lab first is optional. For an existing notebook
   session, MCP can attach to its running kernel instead.
4. In OpenCode, run `/mcps`, select `jupyter`, and choose **Connect**. Return
   to `/mcps` and choose **Disconnect** when finished. The global `jupyter` MCP
   entry is deliberately disabled and runs locally through:

   ```sh
   mise exec -- ~/.config/mise/jupyter-mcp/connect-mcp
   ```

The MCP transport is local Datalayer stdio with no authentication token and no
`mcp-remote` transport. The integrated `/mcp` extension may remain installed,
but this connection does not rely on it.

## Runtime contract

- Lab binds only to `127.0.0.1:8899`, runs in the foreground, does not open a
  browser, and does not choose a fallback port or kernel. Launching Lab alone
  does not start a kernel.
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
- Lab has no token or password authentication. It is intended only for the fixed
  loopback binding: any local process that can reach the port can execute code
  as this user. Do not expose or forward port `8899`.
- Startup refuses to proceed if the normal Jupyter runtime registry reports an
  existing server. It reports rather than stops that server. It also checks the
  fixed port. Do not blindly rerun when the existing analysis session is
  unknown; inspect it and choose the recovery action.
- Recreating the server environment is safe: the next Lab launch registers the
  named analysis kernel and cached alias again. An existing process must be
  stopped and restarted manually to use this configuration; no service is
  restarted automatically.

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
search-path precedence, spec refresh, and refusal to launch on failure.

## Verification status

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
