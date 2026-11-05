#!/usr/bin/env python3
import concurrent.futures
import os
from pathlib import Path
import re
import subprocess
import tempfile
import unittest


COMMAND = Path(__file__).resolve().parents[1] / '.local/bin/hypr-dashboard'


class DashboardCommandTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        self.runtime = self.root / "runtime with ' quotes"
        self.runtime.mkdir()
        self.mocks = self.root / 'mocks'
        self.mocks.mkdir()
        self.mock('hyprctl', r'''#!/usr/bin/env python3
import os, pathlib, re, sys, time
assert sys.argv[1] == 'eval' and len(sys.argv) == 3
match = re.fullmatch(r'require\("hypr\.boot-dashboard"\)\.run\("(manual-[a-f0-9-]{36})"\)', sys.argv[2])
assert match, sys.argv
path = pathlib.Path(os.environ['XDG_RUNTIME_DIR']) / ('hypr-dashboard-' + match[1] + '.status')
mode = os.environ['MODE']
if mode == 'invoke-fail':
    sys.exit(1)
if mode == 'bad-response':
    print('error')
    sys.exit()
if mode != 'missing':
    state = 'pending' if mode in ('progress', 'stalled') else mode
    path.write_text(state + '\tinitial\n')
print('ok')
''')
        self.mock('sleep', r'''#!/usr/bin/env python3
import os, pathlib
runtime = pathlib.Path(os.environ['XDG_RUNTIME_DIR'])
if os.environ['MODE'] == 'progress':
    path, = runtime.glob('*.status')
    line = path.read_text()
    if line.startswith('pending'):
        path.write_text('running\tworking\n')
    elif line.startswith('running'):
        path.write_text('success\tdone\n')
''')
        self.env = dict(os.environ, PATH=f'{self.mocks}:{os.environ["PATH"]}',
                        XDG_RUNTIME_DIR=str(self.runtime), HYPRLAND_INSTANCE_SIGNATURE='test')

    def mock(self, name, contents):
        path = self.mocks / name
        path.write_text(contents)
        path.chmod(0o755)

    def run_command(self, mode, **env):
        return subprocess.run(['bash', str(COMMAND)], env=dict(self.env, MODE=mode, **env),
                              capture_output=True, text=True, timeout=15)

    def test_terminal_states(self):
        for state in ('success', 'refusal', 'failure', 'timeout'):
            with self.subTest(state=state):
                result = self.run_command(state)
                self.assertEqual(result.returncode == 0, state == 'success')
                self.assertIn(state + ': initial', result.stdout + result.stderr)
                if state != 'success':
                    self.assertIn('Status: ', result.stderr)

    def test_missing_stalled_and_invocation_failures(self):
        for mode, text in [('missing', 'missing'), ('stalled', 'stalled'),
                           ('invoke-fail', 'invocation failed'), ('bad-response', 'invocation failed')]:
            with self.subTest(mode=mode):
                result = self.run_command(mode)
                self.assertNotEqual(result.returncode, 0)
                self.assertIn(text, result.stderr)
                self.assertIn('status', result.stderr.lower())

    def test_progress(self):
        result = self.run_command('progress')
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout.splitlines(), ['pending: initial', 'running: working', 'success: done'])

    def test_compositor_timeout(self):
        self.mock('timeout', '#!/usr/bin/env bash\nexit 124\n')
        result = self.run_command('success')
        self.assertNotEqual(result.returncode, 0)
        self.assertIn('timed out', result.stderr)
        self.assertIn('Status: ', result.stderr)

    def test_absent_session_and_runtime(self):
        for overrides in ({'HYPRLAND_INSTANCE_SIGNATURE': ''}, {'XDG_RUNTIME_DIR': ''},
                          {'XDG_RUNTIME_DIR': 'relative'}, {'XDG_RUNTIME_DIR': '/nonexistent/hypr-test'}):
            result = self.run_command('success', **overrides)
            self.assertNotEqual(result.returncode, 0)
        self.assertEqual(list(self.runtime.iterdir()), [])

    def test_concurrent_requests_use_distinct_safe_ids(self):
        with concurrent.futures.ThreadPoolExecutor(max_workers=8) as pool:
            results = list(pool.map(self.run_command, ['success'] * 8))
        self.assertTrue(all(result.returncode == 0 for result in results), results)
        paths = list(self.runtime.glob('*.status'))
        self.assertEqual(len(paths), 8)
        self.assertTrue(all(re.fullmatch(r'hypr-dashboard-manual-[a-f0-9-]{36}\.status', p.name) for p in paths))


if __name__ == '__main__':
    unittest.main()
