"""Prove prelaunch authority and durable refusal without launching controls."""

import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

from crewshal.bugfix_baseline import BugfixPolicy, check_toolchain
from crewshal.bugfix_command import python_binding
from crewshal.bugfix_validator import (
    CONTROL_PROGRAM, ValidatorControlAttempt, ValidatorProfile, capture_validator_controls, profile_proposal,
)
from crewshal.contracts import Approval, Binding, CheckDefinition, Run, Task, record_digest
from crewshal.discovery import discover
from crewshal.durable import CoordinatorStore
from crewshal.integration import scope_digest
from crewshal.model import HumanDecision, decide, digest, model_digest


class BugfixValidatorTests(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name).resolve()
        copy, scratch = self.root / "copy", self.root / "scratch"
        copy.mkdir()
        scratch.mkdir()
        (copy / "README.md").write_text("Fixture source.\n")
        (copy / "pyproject.toml").write_text('[project]\nname="validator-fixture"\n')
        self.source = copy / "source-control"
        self.source.write_bytes(b"source control\n")
        self.outside = self.root / "synthetic-canary"
        self.outside.write_bytes(b"synthetic credential control\n")
        script = self.root / "check.py"
        script.write_text('raise SystemExit(1)\n')
        probe = self.root / "probe.py"
        probe.write_text(CONTROL_PROGRAM)
        dependencies = self.root / "site-packages"
        dependencies.mkdir()
        (dependencies / "synthetic_dependency.py").write_text('value = 1\n')
        library = self.root / "synthetic-library.dylib"
        library.write_bytes(b"synthetic declared library bytes")
        invocation, binary, identity = python_binding(Path(sys.executable))
        environment = {"HOME": str(scratch / "empty-home"), "TMPDIR": str(scratch),
                       "PYTHONDONTWRITEBYTECODE": "1", "LANG": "C"}
        definition = CheckDefinition(id="check", argv=[str(invocation), "-I", "-B", str(script), "."],
            cwd=".", environment=digest(json.dumps(environment, sort_keys=True).encode()),
            toolchain=check_toolchain(digest(binary), digest(script.read_bytes()), digest(identity)))
        self.profile = profile_proposal(identifier="controls", definition=definition,
            interpreter_identity=digest(identity), copy_root=copy, scratch=scratch, probe_program=probe,
            read_roots=[dependencies, invocation.resolve().parent], extra_files=[library])
        proposal = discover(copy)
        model = decide(proposal, [HumanDecision(fact_id=f.id,
            action="confirm" if f.value is not None else "reject", reason="Explicit synthetic fixture decision.")
            for f in proposal.facts])
        task = Task(id="task", requirement="Fix the fixture defect.", checks=[definition])
        policy = BugfixPolicy(id="run", repository=digest(b"fixture"), revision="a" * 40,
            included_paths=["README.md"], allowed_paths=["README.md"], initial=digest(b"initial"),
            model=model_digest(model), task=record_digest(task), definition=definition,
            check_program=digest(script.read_bytes()), interpreter=digest(binary), interpreter_identity=digest(identity),
            expected_exit_code=1, expected_stdout=digest(b"red"), expected_stderr=digest(b""),
            baseline_profile=record_digest(self.profile))
        self.binding = Binding(model=model_digest(model), task=record_digest(task), policy=record_digest(policy),
                               scope=scope_digest(["README.md"]), candidate=policy.initial)
        self.store = CoordinatorStore(self.root / "state")
        self.addCleanup(self.store.close)
        with self.store.transaction():
            for kind, record in (("project", model), ("task", task), ("bugfix_policy", policy)):
                self.store._put(kind, model.project_id if kind == "project" else record.id, record, 0)
        self.store.create_run(Run(id="run", task_id="task", binding=self.binding), model.project_id)
        self.store.acquire("run", "lease")
        self.store.owner_approval(Approval(id="owner", run_id="run", binding=self.binding,
            owner="fixture-owner", reason="Only the synthetic control fixture is admitted."))

    def capture(self, **changes):
        values = dict(profile=self.profile, source_canary=self.source, outside_canary=self.outside,
                      token="lease", run_id="run")
        return capture_validator_controls(self.store, **{**values, **changes})

    def test_absent_owner_approval_refuses_before_launch(self):
        with self.store.transaction():
            self.store.connection.execute("DELETE FROM records WHERE kind='approval'")
        with patch("subprocess.Popen") as launch, self.assertRaisesRegex(ValueError, "owner approval"):
            self.capture()
        launch.assert_not_called()
        self.assertEqual(self.store.records("validator_control_attempt", ValidatorControlAttempt), [])

    def test_changed_profile_interpreter_check_probe_and_dependencies_refuse_before_launch(self):
        cases = [(self.root / "check.py", b"unapproved check"),
                 (self.root / "probe.py", b"unapproved probe"),
                 (self.root / "synthetic-library.dylib", b"changed non-site library"),
                 (self.root / "site-packages/synthetic_dependency.py", b"changed dependency")]
        for path, replacement in cases:
            original = path.read_bytes()
            path.write_bytes(replacement)
            with self.subTest(path=path.name), patch("subprocess.Popen") as launch, self.assertRaises(ValueError):
                self.capture()
            launch.assert_not_called()
            path.write_bytes(original)
        for field in ("interpreter_identity", "dependency_bindings"):
            profile = ValidatorProfile.model_validate({**self.profile.model_dump(), field: digest(b"changed")})
            with self.subTest(field=field), patch("subprocess.Popen") as launch, self.assertRaises(ValueError):
                self.capture(profile=profile)
            launch.assert_not_called()

    def test_launch_error_is_durable_and_cannot_replay_after_reopen(self):
        with patch("subprocess.Popen", side_effect=PermissionError("synthetic launch refusal")) as launch:
            with self.assertRaisesRegex(ValueError, "synthetic launch refusal"):
                self.capture()
        self.assertEqual(launch.call_count, 1)
        attempt = self.store.get("validator_control_attempt", "controls", ValidatorControlAttempt)[0]
        self.assertEqual(attempt.state, "failed")
        self.assertIsNone(attempt.observation)
        self.assertEqual(attempt.stdout, digest(b""))
        self.store._verify_artifact(record_digest(attempt))
        other = CoordinatorStore(self.root / "state")
        try:
            with patch("subprocess.Popen") as launch, self.assertRaisesRegex(ValueError, "already consumed"):
                capture_validator_controls(other, profile=self.profile, source_canary=self.source,
                    outside_canary=self.outside, token="lease", run_id="run")
            launch.assert_not_called()
        finally:
            other.close()

    def test_compiler_policy_digest_cannot_be_reused_after_policy_change(self):
        values = self.profile.model_dump()
        values["seatbelt_digest"] = digest(b"previous compiler policy")
        with self.assertRaisesRegex(ValueError, "compiled policy changed"):
            ValidatorProfile.model_validate(values)
        self.assertIn(f'(allow process-exec (literal {json.dumps(self.profile.definition.argv[0])}))',
                      self.profile.seatbelt())

    def test_profile_decode_and_policy_compile_do_not_read_declared_executable_bytes(self):
        with patch("crewshal.bugfix_command.python_binding",side_effect=AssertionError("unexpected byte read")):
            decoded=ValidatorProfile.model_validate_json(self.profile.model_dump_json())
            self.assertEqual(decoded.seatbelt(),self.profile.seatbelt())
