"""Capture real deterministic baseline effects without product model requests."""

from datetime import datetime, timedelta, timezone
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import time
import unittest

from crewshal.bugfix_baseline import (
    BugfixBaseline, BugfixPolicy, BugfixPreparation, capture_bugfix_baseline, check_toolchain,
)
from crewshal.candidate import prepare_candidate
from crewshal.contracts import Approval, Attempt, Binding, CheckDefinition, Evidence, Run, Task, record_digest
from crewshal.discovery import discover
from crewshal.durable import CoordinatorStore
from crewshal.integration import scope_digest
from crewshal.model import HumanDecision, decide, digest, model_digest
from crewshal.runtime import ProcessObservation


PROFILE = "(version 1)(allow default)(deny network*)"
CHECK = b'''import os, socket, sys
assert "HOME" not in os.environ and not any("KEY" in k or "TOKEN" in k for k in os.environ)
try:
    socket.socket().connect(("127.0.0.1", 9))
except PermissionError:
    pass
else:
    raise AssertionError("network denial was not effective")
print("BASELINE: expected defect")
sys.exit(1)
'''
STDOUT = b"BASELINE: expected defect\n"


@unittest.skipUnless(sys.platform == "darwin" and shutil.which("sandbox-exec"), "native deterministic check fixture")
class BugfixBaselineTests(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name).resolve()
        original = self.root / "original"
        original.mkdir()
        (original / "README.md").write_bytes(b"before\n")
        (original / "pyproject.toml").write_bytes(b'[project]\nname="baseline-fixture"\n')
        self.baseline = self.root / "baseline"
        self.initial = prepare_candidate(original, self.baseline, ["README.md", "pyproject.toml"])
        proposal = discover(self.baseline)
        self.model = decide(proposal, [HumanDecision(
            fact_id=f.id, action="confirm" if f.value is not None else "reject",
            reason="Explicit deterministic fixture owner decision.",
        ) for f in proposal.facts])
        script = self.root / "check.py"
        script.write_bytes(CHECK)
        executable = Path(sys.executable).resolve()
        self.check = CheckDefinition(
            id="check", argv=[str(executable), "-I", "-B", str(script), "."], cwd=".",
            environment=digest(b"{}"), toolchain=check_toolchain(digest(executable.read_bytes()), digest(CHECK)),
        )
        self.task = Task(id="task", requirement="Fix the captured defect.", checks=[self.check])
        self.policy = BugfixPolicy(
            id="run", repository=digest(b"fixture-repository"), revision="a" * 40,
            included_paths=["README.md", "pyproject.toml"], allowed_paths=["README.md"],
            initial=record_digest(self.initial), model=model_digest(self.model), task=record_digest(self.task),
            definition=self.check, check_program=digest(CHECK), interpreter=digest(executable.read_bytes()),
            expected_exit_code=1, expected_stdout=digest(STDOUT), expected_stderr=digest(b""),
            baseline_profile=digest(PROFILE.encode()),
        )
        self.binding = Binding(
            model=model_digest(self.model), task=record_digest(self.task), policy=record_digest(self.policy),
            scope=scope_digest(["README.md"]), candidate=record_digest(self.initial),
        )
        self.preparation = BugfixPreparation(
            id="run", project_id=self.model.project_id, binding=self.binding, initial=self.initial,
            policy=record_digest(self.policy), excluded_files=0, excluded_paths_digest=digest(b"[]"),
        )
        self.store = CoordinatorStore(self.root / "state")
        self.addCleanup(self.store.close)
        with self.store.transaction():
            for kind, record in (("project", self.model), ("task", self.task),
                                 ("bugfix_policy", self.policy), ("bugfix_preparation", self.preparation)):
                self.store._put(kind, record.project_id if kind == "project" else record.id, record, 0)
        self.store.create_run(Run(id="run", task_id="task", binding=self.binding), self.model.project_id)
        self.store.acquire("run", "lease")
        self.store.owner_approval(Approval(id="owner", run_id="run", binding=self.binding,
                                          owner="fixture-owner", reason="Admit only this deterministic check fixture."))
        started = datetime.now(timezone.utc)
        clock = time.monotonic()
        completed = subprocess.run(
            ["/usr/bin/sandbox-exec", "-p", PROFILE, *self.check.argv], cwd=self.baseline,
            env={}, capture_output=True, timeout=5,
        )
        self.assertEqual((completed.returncode, completed.stdout, completed.stderr), (1, STDOUT, b""))
        self.observation = ProcessObservation(
            started=started, ended=datetime.now(timezone.utc), elapsed_seconds=time.monotonic() - clock,
            exit_code=completed.returncode, stdout_complete=True, stderr_complete=True, tree_stopped=True,
        )

    def capture(self, **changes):
        values = dict(
            run_id="run", project_id=self.model.project_id, current=self.binding, expected_run_version=1,
            initial=self.initial, baseline_root=self.baseline, observed=self.check,
            observation=self.observation, stdout=STDOUT, stderr=b"", profile=digest(PROFILE.encode()),
            environment=self.check.environment, toolchain=self.check.toolchain,
            credential_free=True, network_disabled=True, token="lease",
        )
        return capture_bugfix_baseline(self.store, **{**values, **changes})

    def replace(self, record, **changes):
        return type(record).model_validate({**record.model_dump(), **changes})

    def test_real_expected_failure_is_durable_and_is_not_candidate_evidence(self):
        receipt = self.capture()
        self.assertFalse(receipt.execution_allowed)
        self.assertEqual(self.store.get("bugfix_baseline", "run", BugfixBaseline)[0], receipt)
        self.assertEqual((self.store.directory / "artifacts" / receipt.stdout).read_bytes(), STDOUT)
        self.assertEqual(self.store.records("evidence", Evidence), [])
        self.assertEqual(self.store.records("attempt", Attempt), [])
        self.assertEqual(self.store.get("run", "run", Run)[0].state, "ready")
        self.store._verify_artifact(record_digest(receipt))
        with self.assertRaises(ValueError):
            self.capture()

    def test_wrong_failure_success_incomplete_and_oversized_captures_refuse(self):
        cases = [
            {"stdout": b"unrelated failure\n"}, {"stderr": b"unrelated error"},
            {"stdout": b"x" * 65537}, {"stderr": b"x" * 65537},
            {"observation": self.replace(self.observation, exit_code=0)},
            {"observation": self.replace(self.observation, termination="timeout")},
            {"observation": self.replace(self.observation, stdout_complete=False)},
            {"observation": self.replace(self.observation, stderr_complete=False)},
            {"observation": self.replace(self.observation, tree_stopped=False)},
        ]
        for values in cases:
            with self.subTest(values=list(values)), self.assertRaises(ValueError):
                self.capture(**values)
        self.assertEqual(self.store.records("bugfix_baseline", BugfixBaseline), [])

    def test_stale_forged_profile_check_version_and_isolation_refuse(self):
        cases = [
            {"current": self.replace(self.binding, policy=digest(b"forged"))},
            {"current": self.replace(self.binding, task=digest(b"forged-task"))},
            {"current": self.replace(self.binding, model=digest(b"forged-model"))},
            {"current": self.replace(self.binding, candidate=digest(b"forged-source"))},
            {"current": self.replace(self.binding, scope=digest(b"forged-scope"))},
            {"profile": digest(b"other-profile")}, {"expected_run_version": 2},
            {"expected_run_version": True}, {"token": "wrong"},
            {"observed": self.replace(self.check, argv=["other-command"])},
            {"environment": digest(b"other-environment")}, {"toolchain": digest(b"other-toolchain")},
            {"credential_free": False}, {"network_disabled": False},
        ]
        for values in cases:
            with self.subTest(values=list(values)), self.assertRaises(ValueError):
                self.capture(**values)

    def test_mutated_source_and_existing_attempt_refuse(self):
        (self.baseline / "README.md").write_bytes(b"changed\n")
        with self.assertRaises(ValueError):
            self.capture()
        (self.baseline / "README.md").write_bytes(b"before\n")
        self.store.launch_intent(Attempt(id="worker", run_id="run", binding=self.binding,
                                         role="implementation", state="intent"), "lease")
        with self.assertRaises(ValueError):
            self.capture()

    def test_unadmitted_policy_and_absent_approval_refuse(self):
        with self.store.transaction():
            self.store.connection.execute("DELETE FROM records WHERE kind='approval'")
        with self.assertRaises(ValueError):
            self.capture()
        with self.assertRaises(ValueError):
            self.replace(self.policy, expected_exit_code=True)

    def test_policy_without_an_admitted_profile_cannot_capture(self):
        policy = self.replace(self.policy, baseline_profile=None)
        current = self.replace(self.binding, policy=record_digest(policy))
        preparation = self.replace(self.preparation, binding=current, policy=record_digest(policy))
        with self.store.transaction():
            self.store._put("bugfix_policy", "run", policy, 1)
            self.store._put("bugfix_preparation", "run", preparation, 1)
            self.store._put("run", "run", Run(id="run", task_id="task", binding=current), 1)
        with self.assertRaisesRegex(ValueError, "separately admitted profile"):
            self.capture(current=current, expected_run_version=2)

    def test_deadline_overrun_refuses_even_without_termination_flag(self):
        overrun = self.replace(self.observation, ended=self.observation.started + timedelta(seconds=6),
                               elapsed_seconds=6, termination=None)
        with self.assertRaisesRegex(ValueError, "deadline"):
            self.capture(observation=overrun)
        self.assertEqual(self.store.records("bugfix_baseline", BugfixBaseline), [])

    def test_preexisting_check_evidence_cannot_precede_a_baseline(self):
        with self.store.transaction():
            evidence = Evidence(
                id="earlier-check", run_id="run", attempt_id="untrusted-claim", binding=self.binding,
                kind="check", gate="check:check", status="passed", definition=self.check,
                started=self.observation.started, ended=self.observation.ended, exit_code=0,
                stdout=digest(b""), stderr=digest(b""),
            )
            self.store._artifact(digest(b""), b"")
            self.store._put("evidence", evidence.id, evidence, 0)
        with self.assertRaisesRegex(ValueError, "evidence"):
            self.capture()
        self.assertEqual(self.store.records("bugfix_baseline", BugfixBaseline), [])
        self.assertEqual(self.store.records("evidence", Evidence), [evidence])
