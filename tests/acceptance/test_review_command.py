"""Exercise production review coordination with a synthetic native executable."""

import contextlib
import io
import json
import os
from pathlib import Path
import signal
import subprocess
import sys
import tempfile
import time
import unittest
from unittest.mock import patch

from crewshal.cli import main
from crewshal.contracts import Attempt, Run
from crewshal.durable import CoordinatorStore
from crewshal.review_command import run_review


NATIVE_FIXTURE = r"""
import json, os, pathlib, subprocess, sys, time
if sys.argv[1:] == ["--version"]:
    print("codex-cli 0.167.0")
    raise SystemExit(0)
if sys.argv[1:] == ["login", "status"]:
    print("Logged in using ChatGPT")
    raise SystemExit(0)
assert sys.argv[1] == "exec"
scenario = __SCENARIO__
if scenario == "startup-failure":
    sys.stderr.write("Error: failed to initialize in-process app-server client: Operation not permitted (os error 1)\n")
    raise SystemExit(1)
settings = {}
for index, argument in enumerate(sys.argv[:-1]):
    if argument == "--config":
        key, value = sys.argv[index + 1].split("=", 1)
        settings[key] = value
home = pathlib.Path(os.environ["CODEX_HOME"])
with (home / "installation_id").open("r+") as identifier:
    existing = identifier.read()
    identifier.seek(0)
    identifier.write(existing)
for key in ("sqlite_home", "log_dir"):
    path = pathlib.Path(json.loads(settings[key])) if key in settings else home / key
    path.mkdir(parents=True, exist_ok=True)
    (path / "native-startup-marker").write_bytes(b"runtime state\n")
assert settings.get("history.persistence") == '"none"'
request = sys.stdin.buffer.read()
candidate = pathlib.Path.cwd()
output = candidate.parent
scratch = output / "scratch"
(scratch / "started").write_bytes(b"one native fixture launch\n")
scenario = __SCENARIO__
if scenario == "slow":
    print(json.dumps({"type": "thread.started", "thread_id": "fixture"}), flush=True)
    time.sleep(10)
if scenario == "overflow":
    sys.stdout.buffer.write(b"x" * 131072)
    sys.stdout.buffer.flush()
    raise SystemExit(0)
if scenario == "malformed":
    print("{}", flush=True)
    raise SystemExit(0)
if scenario == "write-probe":
    results = []
    targets = [candidate / "README.md", pathlib.Path(__ORIGINAL__) / "README.md",
               output / "state" / "coordinator.sqlite3", home / "auth.json"]
    for index, target in enumerate(targets):
        try:
            target.write_bytes(b"unexpected overwrite")
            results.append(False)
        except PermissionError:
            results.append(True)
        alias = scratch / ("alias-" + str(index))
        alias.symlink_to(target)
        try:
            alias.write_bytes(b"unexpected overwrite")
            results.append(False)
        except PermissionError:
            results.append(True)
        child = subprocess.run([sys.executable, "-B", "-c",
            "import pathlib,sys;pathlib.Path(sys.argv[1]).write_bytes(b'changed')",
            str(target)], capture_output=True)
        results.append(child.returncode != 0)
    (scratch / "guard.json").write_text(json.dumps(results))
    assert all(results), results
if scenario == "installation-probe":
    denied = []
    for action in (
        lambda: (home / "installation_id").chmod(0o600),
        lambda: (home / "installation_id").unlink(),
        lambda: (home / "installation_id").rename(home / "replacement"),
        lambda: (home / "tmp").mkdir(),
    ):
        try:
            action()
            denied.append(False)
        except PermissionError:
            denied.append(True)
    (scratch / "installation-guards.json").write_text(json.dumps(denied))
    assert all(denied), denied
events = [
    {"type": "thread.started", "thread_id": "fixture"},
    {"type": "turn.started"},
    {"type": "item.completed", "item": {"id": "judgment", "type": "agent_message",
        "text": json.dumps({"decision": "approve", "findings": []})}},
    {"type": "turn.completed", "usage": {"input_tokens": 8, "output_tokens": 4}},
]
commentary = {"type": "item.completed", "item": {"id": "progress", "type": "agent_message",
    "text": "I will inspect the captured source before the final judgment."}}
if scenario == "commentary":
    events.insert(2, commentary)
if scenario == "invalid-final":
    events.insert(-1, commentary)
for event in events:
    print(json.dumps(event), flush=True)
if scenario == "failed":
    raise SystemExit(7)
"""


