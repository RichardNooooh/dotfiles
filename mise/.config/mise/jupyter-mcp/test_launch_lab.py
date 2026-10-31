"""Exercise the launcher without starting Jupyter or changing real kernelspecs."""

import hashlib
import json
import os
from pathlib import Path
import signal
import subprocess
import sys
import tempfile
import textwrap
import time
import unittest


LAUNCHER = Path(__file__).with_name("launch-lab")
FAKE_PYTHON = r'''
import json
import os
from pathlib import Path
import signal
import sys

args = sys.argv[1:]
if args[:2] == ["-m", "jupyter_server"]:
    print(os.environ.get("TEST_SERVER_LIST", ""), end="")
elif args[:2] == ["-m", "ipykernel"]:
    name = args[args.index("--name") + 1]
    if name == "python3" and os.environ.get("TEST_FAIL_ALIAS"):
        sys.exit(1)
    prefix = Path(args[args.index("--prefix") + 1])
    target = prefix / "share/jupyter/kernels" / name / "kernel.json"
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(json.dumps({
        "argv": [sys.argv[0], "-m", "ipykernel_launcher", "-f", "{connection_file}"],
        "display_name": args[args.index("--display-name") + 1],
        "language": "python",
    }))
elif args[:2] == ["-m", "jupyterlab"]:
    workspace = Path(os.environ["JUPYTERLAB_WORKSPACES_DIR"])
    initial_workspaces = sorted(p.name for p in workspace.iterdir())
    workspace_mode = workspace.stat().st_mode & 0o777
    (workspace / "test.jupyterlab-workspace").write_text("temporary UI state")
    def stop(signum, frame):
        Path(os.environ["TEST_LAB_STOP_LOG"]).write_text(json.dumps({
            "workspace_exists": workspace.is_dir(),
        }))
        sys.exit(0)
    if os.environ.get("TEST_LAB_WAIT"):
        signal.signal(signal.SIGTERM, stop)
    log = Path(os.environ["TEST_LAB_LOG"])
    ready = log.with_suffix(".tmp")
    ready.write_text(json.dumps({
        "args": args,
        "jupyter_path": os.environ.get("JUPYTER_PATH"),
        "config_dir_present": "JUPYTER_CONFIG_DIR" in os.environ,
        "config_path_present": "JUPYTER_CONFIG_PATH" in os.environ,
        "token_present": "JUPYTER_TOKEN" in os.environ,
        "trusted_root": os.environ.get("JUPYTER_MCP_TRUSTED_ROOT"),
        "workspace_dir": str(workspace),
        "initial_workspaces": initial_workspaces,
        "workspace_mode": workspace_mode,
    }))
    ready.replace(log)
    if os.environ.get("TEST_LAB_WAIT"):
        while True:
            signal.pause()
    sys.exit(int(os.environ.get("TEST_LAB_STATUS", "0")))
elif args[:1] == ["-c"]:
    if "import socket" in args[1]:
        sys.exit(int(os.environ.get("TEST_PORT_BUSY", "0")))
    if "importlib.metadata" in args[1]:
        sys.exit(0)
    sys.argv = ["-c", *args[2:]]
    exec(args[1])
else:
    raise RuntimeError(f"Unexpected invocation: {args!r}")
'''


