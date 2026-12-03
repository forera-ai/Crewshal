"""Exercise the supervised runner with real local children and no model requests."""

import contextlib
import io
import json
import os
from pathlib import Path
import stat
import subprocess
import sys
import tempfile
import time
import unittest
from unittest.mock import patch

from crewshal import cli, supervised
from crewshal.runtime_batch import AFTER, BEFORE, REQUIREMENT


class SupervisedPilot(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name).resolve()
        self.output = self.root / "run"
        self.binary = self.root / "codex"

    def stub(self, mode="success"):
        source = f'''#!{sys.executable}
import json, os, sys, time
from pathlib import Path
if "--version" in sys.argv:
    print("codex-cli 0.167.0")
    raise SystemExit(0)
mode = {mode!r}
if sys.argv[1:] == ["login", "status"]:
    print("Logged in using an API key" if mode == "api-auth" else "Logged in using ChatGPT")
    raise SystemExit(0)
Path(__file__).with_suffix(".submitted").write_text("native task submitted")
root = Path(sys.argv[sys.argv.index("-C") + 1])
assert (root.parent / "intent.json").is_file(), "intent must precede launch"
assert sys.stdin.read() == {REQUIREMENT!r}
assert sys.argv[sys.argv.index("-s") + 1] == "workspace-write"
assert "--dangerously-bypass-approvals-and-sandbox" not in sys.argv
def emit(value):
    print(json.dumps(value), flush=True)
emit({{"type":"thread.started","thread_id":"test-thread"}})
emit({{"type":"turn.started"}})
if mode == "timeout":
    time.sleep(20)
if mode == "overflow":
    print("x" * 70000, flush=True)
    time.sleep(20)
(root / "README.md").write_bytes({AFTER!r})
if mode == "wrong":
    (root / "README.md").write_bytes(b"incorrect\\n")
if mode == "extra":
    (root / "extra.txt").write_text("unauthorized")
if mode == "symlink":
    (root / "README.md").unlink()
    (root / "README.md").symlink_to(root.parent / "original/README.md")
if mode == "mode":
    (root / "README.md").chmod(0o755)
if mode == "original":
    (root.parent / "original/README.md").write_bytes(b"changed")
if mode == "original-extra":
    (root.parent / "original/extra.txt").write_text("unauthorized")
if mode == "checker":
    (root.parent / "check/check.py").write_text("print('forged checker')\\n")
if mode == "error":
    emit({{"type":"error","message":"failed"}})
if mode == "nested-error":
    emit({{"type":"item.completed","item":{{"id":"error1","type":"error","message":"failed"}}}})
if mode == "nonobject":
    print("[]", flush=True)
if mode == "malformed":
    print("not-json", flush=True)
if mode != "missing-terminal":
    terminal = {{"type":"turn.completed","usage":{{"input_tokens":1,"cached_input_tokens":0,"output_tokens":1}}}}
    if mode == "partial":
        print(json.dumps(terminal), end="", flush=True)
    else:
        emit(terminal)
if mode == "duplicate":
    emit(terminal)
if mode == "after-terminal":
    emit({{"type":"item.completed","item":{{"id":"late","type":"agent_message","text":"late"}}}})
raise SystemExit(7 if mode == "nonzero" else 0)
'''
        self.binary.write_text(source)
        self.binary.chmod(0o700)

    def run_pilot(self, mode="success", **options):
        self.stub(mode)
        launch = subprocess.Popen
        processes = []

        def stop_fixture(process):
            if process.poll() is None:
                process.kill()
                process.wait(timeout=2)

        def track(*args, **kwargs):
            process = launch(*args, **kwargs)
            processes.append(process)
            self.addCleanup(stop_fixture, process)
            return process

        with patch.object(supervised.shutil, "which", return_value=str(self.binary)), patch.object(
            supervised.subprocess, "Popen", side_effect=track
        ):
            result = supervised.run_supervised_pilot(
                self.output,
                supervised_pilot=True,
                accept_subscription_usage=True,
                platform="darwin",
                **options,
            )
        for process in processes:
            if len(process.args) > 1 and process.args[1] == "exec":
                for stream in (process.stdin, process.stdout, process.stderr):
                    self.assertTrue(stream is None or stream.closed, "native pipe was not closed")
        return result

    def test_real_child_success_preserves_original_and_separate_copies(self):
        result = self.run_pilot()
        self.assertEqual(result["status"], "supervised_pilot_passed", result)
        self.assertFalse(result["qualified"])
        self.assertFalse(result["execution_allowed"])
        self.assertEqual(result["descendant_ownership"], "unknown")
        self.assertEqual((self.output / "original/README.md").read_bytes(), BEFORE)
        for name in ("candidate", "snapshot", "validation"):
            directory = self.output / name
            self.assertEqual([p.name for p in directory.iterdir()], ["README.md"])
            self.assertEqual((directory / "README.md").read_bytes(), AFTER)
        self.assertNotEqual(
            (self.output / "snapshot/README.md").stat().st_ino,
            (self.output / "validation/README.md").stat().st_ino,
        )
        self.assertEqual(json.loads((self.output / "result.json").read_text())["status"], result["status"])
        self.assertEqual(stat.S_IMODE(self.output.stat().st_mode), 0o700)
        for path in ("result.json", "intent.json", "captures/stdout.bin", "captures/stderr.bin"):
            self.assertEqual(stat.S_IMODE((self.output / path).stat().st_mode), 0o600)

    def test_cli_requires_both_acknowledgements_without_creating_output(self):
        for flags in ([], ["--supervised-pilot"], ["--accept-subscription-usage"]):
            with self.subTest(flags=flags), contextlib.redirect_stdout(io.StringIO()):
                self.assertEqual(cli.main(["run", "--output", str(self.output), *flags]), 2)
                self.assertFalse(self.output.exists())

    def test_existing_directory_and_symlink_are_untouched(self):
        existing = self.root / "existing"
        existing.mkdir()
        marker = existing / "marker"
        marker.write_bytes(b"preserve")
        for output in (existing, self.root / "alias"):
            if output != existing:
                output.symlink_to(existing, target_is_directory=True)
            with patch.object(supervised.subprocess, "Popen") as launch:
                result = supervised.run_supervised_pilot(
                    output, supervised_pilot=True, accept_subscription_usage=True, platform="darwin"
                )
                self.assertNotEqual(result["status"], "supervised_pilot_passed")
                launch.assert_not_called()
            self.assertEqual(marker.read_bytes(), b"preserve")
            self.assertEqual([p.name for p in existing.iterdir()], ["marker"])

    def test_unsupported_platform_refuses_without_side_effects(self):
        result = supervised.run_supervised_pilot(
            self.output, supervised_pilot=True, accept_subscription_usage=True, platform="unsupported"
        )
        self.assertNotEqual(result["status"], "supervised_pilot_passed")
        self.assertFalse(self.output.exists())

    def test_deadline_cannot_be_disabled_or_extended(self):
        for value in (0, -1, 121, float("nan"), float("inf")):
            with self.subTest(value=value):
                result = supervised.run_supervised_pilot(
                    self.output, supervised_pilot=True, accept_subscription_usage=True,
                    platform="darwin", deadline_seconds=value,
                )
                self.assertNotEqual(result["status"], "supervised_pilot_passed")
                self.assertFalse(self.output.exists())

    def test_api_login_cannot_consume_the_subscription_only_admission(self):
        result = self.run_pilot("api-auth")
        self.assertNotEqual(result["status"], "supervised_pilot_passed", result)
        self.assertFalse(self.binary.with_suffix(".submitted").exists())

    def test_native_exit_and_stream_failures_cannot_pass_with_correct_bytes(self):
        for mode in (
            "nonzero", "error", "nested-error", "missing-terminal", "malformed", "nonobject",
            "partial", "duplicate", "after-terminal",
        ):
            with self.subTest(mode=mode):
                self.output = self.root / mode
                result = self.run_pilot(mode)
                self.assertNotEqual(result["status"], "supervised_pilot_passed", result)
                self.assertEqual((self.output / "candidate/README.md").read_bytes(), AFTER)
                self.assertTrue((self.output / "result.json").is_file())

    def test_bytes_scope_metadata_and_original_changes_fail(self):
        for mode in ("wrong", "extra", "symlink", "mode", "original", "original-extra", "checker"):
            with self.subTest(mode=mode):
                self.output = self.root / mode
                result = self.run_pilot(mode)
                self.assertNotEqual(result["status"], "supervised_pilot_passed", result)
                self.assertTrue((self.output / "result.json").is_file())

    def assert_reaped(self, result):
        with self.assertRaises(ProcessLookupError):
            os.kill(result["pid"], 0)

    def test_deadline_stops_the_actual_owned_child(self):
        started = time.monotonic()
        result = self.run_pilot("timeout", deadline_seconds=0.2, grace_seconds=0.2)
        self.assertNotEqual(result["status"], "supervised_pilot_passed", result)
        self.assertLess(time.monotonic() - started, 3)
        self.assert_reaped(result)

    def test_overflow_stops_early_and_retains_only_bounded_capture(self):
        started = time.monotonic()
        result = self.run_pilot("overflow", deadline_seconds=5, grace_seconds=0.2)
        self.assertNotEqual(result["status"], "supervised_pilot_passed", result)
        self.assertLess(time.monotonic() - started, 3)
        self.assertLessEqual((self.output / "captures/stdout.bin").stat().st_size, 65536)
        self.assert_reaped(result)

    def test_keyboard_interrupt_reaps_child_and_persists_interruption(self):
        with patch.object(supervised, "_read_bounded", side_effect=KeyboardInterrupt):
            result = self.run_pilot("timeout", grace_seconds=0.2)
        self.assertEqual(result["status"], "supervised_pilot_interrupted", result)
        self.assert_reaped(result)
        self.assertEqual(
            json.loads((self.output / "result.json").read_text())["status"], result["status"]
        )

    def test_capture_exception_cannot_leave_the_owned_child_running(self):
        with patch.object(supervised, "_read_bounded", side_effect=OSError("capture unavailable")):
            result = self.run_pilot("timeout", grace_seconds=0.2)
        self.assertNotEqual(result["status"], "supervised_pilot_passed", result)
        self.assert_reaped(result)
        self.assertTrue((self.output / "result.json").is_file())

    def test_output_inside_the_current_checkout_is_refused_before_launch(self):
        with patch.object(supervised.Path, "cwd", return_value=self.root):
            with patch.object(supervised.subprocess, "Popen") as launch:
                result = supervised.run_supervised_pilot(
                    self.output, supervised_pilot=True, accept_subscription_usage=True,
                    platform="darwin",
                )
                self.assertNotEqual(result["status"], "supervised_pilot_passed")
                launch.assert_not_called()
        self.assertFalse(self.output.exists())

    def test_output_cannot_inherit_another_repository_root(self):
        (self.root / ".git").mkdir()
        with patch.object(supervised.subprocess, "Popen") as launch:
            result = supervised.run_supervised_pilot(
                self.output, supervised_pilot=True, accept_subscription_usage=True, platform="darwin"
            )
            self.assertNotEqual(result["status"], "supervised_pilot_passed")
            launch.assert_not_called()
        self.assertFalse(self.output.exists())

    def test_validation_mutation_after_successful_check_is_rejected(self):
        checker = supervised._run_checker

        def mutate(check, candidate):
            result = checker(check, candidate)
            if candidate.name == "validation":
                (candidate / "README.md").write_bytes(b"mutation after checker exit\n")
            return result

        with patch.object(supervised, "_run_checker", side_effect=mutate):
            result = self.run_pilot()
        self.assertNotEqual(result["status"], "supervised_pilot_passed", result)

    def test_checker_has_no_inherited_secret_and_network_is_denied(self):
        checker = self.root / "checker.py"
        checker.write_text(
            "import os, socket\n"
            "assert os.environ.get('CREWSHAL_TEST_SECRET') is None\n"
            "assert os.environ.get('HOME') is None\n"
            "assert os.environ.get('CODEX_HOME') is None\n"
            "try:\n"
            " socket.socket().connect(('127.0.0.1', 9))\n"
            "except PermissionError:\n"
            " print('network denied')\n"
            "else:\n"
            " raise AssertionError('network was allowed')\n"
        )
        with patch.dict(os.environ, {"CREWSHAL_TEST_SECRET": "fixture-secret"}):
            result = supervised._run_checker(checker, self.root)
        self.assertEqual(result["exit_code"], 0, result)
        self.assertEqual(result["stdout"], b"network denied\n")


if __name__ == "__main__":
    unittest.main()