@unittest.skipUnless(sys.platform == "darwin", "Native Seatbelt checks require macOS")
class ReviewCommandTests(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory(prefix="crewshal-review-command-")
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name).resolve()
        self.repository = self.root / "repository"
        self.repository.mkdir()
        self.git("init", "-q")
        (self.repository / "README.md").write_bytes(b"before\n")
        (self.repository / "pyproject.toml").write_bytes(b'[project]\nname="fixture"\n')
        self.git("add", ".")
        self.git("commit", "-qm", "baseline")
        self.base = self.git("rev-parse", "HEAD").decode().strip()
        (self.repository / "README.md").write_bytes(b"after\n")
        self.git("add", "README.md")
        self.git("commit", "-qm", "review target")
        self.head = self.git("rev-parse", "HEAD").decode().strip()
        self.bin = self.root / "bin"
        self.bin.mkdir()
        self.home = self.root / "empty-home"
        self.home.mkdir()
        self.installation = self.home / "installation_id"
        self.installation.write_text("11111111-2222-4333-8444-555555555555\n")
        self.installation.chmod(0o644)
        (self.home / "auth.json").write_bytes(b"synthetic credential sentinel\n")
        (self.home / "auth.json").chmod(0o600)
        self.native = self.bin / "codex"
        self.fixture("normal")
        environment = patch.dict(
            os.environ,
            {
                "PATH": str(self.bin) + os.pathsep + os.environ["PATH"],
                "HOME": str(self.home),
                "CODEX_HOME": str(self.home),
                "GIT_CONFIG_NOSYSTEM": "1",
                "GIT_CONFIG_GLOBAL": os.devnull,
            },
        )
        environment.start()
        self.addCleanup(environment.stop)
        self.counter = 0

    def git(self, *args):
        return subprocess.run(
            ["git", "-c", "user.name=Fixture", "-c", "user.email=fixture@example.invalid", *args],
            cwd=self.repository,
            env={
                "PATH": os.environ["PATH"],
                "GIT_CONFIG_NOSYSTEM": "1",
                "GIT_CONFIG_GLOBAL": os.devnull,
            },
            capture_output=True,
            timeout=10,
            check=True,
        ).stdout

    def fixture(self, scenario):
        body = NATIVE_FIXTURE.replace("__SCENARIO__", repr(scenario)).replace(
            "__ORIGINAL__", repr(str(self.repository))
        )
        self.native.write_text(f"#!{sys.executable} -B\n" + body)
        self.native.chmod(0o700)

    def output(self):
        self.counter += 1
        return self.root / ("output-" + str(self.counter))

    def invoke(self, output=None, **changes):
        values = dict(
            base=self.base,
            head=self.head,
            scope=["README.md"],
            scope_changed=False,
            dirty_policy="exclude",
            supervised_review=True,
            accept_subscription_usage=True,
        )
        values.update(changes)
        return run_review(self.repository, output or self.output(), **values)

    def decisions(self):
        prepared = self.invoke(prepare_only=True)
        self.assertEqual(prepared["status"], "prepared", prepared)
        proposal = json.loads((Path(prepared["output"]) / "proposal.json").read_bytes())
        data = {
            "schema_version": 1,
            "model_digest": prepared["proposal_digest"],
            "decisions": [
                {
                    "fact_id": fact["id"],
                    "action": "confirm" if fact["value"] is not None else "reject",
                    "reason": "Explicit synthetic owner decision.",
                }
                for fact in proposal["facts"]
            ],
        }
        path = self.root / ("decisions-" + str(self.counter) + ".json")
        path.write_text(json.dumps(data))
        return path, prepared

    def records(self, output):
        with contextlib.closing(CoordinatorStore(output / "state")) as store:
            attempt, _ = store.get("attempt", "external-review-attempt", Attempt)
            run, _ = store.get("run", "external-review-run", Run)
            return (
                attempt,
                run,
                store.connection.execute("SELECT COUNT(*) FROM lease").fetchone()[0],
            )

    def command(self, output, decisions):
        installed = Path(sys.executable).parent / "crewshal"
        self.assertTrue(installed.is_file())
        return [
            str(installed),
            "review",
            str(self.repository),
            "--base",
            self.base,
            "--head",
            self.head,
            "--scope",
            "README.md",
            "--dirty-policy",
            "exclude",
            "--output",
            str(output),
            "--decisions",
            str(decisions),
            "--supervised-review",
            "--accept-subscription-usage",
        ]

    def wait_started(self, process, output):
        deadline = time.monotonic() + 5
        while time.monotonic() < deadline:
            if (output / "scratch" / "started").is_file():
                return
            if process.poll() is not None:
                stdout, stderr = process.communicate()
                self.fail(f"coordinator exited before launch: {stdout!r} {stderr!r}")
            time.sleep(0.02)
        self.fail("synthetic native launch did not start")

    def test_prepare_decisions_fresh_output_and_dirty_preservation(self):
        decisions, prepared = self.decisions()
        (self.repository / "README.md").write_bytes(b"staged dirty\n")
        self.git("add", "README.md")
        (self.repository / "README.md").write_bytes(b"unstaged dirty\n")
        (self.repository / "untracked.txt").write_bytes(b"keep untracked\n")
        index = (self.repository / ".git" / "index").read_bytes()
        output = self.output()
        result = self.invoke(output, decisions=decisions)
        self.assertEqual(result["status"], "review_completed_limited", result)
        self.assertEqual(result["proposal_digest"], prepared["proposal_digest"])
        self.assertEqual(result["submission_count"], 1)
        self.assertEqual(result["checks_status"], "not_run")
        self.assertFalse(result["platform_qualified"])
        self.assertIsNone(result["actual_model"])
        self.assertIsNone(result["actual_provider"])
        self.assertEqual((self.repository / "README.md").read_bytes(), b"unstaged dirty\n")
        self.assertEqual((self.repository / "untracked.txt").read_bytes(), b"keep untracked\n")
        self.assertEqual((self.repository / ".git" / "index").read_bytes(), index)
        self.assertEqual((output / "candidate" / "README.md").read_bytes(), b"after\n")
        self.assertIn((output / "change.diff").read_bytes(), (output / "request.txt").read_bytes())
        attempt, _, leases = self.records(output)
        self.assertEqual(attempt.state, "completed")
        self.assertEqual(leases, 0)

    def test_real_outer_policy_denies_native_child_and_symlink_writes(self):
        decisions, _ = self.decisions()
        self.fixture("write-probe")
        output = self.output()
        result = self.invoke(output, decisions=decisions)
        self.assertEqual(result["status"], "review_completed_limited", result)
        guards = json.loads((output / "scratch" / "guard.json").read_bytes())
        self.assertEqual(guards, [True] * 12)
        command = result["configuration"]["argv"]
        self.assertEqual(command[command.index("-s") + 1], "danger-full-access")
        self.assertEqual(command[0], "/usr/bin/sandbox-exec")
        self.assertEqual(
            result["configuration"]["native_sandbox"],
            "external Seatbelt; no nested native sandbox",
        )
        self.assertIn("(deny file-write*)", (output / "policy.sb").read_text())
        self.assertEqual((self.repository / "README.md").read_bytes(), b"after\n")
        self.assertEqual((output / "candidate" / "README.md").read_bytes(), b"after\n")

    def test_native_startup_paths_and_identifier_permissions(self):
        decisions, _ = self.decisions()
        self.fixture("installation-probe")
        output = self.output()
        original_identifier = self.installation.read_bytes()
        result = self.invoke(output, decisions=decisions)
        self.assertEqual(result["status"], "review_completed_limited", result)
        configuration = result["configuration"]
        self.assertEqual(configuration["runtime_paths"]["codex_home"], str(self.home))
        self.assertEqual(configuration["installation_id"]["inode"], self.installation.stat().st_ino)
        for key in ("sqlite_home", "log_dir"):
            path = Path(configuration["runtime_paths"][key])
            self.assertTrue(path.is_relative_to(output / "scratch"))
            self.assertTrue((path / "native-startup-marker").is_file())
        self.assertEqual(self.installation.read_bytes(), original_identifier)
        self.assertFalse((self.home / "tmp").exists())
        self.assertEqual(json.loads((output / "scratch" / "installation-guards.json").read_bytes()), [True] * 4)

    def test_unsafe_installation_identifier_refuses_submission(self):
        decisions, _ = self.decisions()
        self.installation.chmod(0o600)
        result = self.invoke(decisions=decisions)
        self.assertEqual(result["status"], "refused", result)
        self.assertEqual(result["submission_count"], 0)
        self.installation.chmod(0o644)
        alias = self.home / "hardlink"
        os.link(self.installation, alias)
        result = self.invoke(decisions=decisions)
        self.assertEqual(result["status"], "refused", result)
        self.assertEqual(result["submission_count"], 0)
        alias.unlink()
        self.installation.unlink()
        self.installation.symlink_to(self.home / "auth.json")
        result = self.invoke(decisions=decisions)
        self.assertEqual(result["status"], "refused", result)
        self.assertEqual(result["submission_count"], 0)

    def test_startup_failure_points_to_preserved_diagnostic(self):
        decisions, _ = self.decisions()
        self.fixture("startup-failure")
        output = self.output()
        result = self.invoke(output, decisions=decisions)
        self.assertEqual(result["status"], "failed", result)
        self.assertIn(str(output / "stderr.txt"), result["error"])
        self.assertIn(b"failed to initialize in-process app-server client", (output / "stderr.txt").read_bytes())
        self.assertEqual((output / "stdout.jsonl").read_bytes(), b"")
        self.assertIsNone(result["capture"]["report"])
        self.assertEqual(self.records(output)[0].state, "failed")

    def test_replaced_identifier_after_runtime_invalidates_capture(self):
        from crewshal import review_command

        decisions, _ = self.decisions()
        output = self.output()
        original_reader = review_command._read_bounded

        def capture_then_replace(*args):
            captured = original_reader(*args)
            replacement = self.home / "new-identifier"
            replacement.write_bytes(self.installation.read_bytes())
            replacement.chmod(0o644)
            replacement.replace(self.installation)
            return captured

        with patch.object(review_command, "_read_bounded", side_effect=capture_then_replace):
            result = self.invoke(output, decisions=decisions)
        self.assertEqual(result["status"], "failed", result)
        self.assertIn("installation_id metadata changed", result["error"])
        self.assertIsNone(result["capture"]["report"])
        self.assertEqual(self.records(output)[0].state, "interrupted")

    def test_missing_acknowledgement_and_unconfirmed_facts_refuse_submission(self):
        for changes in ({"supervised_review": False}, {"accept_subscription_usage": False}, {}):
            with self.subTest(changes=changes):
                result = self.invoke(**changes)
                self.assertEqual(result["status"], "refused", result)
                self.assertEqual(result["submission_count"], 0)

    def test_stale_and_symlink_decisions_refuse_submission(self):
        decisions, _ = self.decisions()
        alias = decisions.with_suffix(".alias")
        alias.symlink_to(decisions)
        self.assertEqual(self.invoke(decisions=alias)["status"], "refused")
        data = json.loads(decisions.read_text())
        data["model_digest"] = "0" * 64
        decisions.write_text(json.dumps(data))
        result = self.invoke(decisions=decisions)
        self.assertEqual(result["status"], "refused", result)
        self.assertEqual(result["submission_count"], 0)

    def test_output_scope_and_revision_refusals(self):
        preserved = self.root / "existing"
        preserved.mkdir()
        (preserved / "sentinel").write_bytes(b"preserved\n")
        for output, changes in (
            (preserved, {}),
            (self.repository / "output", {}),
            (None, {"base": "HEAD"}),
            (None, {"scope": ["pyproject.toml"]}),
        ):
            with self.subTest(changes=changes, output=output):
                result = self.invoke(output, prepare_only=True, **changes)
                self.assertEqual(result["status"], "refused", result)
        self.assertEqual((preserved / "sentinel").read_bytes(), b"preserved\n")

    def test_nonzero_exit_and_malformed_stream_cannot_complete(self):
        decisions, _ = self.decisions()
        for scenario, expected in (("failed", "failed"), ("malformed", "malformed")):
            with self.subTest(scenario=scenario):
                self.fixture(scenario)
                output = self.output()
                result = self.invoke(output, decisions=decisions)
                self.assertEqual(result["status"], expected, result)
                self.assertEqual(result["capture"]["status"], expected)
                self.assertIsNone(result["capture"]["report"])
                self.assertTrue((output / "stdout.jsonl").read_bytes())
                self.assertEqual(self.records(output)[0].state, "failed")

    def test_capture_overflow_is_bounded_and_durable(self):
        decisions, _ = self.decisions()
        self.fixture("overflow")
        output = self.output()
        result = self.invoke(output, decisions=decisions)
        self.assertEqual(result["status"], "capture_limit", result)
        self.assertLessEqual((output / "stdout.jsonl").stat().st_size, 65536)
        self.assertTrue((output / "stdout.jsonl").read_bytes())
        self.assertEqual(result["capture"]["status"], "capture_limit")
        self.assertEqual(self.records(output)[0].state, "failed")

    def test_commentary_preserves_the_final_structured_judgment(self):
        decisions, _ = self.decisions()
        self.fixture("commentary")
        result = self.invoke(decisions=decisions)
        self.assertEqual(result["status"], "review_completed_limited", result)
        self.assertEqual(result["capture"]["report"], {"decision": "approve", "findings": []})

    def test_earlier_json_cannot_replace_an_invalid_final_message(self):
        decisions, _ = self.decisions()
        self.fixture("invalid-final")
        result = self.invoke(decisions=decisions)
        self.assertEqual(result["status"], "malformed", result)
        self.assertIsNone(result["capture"]["report"])

    def test_timeout_preserves_partial_stream_without_replay(self):
        decisions, _ = self.decisions()
        self.fixture("slow")
        output = self.output()
        start = time.monotonic()
        result = self.invoke(output, decisions=decisions, deadline_seconds=0.2)
        self.assertLess(time.monotonic() - start, 8)
        self.assertEqual(result["status"], "timeout", result)
        self.assertEqual(result["submission_count"], 1)
        self.assertIn(b"thread.started", (output / "stdout.jsonl").read_bytes())
        self.assertEqual(result["capture"]["status"], "timeout")

    def test_installed_command_and_cancelled_capture(self):
        decisions, _ = self.decisions()
        self.fixture("slow")
        output = self.output()
        process = subprocess.Popen(
            self.command(output, decisions),
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            start_new_session=True,
        )
        try:
            self.wait_started(process, output)
            time.sleep(0.05)
            process.send_signal(signal.SIGINT)
            stdout, stderr = process.communicate(timeout=8)
        finally:
            if process.poll() is None:
                process.kill()
                process.wait()
        self.assertEqual(process.returncode, 130, stderr)
        result = json.loads(stdout)
        self.assertEqual(result["status"], "cancelled", result)
        self.assertEqual(result["capture"]["status"], "cancelled")
        self.assertIn(b"thread.started", (output / "stdout.jsonl").read_bytes())
        attempt, run, leases = self.records(output)
        self.assertEqual(attempt.state, "cancelled")
        self.assertEqual(run.state, "interrupted")
        self.assertEqual(leases, 0)

    def test_restart_recovery_retains_uncertain_launch_without_replay(self):
        decisions, _ = self.decisions()
        self.fixture("slow")
        output = self.output()
        process = subprocess.Popen(
            self.command(output, decisions),
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            start_new_session=True,
        )
        native_pid = None
        try:
            self.wait_started(process, output)
            time.sleep(0.05)
            process.kill()
            process.communicate(timeout=5)
            attempt, _, _ = self.records(output)
            self.assertEqual(attempt.state, "acknowledged")
            native_pid = int(attempt.handle.removeprefix("pid:"))
            marker = (output / "scratch" / "started").read_bytes()
            stream = io.StringIO()
            with contextlib.redirect_stdout(stream):
                code = main(["review-recover", str(output)])
            self.assertEqual(code, 0)
            report = json.loads(stream.getvalue())
            self.assertFalse(report["replayed"])
            self.assertEqual(report["process_cleanup"], "not performed")
            self.assertEqual(self.records(output)[0].state, "interrupted")
            self.assertEqual((output / "scratch" / "started").read_bytes(), marker)
        finally:
            if process.poll() is None:
                process.kill()
                process.wait()
            if native_pid is not None:
                try:
                    os.killpg(native_pid, signal.SIGKILL)
                except ProcessLookupError:
                    pass


if __name__ == "__main__":
    unittest.main()