class LaunchLabTests(unittest.TestCase):
    def setUp(self):
        scratch = "/tmp/opencode" if Path("/tmp/opencode").is_dir() else None
        self.temp = tempfile.TemporaryDirectory(prefix="jupyter-launch-", dir=scratch)
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.home = self.root / "home"
        self.repo = self.root / "project with spaces"
        self.repo.mkdir()
        self.server_venv = self.home / ".local/share/jupyter-mcp/venv"
        self.server_python = self.server_venv / "bin/python"
        self.kernel_python = self.repo / ".venv/bin/python"
        self.cache = self.root / "cache with spaces"
        self.log = self.root / "lab.json"
        self.stop_log = self.root / "lab-stopped.json"
        self.tmpdir = self.root / "tmp with spaces"
        self.tmpdir.mkdir()
        self.old_workspaces = self.home / ".jupyter/lab/workspaces"
        self.old_workspaces.mkdir(parents=True)
        self.old_workspace = self.old_workspaces / "default.jupyterlab-workspace"
        self.old_workspace.write_text("saved UI state")
        for entrypoint in (self.server_python, self.kernel_python):
            entrypoint.parent.mkdir(parents=True)
            entrypoint.write_text(f"#!{sys.executable}\n" + textwrap.dedent(FAKE_PYTHON))
            entrypoint.chmod(0o755)
        self.native_spec = self.server_venv / "share/jupyter/kernels/python3/kernel.json"
        self.native_spec.parent.mkdir(parents=True)
        self.native_spec.write_text("native server spec")
        self.env = {
            **os.environ,
            "HOME": str(self.home),
            "XDG_CACHE_HOME": str(self.cache),
            "TEST_LAB_LOG": str(self.log),
            "TEST_LAB_STOP_LOG": str(self.stop_log),
            "TMPDIR": str(self.tmpdir),
            "JUPYTERLAB_WORKSPACES_DIR": str(self.old_workspaces),
            "JUPYTER_PATH": "/inherited/first:/inherited/second",
            "JUPYTER_CONFIG_DIR": "/unwanted/config",
            "JUPYTER_CONFIG_PATH": "/unwanted/config-path",
            "JUPYTER_TOKEN": "test-only-value",
            "JUPYTER_MCP_TRUSTED_ROOT": "/unwanted/inherited-trust",
        }

    def launch_command(self, repo=None, kernel_name="project-analysis", trust_repo=False):
        return [
            "bash", str(LAUNCHER),
            "--repo-root", str(repo or self.repo),
            "--kernel-python", str(self.kernel_python),
            "--kernel-name", kernel_name,
            "--kernel-display-name", "Project — analysis",
            *(["--trust-repo-notebooks"] if trust_repo else []),
        ]

    def launch(self, repo=None, kernel_name="project-analysis", trust_repo=False, **env):
        return subprocess.run(
            self.launch_command(repo, kernel_name, trust_repo),
            env={**self.env, **env}, capture_output=True, text=True, timeout=10,
        )

    def data_dir(self, repo=None, cache=None):
        key = hashlib.sha256(str((repo or self.repo).resolve()).encode()).hexdigest()
        return (cache or self.cache) / "jupyter-mcp/projects" / key / "share/jupyter"

    def test_alias_precedes_inherited_paths_without_overwriting_native_spec(self):
        result = self.launch()
        self.assertEqual(result.returncode, 0, result.stderr)
        data = self.data_dir()
        alias = json.loads((data / "kernels/python3/kernel.json").read_text())
        named = json.loads(
            (self.server_venv / "share/jupyter/kernels/project-analysis/kernel.json").read_text()
        )
        self.assertEqual(alias, named)
        self.assertEqual(alias["argv"][0], str(self.kernel_python))
        self.assertEqual(alias["display_name"], "Project — analysis")
        self.assertEqual(self.native_spec.read_text(), "native server spec")
        lab = json.loads(self.log.read_text())
        self.assertEqual(lab["jupyter_path"], f"{data}:/inherited/first:/inherited/second")
        self.assertIn(f"--ServerApp.root_dir={self.repo}", lab["args"])
        self.assertFalse(lab["config_dir_present"])
        self.assertFalse(lab["config_path_present"])
        self.assertFalse(lab["token_present"])
        self.assertIsNone(lab["trusted_root"])

    def test_trust_opt_in_passes_only_the_canonical_repository(self):
        link = self.root / "repo-link"
        link.symlink_to(self.repo, target_is_directory=True)
        result = self.launch(repo=link, trust_repo=True)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(json.loads(self.log.read_text())["trusted_root"], str(self.repo.resolve()))

    def test_trust_opt_in_does_not_carry_over_to_the_next_launch(self):
        self.assertEqual(self.launch(trust_repo=True).returncode, 0)
        other = self.root / "other project"
        other.mkdir()
        self.assertEqual(self.launch(repo=other).returncode, 0)
        self.assertIsNone(json.loads(self.log.read_text())["trusted_root"])

    def test_missing_inherited_path_has_no_empty_search_entry(self):
        result = self.launch(JUPYTER_PATH="")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(json.loads(self.log.read_text())["jupyter_path"], str(self.data_dir()))

    def test_cache_defaults_to_home(self):
        result = self.launch(XDG_CACHE_HOME="")
        self.assertEqual(result.returncode, 0, result.stderr)
        alias = self.data_dir(cache=self.home / ".cache") / "kernels/python3/kernel.json"
        self.assertTrue(alias.is_file())

    def test_python3_is_reserved_for_the_cached_alias(self):
        for name in ("python3", "Python3"):
            with self.subTest(name=name):
                result = self.launch(kernel_name=name)
                self.assertEqual(result.returncode, 2)
                self.assertIn("project-specific name", result.stderr)
                self.assertEqual(self.native_spec.read_text(), "native server spec")
                self.assertFalse(self.log.exists())

    def test_interpreter_symlink_is_not_resolved_to_its_target(self):
        target = self.kernel_python.with_name("real-python")
        self.kernel_python.rename(target)
        self.kernel_python.symlink_to(target)
        result = self.launch()
        self.assertEqual(result.returncode, 0, result.stderr)
        alias = self.data_dir() / "kernels/python3/kernel.json"
        self.assertEqual(json.loads(alias.read_text())["argv"][0], str(self.kernel_python))

    def test_alias_is_refreshed(self):
        alias = self.data_dir() / "kernels/python3/kernel.json"
        alias.parent.mkdir(parents=True)
        alias.write_text("stale spec")
        result = self.launch()
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(json.loads(alias.read_text())["argv"][0], str(self.kernel_python))

    def test_repository_symlink_uses_canonical_key(self):
        link = self.root / "repo-link"
        link.symlink_to(self.repo, target_is_directory=True)
        result = self.launch(repo=link)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertTrue((self.data_dir() / "kernels/python3/kernel.json").is_file())
        self.assertIn(f"--ServerApp.root_dir={self.repo}", json.loads(self.log.read_text())["args"])

    def test_distinct_repositories_have_distinct_aliases(self):
        other = self.root / "other project"
        other.mkdir()
        self.assertEqual(self.launch().returncode, 0)
        self.assertEqual(self.launch(repo=other).returncode, 0)
        self.assertNotEqual(self.data_dir(), self.data_dir(repo=other))
        for repo in (self.repo, other):
            self.assertTrue((self.data_dir(repo=repo) / "kernels/python3/kernel.json").is_file())

    def test_existing_server_prevents_registration_and_launch(self):
        result = self.launch(TEST_SERVER_LIST='{"port": 8899}\n')
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("already running", result.stderr)
        self.assertFalse(self.data_dir().exists())
        self.assertFalse(self.log.exists())

    def test_occupied_port_prevents_registration_and_launch(self):
        result = self.launch(TEST_PORT_BUSY="1")
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("already in use", result.stderr)
        self.assertFalse(self.data_dir().exists())
        self.assertFalse(self.log.exists())

    def test_alias_registration_failure_prevents_launch(self):
        result = self.launch(TEST_FAIL_ALIAS="1")
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("Unable to register the project python3 kernel alias", result.stderr)
        self.assertFalse(self.log.exists())

    def test_missing_analysis_interpreter_prevents_launch(self):
        self.kernel_python.unlink()
        result = self.launch()
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("interpreter is missing", result.stderr)
        self.assertFalse(self.log.exists())

    def test_child_exit_status_is_preserved(self):
        result = self.launch(TEST_LAB_STATUS="23")
        self.assertEqual(result.returncode, 23, result.stderr)

    def test_workspaces_are_always_fresh_private_and_disposable(self):
        paths = []
        for status in ("0", "23"):
            result = self.launch(TEST_LAB_STATUS=status)
            self.assertEqual(result.returncode, int(status), result.stderr)
            lab = json.loads(self.log.read_text())
            workspace = Path(lab["workspace_dir"])
            self.assertEqual(workspace.parent, self.tmpdir)
            self.assertEqual(lab["workspace_mode"], 0o700)
            self.assertEqual(lab["initial_workspaces"], [])
            self.assertFalse(workspace.exists())
            paths.append(workspace)
        self.assertNotEqual(*paths)
        self.assertEqual(self.old_workspace.read_text(), "saved UI state")
        self.assertEqual(list(self.old_workspaces.iterdir()), [self.old_workspace])
        self.assertEqual(list(self.tmpdir.iterdir()), [])

    def test_workspace_creation_failure_prevents_launch(self):
        result = self.launch(TMPDIR=str(self.root / "missing"))
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("Unable to create a disposable JupyterLab workspace directory", result.stderr)
        self.assertFalse(self.log.exists())
        self.assertEqual(self.old_workspace.read_text(), "saved UI state")

    def test_workspace_cleanup_waits_for_server_on_handled_signals(self):
        for sig in (signal.SIGHUP, signal.SIGINT, signal.SIGTERM):
            with self.subTest(signal=sig):
                self.log.unlink(missing_ok=True)
                self.stop_log.unlink(missing_ok=True)
                process = subprocess.Popen(
                    self.launch_command(), env={**self.env, "TEST_LAB_WAIT": "1"},
                    stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True,
                )
                try:
                    deadline = time.monotonic() + 5
                    while not self.log.exists():
                        if process.poll() is not None or time.monotonic() > deadline:
                            self.fail("Fake Lab did not become ready")
                        time.sleep(0.01)
                    process.send_signal(sig)
                    _, stderr = process.communicate(timeout=5)
                    self.assertEqual(process.returncode, 128 + sig, stderr)
                    lab = json.loads(self.log.read_text())
                    self.assertTrue(json.loads(self.stop_log.read_text())["workspace_exists"])
                    self.assertFalse(Path(lab["workspace_dir"]).exists())
                    self.assertEqual(self.old_workspace.read_text(), "saved UI state")
                finally:
                    if process.poll() is None:
                        process.terminate()
                    process.communicate(timeout=5)


if __name__ == "__main__":
    unittest.main()
