#!/usr/bin/env python3
import os
from pathlib import Path
import subprocess
import tempfile
import unittest


COMMAND = Path(__file__).resolve().parents[1] / '.local/bin/superwhisper-device'
GPU_CONFIG = (
    '[Service]\n'
    'Environment=SW_ASR_BACKEND=vulkan\n'
    'Environment=SW_VOCAB_BACKEND=vulkan\n'
    'Environment=SW_GPU_LAYERS=99\n'
)


class SuperwhisperDeviceTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(prefix='superwhisper-device-')
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        self.runtime = self.root / "runtime with ' quotes"
        self.runtime.mkdir()
        self.mocks = self.root / 'mocks'
        self.mocks.mkdir()
        self.override = (
            self.runtime / 'systemd/user/superwhisper.service.d/zz-superwhisper-device.conf'
        )
        self.log = self.root / 'commands'
        self.mock('systemctl', r'''#!/usr/bin/env python3
import os, pathlib, sys
root = pathlib.Path(os.environ['MOCK_ROOT'])
with (root / 'commands').open('a') as log:
    log.write(' '.join(sys.argv[1:]) + '\n')
if os.environ.get('SYSTEMCTL_FAIL') in sys.argv:
    sys.exit(1)
if sys.argv[1:] == ['--user', 'restart', 'superwhisper.service']:
    (root / 'restarted').touch()
''')
        self.mock('superwhisper', r'''#!/usr/bin/env python3
import json, os, pathlib, sys
root = pathlib.Path(os.environ['MOCK_ROOT'])
with (root / 'commands').open('a') as log:
    log.write('superwhisper ' + ' '.join(sys.argv[1:]) + '\n')
if sys.argv[1:] == ['models', 'load']:
    sys.exit(int(os.environ.get('LOAD_FAIL', '0')))
assert sys.argv[1:] == ['status'], sys.argv
if os.environ.get('INVALID_STATUS'):
    print('invalid json')
    sys.exit()
restarted = (root / 'restarted').exists()
gpu = restarted and (
    pathlib.Path(os.environ['XDG_RUNTIME_DIR']) /
    'systemd/user/superwhisper.service.d/zz-superwhisper-device.conf'
).exists()
backend = 'vulkan' if gpu else 'cpu'
phase = 'idle' if restarted else os.environ.get('PHASE', 'idle')
ready = not (restarted and os.environ.get('NEVER_READY'))
if restarted and os.environ.get('WARM_ONCE') and not (root / 'warmed').exists():
    (root / 'warmed').touch()
    ready = False
    phase = 'warming'
status = {
    'phase': phase,
    'ready': ready,
    'configuration': {
        'linux.asrBackend': {'value': backend},
        'linux.vocabularyBackend': {'value': backend},
        'linux.cleanupGpuLayers': {'value': '99' if gpu else '0'},
    },
    'workers': {
        'asr': {'backend': backend.upper()},
        'cleanup': {'gpu_layers_offloaded': 29 if gpu else -1},
    },
    'acoustic': {'worker': {'backend': backend}},
    'gpu_self_check': {'asr': 'ok', 'vocabulary': 'ok', 'cleanup': 'ok'} if gpu else {},
}
if restarted and os.environ.get('FALLBACK'):
    worker = os.environ['FALLBACK']
    status['gpu_self_check'][worker] = 'failed'
    if worker == 'asr':
        status['workers']['asr']['backend'] = 'CPU'
    elif worker == 'vocabulary':
        status['acoustic']['worker']['backend'] = 'cpu'
    elif worker == 'cleanup':
        status['workers']['cleanup']['gpu_layers_offloaded'] = -1
print(json.dumps(status))
''')
        self.mock('sleep', '#!/usr/bin/env bash\nexit 0\n')
        self.env = dict(
            os.environ, PATH=f'{self.mocks}:{os.environ["PATH"]}',
            XDG_RUNTIME_DIR=str(self.runtime), MOCK_ROOT=str(self.root),
        )

    def mock(self, name, contents):
        path = self.mocks / name
        path.write_text(contents)
        path.chmod(0o755)

    def run_command(self, *args, **env):
        return subprocess.run(
            ['bash', str(COMMAND), *args], env=dict(self.env, **env),
            capture_output=True, text=True, timeout=30,
        )

    def write_override(self, contents=GPU_CONFIG):
        self.override.parent.mkdir(parents=True, exist_ok=True)
        self.override.write_text(contents)

    def test_gpu_uses_only_runtime_drop_in_and_restarts(self):
        result = self.run_command('gpu')
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(self.override.read_text(), GPU_CONFIG)
        self.assertIn('GPU (temporary; reboot restores CPU)', result.stdout)
        self.assertIn('transcription=VULKAN, vocabulary=vulkan', result.stdout)
        self.assertIn('--user daemon-reload\n--user restart superwhisper.service', self.log.read_text())
        self.assertIn('superwhisper models load', self.log.read_text())
        self.assertFalse(list(self.override.parent.glob('.superwhisper-device.*')))

    def test_cpu_removes_only_our_override(self):
        self.write_override()
        unrelated = self.override.with_name('another.conf')
        unrelated.write_text('[Service]\nEnvironment=KEEP_ME=yes\n')
        result = self.run_command('cpu')
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertFalse(self.override.exists())
        self.assertTrue(unrelated.exists())
        self.assertIn('CPU (reboot default)', result.stdout)
        self.assertIn('transcription=CPU, vocabulary=cpu', result.stdout)

    def test_repeated_gpu_and_cpu_switches(self):
        for mode in ('gpu', 'gpu', 'cpu', 'cpu'):
            with self.subTest(mode=mode):
                result = self.run_command(mode)
                self.assertEqual(result.returncode, 0, result.stderr)
                self.assertEqual(self.override.exists(), mode == 'gpu')

    def test_status_is_read_only_and_defaults_to_cpu(self):
        for args in ((), ('status',)):
            result = self.run_command(*args)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertIn('CPU (reboot default)', result.stdout)
        self.assertEqual(list(self.runtime.iterdir()), [])
        self.assertNotIn('--user', self.log.read_text())

    def test_removing_runtime_selection_restores_cpu(self):
        self.assertEqual(self.run_command('gpu').returncode, 0)
        self.override.unlink()
        result = self.run_command('cpu')
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn('transcription=CPU, vocabulary=cpu', result.stdout)

    def test_refuses_non_idle_phases(self):
        for phase in ('recording', 'transcribing', 'processing', 'warming', 'unknown'):
            with self.subTest(phase=phase):
                result = self.run_command('gpu', PHASE=phase)
                self.assertNotEqual(result.returncode, 0)
                self.assertIn('busy', result.stderr)
                self.assertFalse(self.override.exists())
        self.assertNotIn('--user', self.log.read_text())

    def test_busy_cpu_switch_preserves_gpu_selection(self):
        self.write_override()
        result = self.run_command('cpu', PHASE='recording')
        self.assertNotEqual(result.returncode, 0)
        self.assertEqual(self.override.read_text(), GPU_CONFIG)
        self.assertNotIn('--user', self.log.read_text())

    def test_unknown_override_and_symlink_are_preserved(self):
        for mode in ('gpu', 'cpu'):
            self.write_override('user-owned\n')
            result = self.run_command(mode)
            self.assertNotEqual(result.returncode, 0)
            self.assertIn('Unrecognized runtime override', result.stderr)
            self.assertEqual(self.override.read_text(), 'user-owned\n')
        self.override.unlink()
        self.override.symlink_to(self.root / 'missing')
        result = self.run_command('gpu')
        self.assertNotEqual(result.returncode, 0)
        self.assertTrue(self.override.is_symlink())

    def test_refuses_invalid_status_and_runtime(self):
        for overrides in (
            {'INVALID_STATUS': '1'}, {'XDG_RUNTIME_DIR': ''},
            {'XDG_RUNTIME_DIR': 'relative'}, {'XDG_RUNTIME_DIR': '/nonexistent/device-test'},
        ):
            result = self.run_command('gpu', **overrides)
            self.assertNotEqual(result.returncode, 0)
            self.assertFalse(self.override.exists())

    def test_waits_for_warmup(self):
        result = self.run_command('gpu', WARM_ONCE='1')
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertTrue((self.root / 'warmed').exists())

    def test_reports_cpu_fallback_as_failure(self):
        for worker in ('asr', 'vocabulary', 'cleanup'):
            with self.subTest(worker=worker):
                result = self.run_command('gpu', FALLBACK=worker)
                self.assertNotEqual(result.returncode, 0)
                self.assertIn('not confirmed', result.stderr)
                self.assertIn(f'GPU self-check ({worker}): failed', result.stdout)

    def test_systemd_and_model_load_failures(self):
        for overrides, message in (
            ({'SYSTEMCTL_FAIL': 'daemon-reload'}, 'reload systemd'),
            ({'SYSTEMCTL_FAIL': 'restart'}, 'restart Superwhisper'),
            ({'LOAD_FAIL': '1'}, 'load models'),
        ):
            with self.subTest(overrides=overrides):
                result = self.run_command('gpu', **overrides)
                self.assertNotEqual(result.returncode, 0)
                self.assertIn(message, result.stderr)

    def test_warmup_timeout_is_not_success(self):
        result = self.run_command('gpu', NEVER_READY='1')
        self.assertNotEqual(result.returncode, 0)
        self.assertIn('not ready', result.stderr)

    def test_concurrent_switch_is_refused(self):
        import fcntl
        with (self.runtime / 'superwhisper-device.lock').open('w') as lock:
            fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
            result = self.run_command('gpu')
        self.assertNotEqual(result.returncode, 0)
        self.assertIn('already running', result.stderr)
        self.assertFalse(self.override.exists())
        self.assertFalse(self.log.exists())

    def test_help_and_invalid_arguments_do_not_touch_service(self):
        for args, code in ((('--help',), 0), (('invalid',), 2), (('gpu', 'extra'), 2)):
            result = self.run_command(*args)
            self.assertEqual(result.returncode, code)
            self.assertIn('Usage:', result.stdout + result.stderr)
        self.assertFalse(self.log.exists())
        self.assertEqual(list(self.runtime.iterdir()), [])


if __name__ == '__main__':
    unittest.main()
