"""Run the staged CLI seams with two explicit provider-free native emulators.

All accounts, provider names, models, and reports are synthetic fixture inputs.
These tests exercise producer boundaries. They provide no live qualification.
"""

from pathlib import Path
import contextlib
import io
import json
import shutil
import sys
import unittest
import venv
from unittest.mock import patch

from crewshal.bugfix_baseline import BugfixPolicy
from crewshal.bugfix_command import prepare_bugfix
from crewshal.bugfix_flow import StagePlan, prepare_stages, stage_step
from crewshal.bugfix_native import NativeAdmission, NativeCapture, NativeProfile
from crewshal.bugfix_review import BugfixReview, claude_usage_model, review_auth_recovery_profile
from crewshal.contracts import Approval, Attempt, Run, record_digest
from crewshal.durable import CoordinatorStore
from crewshal.model import DecisionBatch, HumanDecision, ProjectModel, digest
from tests.acceptance import test_bugfix_command as command_fixture
from tests.acceptance import test_bugfix_native as native_fixture

CHECK = br'''from pathlib import Path
import sys
passed = Path(sys.argv[1], "README.md").read_bytes() == b"fixed fixture candidate\n"
print("CHECK: passed" if passed else "BASELINE: expected defect")
raise SystemExit(0 if passed else 1)
'''


@unittest.skipUnless(sys.platform=="darwin" and shutil.which("sandbox-exec"),"finite native process fixture")
class StagedFlowTests(unittest.TestCase):
    def setUp(self):
        self.reversed_roles = self._testMethodName == "test_reversed_roles_bind_claude_edit_and_codex_review"
        self.multiple_paths = self._testMethodName == "test_multiple_scoped_files_reach_review"
        fixture=command_fixture.BugfixCommandTests("test_preparation_preserves_original_and_creates_no_execution_records")
        fixture.setUp()
        self.addCleanup(fixture.doCleanups)
        self.f=fixture
        program = CHECK
        if self.multiple_paths:
            program = CHECK.replace(
                b' == b"fixed fixture candidate\\n"',
                b' == b"fixed fixture candidate\\n" and Path(sys.argv[1], "bug.py").read_bytes() == b"value = True\\n"',
            )
        fixture.program.write_bytes(program)
        values=dict(revision=fixture.revision,included_paths=["README.md","bug.py","pyproject.toml"],
            allowed_path=["README.md", "bug.py"] if self.multiple_paths else "README.md",
            requirement="Fix the synthetic project check.",check_program=fixture.program,
            check_sha256=digest(program),interpreter=Path(sys.executable),expected_exit_code=1,
            expected_stdout=digest(b"BASELINE: expected defect\n"),expected_stderr=digest(b""),dirty_policy="exclude",prepare_only=True)
        prepare_bugfix(fixture.repository,fixture.root/"proposal",**values)
        proposal=ProjectModel.model_validate_json((fixture.root/"proposal/project.json").read_bytes())
        batch=DecisionBatch(schema_version=1,model_digest=__import__("crewshal.model",fromlist=["model_digest"]).model_digest(proposal),
            decisions=[HumanDecision(fact_id=f.id,action="confirm" if f.value is not None else "reject",
                reason="Explicit synthetic fixture decision.") for f in proposal.facts])
        decisions=fixture.root/"decisions.json"
        decisions.write_text(batch.model_dump_json())
        prepare_bugfix(fixture.repository,fixture.root/"prepared",decisions=decisions,**values)
        home=fixture.root/"native-home"
        code_home=home/".codex"
        code_home.mkdir(parents=True)
        (code_home/"installation_id").write_text("00000000-0000-4000-8000-000000000003")
        (code_home/"installation_id").chmod(0o644)
        codex=fixture.root/"fixture-codex"
        rpc_program = native_fixture.RPC_FIXTURE
        if self.multiple_paths:
            rpc_program = rpc_program.replace(
                '        pathlib.Path("README.md").write_bytes(b"fixed fixture candidate\\n")',
                '        pathlib.Path("README.md").write_bytes(b"fixed fixture candidate\\n")\n'
                '        pathlib.Path("bug.py").write_bytes(b"value = True\\n")',
            )
        if self.reversed_roles:
            rpc_program = rpc_program.replace('assert "item/completed" in opt_out', 'assert "item/completed" not in opt_out')
            rpc_program = rpc_program.replace(
                '        pathlib.Path("README.md").write_bytes(b"fixed fixture candidate\\n")',
                '        assert "outputSchema" in request["params"]\n'
                '        assert "Complete diff follows:" in request["params"]["input"][0]["text"]\n'
                '        assert pathlib.Path("README.md").read_bytes() == b"fixed fixture candidate\\n"',
            ).replace(
                '        emit({"method":"turn/completed"',
                '        emit({"method":"item/completed","params":{"threadId":"synthetic-thread",'
                '"turnId":"synthetic-turn","item":{"type":"agentMessage","phase":"final_answer",'
                '"text":json.dumps({"decision":"approve","findings":[]})}}})\n'
                '        emit({"method":"turn/completed"',
            )
        codex.write_text(f"#!{sys.executable}\nIGNORE_TURN=False\n"+rpc_program)
        codex.chmod(0o700)
        claude=fixture.root/"fixture-claude"
        claude.write_text(f"#!{sys.executable}\n"+'''import json,sys
if sys.argv[1:]==["--version"]:
    print("2.1.322 (Claude Code)")
elif sys.argv[1:3]==["auth","status"]:
    print(json.dumps({"loggedIn":True,"authMethod":"claude.ai","apiProvider":"firstParty","email":"synthetic-only@example.invalid"}))
else:
    request=sys.stdin.read()
    assert "Complete diff follows:" in request
    assert "--tools" in sys.argv and sys.argv[sys.argv.index("--tools")+1]==""
    print(json.dumps({"type":"result","subtype":"success","is_error":False,"session_id":"synthetic-session",
        "structured_output":{"decision":"approve","findings":[]},
        "modelUsage":{"claude-sonnet-4-6":{"provider":"firstParty","canonicalModel":"pricing-only-id"}}}))
''')
        if self.reversed_roles:
            claude.write_text(
                claude.read_text().replace('assert "Complete diff follows:" in request',
                                           'assert "Complete source follows:" in request')
                .replace('"decision":"approve","findings":[]',
                         '"before":open("README.md").read(),"after":"fixed fixture candidate\\n"'),
            )
        if self.multiple_paths:
            claude.write_text(claude.read_text().replace(
                'assert "Complete diff follows:" in request',
                'assert "Complete diff follows:" in request and "a/README.md" in request and "a/bug.py" in request',
            ))
        if self._testMethodName=="test_failed_version_receipt_does_not_claim_an_auth_response":
            claude.write_text(claude.read_text().replace('print("2.1.322 (Claude Code)")','print("0.0.0 synthetic mismatch")'))
        if self._testMethodName == "test_signed_out_preflight_allows_one_separate_review_recovery":
            claude.write_text(claude.read_text().replace(
                'elif sys.argv[1:3]==["auth","status"]:',
                '''elif sys.argv[1:3]==["auth","status"]:
    import os
    from pathlib import Path
    marker = Path(os.environ["TMPDIR"]) / "auth-checked"
    if not marker.exists():
        marker.touch()
        config = Path(os.environ["HOME"]) / ".claude"
        print(json.dumps({"loggedIn":False,"authMethod":"none","apiProvider":"firstParty",
          "analyticsDisabled":False,"projectsDirectory":str(config/"projects"),
          "configDirectory":str(config),"loginExpiresAt":None},indent=2))
        sys.exit(1)
    assert os.environ["USER"]''',
            ).replace('"decision":"approve","findings":[]',
                      '"decision":"approve","findings":["A nonblocking observation."]'))
        claude.chmod(0o700)
        self.area=fixture.root/"staged"
        self.stage_arguments=dict(codex=codex,claude=claude,implementation_model="synthetic-selected-model",
            review_model="synthetic-review-selection",native_home=home,codex_home=code_home,
            native_path="/usr/bin:/bin",validator_libraries=[Path("/opt/homebrew/opt/sqlite/lib/libsqlite3.dylib")],
            reverse_roles=self.reversed_roles)
        if self._testMethodName == "test_complete_real_process_fixture_path_keeps_candidate_approval_separate":
            self.stage_arguments["disabled_mcp_servers"] = ("synthetic.fixture-server",)
        proposal=prepare_stages(fixture.root/"prepared",self.area,**self.stage_arguments)
        self.assertEqual((proposal["runtime_submissions"],proposal["check_submissions"]),(0,0))

    def decision(self,candidate=False):
        store=CoordinatorStore(self.area/"state")
        try:
            plan=store.records("stage_plan",StagePlan)[0]
            run=store.get("run",plan.id,Run)[0]
            binding=run.binding if run else plan.binding
            decision=Approval(id="candidate-owner" if candidate else "task-owner",run_id=plan.id,binding=binding,
                owner="synthetic-fixture-owner",reason="Explicit fixture decision for this exact digest.")
        finally:
            store.close()
        path=self.f.root/("candidate-approval.json" if candidate else "task-approval.json")
        path.write_text(decision.model_dump_json())
        return stage_step(self.area,"approve-candidate" if candidate else "approve-task",path)

    def admit(self,review=False):
        store=CoordinatorStore(self.area/"state")
        try:
            plan=store.records("stage_plan",StagePlan)[0]
            run=store.get("run",plan.id,Run)[0]
            profile=store.get("native_profile",plan.review_profile if review else plan.implementation_profile,NativeProfile)[0]
            admission=NativeAdmission(id="review-admission" if review else "implementation-admission",run_id=run.id,
                binding=run.binding,profile=record_digest(profile),policy=digest(profile.seatbelt().encode()),
                owner="synthetic-fixture-owner",reason="Explicit finite provider-free emulator grant.",
                accept_subscription_usage=True,accept_external_write_profile=True,
                allow_backend_usage_read=review if self.reversed_roles else not review,
                allow_claude_auth_status=not review if self.reversed_roles else review)
        finally:
            store.close()
        path=self.f.root/(admission.id+".json")
        path.write_text(admission.model_dump_json())
        stage_step(self.area,"admit-native",path)
        return admission.id

    def test_complete_real_process_fixture_path_keeps_candidate_approval_separate(self):
        with patch("subprocess.Popen") as launch,self.assertRaises(ValueError):
            stage_step(self.area,"baseline")
        launch.assert_not_called()
        self.decision()
        self.assertEqual(stage_step(self.area,"baseline")["status"],"expected_failure_captured")
        admitted=self.admit()
        result=stage_step(self.area,"implement",admission_id=admitted)
        self.assertEqual(result["status"],"awaiting_candidate_approval")
        self.assertEqual(result["actual_model"],"synthetic-backend-model")
        with patch("subprocess.Popen") as launch,self.assertRaises(ValueError):
            stage_step(self.area,"check")
        launch.assert_not_called()
        self.decision(candidate=True)
        self.assertEqual(stage_step(self.area,"check")["status"],"candidate_check_passed")
        admitted=self.admit(review=True)
        result=stage_step(self.area,"review",admission_id=admitted)
        self.assertEqual(result["status"],"review_completed_limited")
        store=CoordinatorStore(self.area/"state")
        try:
            report=store.records("bugfix_review",BugfixReview)[0]
            self.assertTrue(report.independent)
            self.assertFalse(report.full_qualification)
            implementation=next(c for c in store.records("native_capture",NativeCapture) if c.thread_id)
            transcript=(store.directory/"artifacts"/implementation.stdout).read_bytes()
            self.assertNotIn(b"synthetic@example.invalid",transcript)
            self.assertNotIn(b"synthetic-private-plan",transcript)
            self.assertNotIn(b"synthetic-private-diagnostic",transcript)
            self.assertNotIn(b"synthetic.fixture-server",transcript)
            self.assertNotIn(b"synthetic-private-mcp-header",transcript)
            readback = json.loads(transcript)[1]["result"]["config"]["mcp_servers"]
            self.assertEqual(readback, {"disabled_count": 1, "profile": implementation.profile})
            self.assertIn(b"threadUsage",transcript)
            self.assertIn(b"turn/completed",transcript)
            self.assertIn(b'"method": "warning"',transcript)
        finally:
            store.close()
        self.assertEqual(self.f.inventory(),self.f.original)
        for action in ("baseline","implement","check","review"):
            with self.subTest(action=action),self.assertRaises(ValueError):
                stage_step(self.area,action,admission_id=admitted)
        self.assertEqual(stage_step(self.area,"inspect")["status"],"inspection_only")

    def test_reversed_roles_bind_claude_edit_and_codex_review(self):
        self.decision()
        self.assertEqual(stage_step(self.area, "baseline")["status"], "expected_failure_captured")
        implementation = stage_step(self.area, "implement", admission_id=self.admit())
        self.assertEqual(implementation["status"], "awaiting_candidate_approval")
        self.assertEqual(implementation["actual_provider"], "anthropic")
        self.assertEqual(implementation["actual_model"], "claude-sonnet-4-6")
        self.decision(candidate=True)
        self.assertEqual(stage_step(self.area, "check")["status"], "candidate_check_passed")
        result = stage_step(self.area, "review", admission_id=self.admit(review=True))
        self.assertEqual(result["status"], "review_completed_limited")
        self.assertEqual(result["actual_provider"], "openai")
        self.assertEqual(result["actual_model"], "synthetic-backend-model")
        self.assertEqual(self.f.inventory(), self.f.original)
        state = stage_step(self.area, "inspect")
        self.assertEqual(len(state["attempts"]), 2)
        report, = state["reviews"]
        self.assertTrue(report["independent"])
        self.assertFalse(report["full_qualification"])

    def test_multiple_scoped_files_reach_review(self):
        self.decision()
        self.assertEqual(stage_step(self.area, "baseline")["status"], "expected_failure_captured")
        result = stage_step(self.area, "implement", admission_id=self.admit())
        self.assertEqual(result["status"], "awaiting_candidate_approval")
        self.decision(candidate=True)
        self.assertEqual(stage_step(self.area, "check")["status"], "candidate_check_passed")
        result = stage_step(self.area, "review", admission_id=self.admit(review=True))
        self.assertEqual(result["status"], "review_completed_limited")
        self.assertEqual(self.f.inventory(), self.f.original)

    def test_passive_plan_has_no_run_or_approval_and_refuses_unapproved_check(self):
        store=CoordinatorStore(self.area/"state")
        try:
            self.assertEqual(store.records("run",Run),[])
            self.assertEqual(store.records("approval",Approval),[])
            policy=store.records("bugfix_policy",BugfixPolicy)[0]
            self.assertIsNotNone(policy.candidate_profile)
        finally:
            store.close()
        with patch("subprocess.Popen") as launch,self.assertRaises(ValueError):
            stage_step(self.area,"implement",admission_id="task-json-is-not-authority")
        launch.assert_not_called()

    def test_signed_out_preflight_allows_one_separate_review_recovery(self):
        self.decision()
        stage_step(self.area, "baseline")
        stage_step(self.area, "implement", admission_id=self.admit())
        self.decision(candidate=True)
        stage_step(self.area, "check")
        admission_id = self.admit(review=True)
        first = stage_step(self.area, "review", admission_id=admission_id)
        self.assertEqual(first["status"], "failed")
        with patch("subprocess.Popen") as launch, self.assertRaisesRegex(ValueError, "no automatic replay"):
            stage_step(self.area, "review", admission_id=admission_id)
        launch.assert_not_called()

        with contextlib.closing(CoordinatorStore(self.area / "state")) as store:
            plan = store.records("stage_plan", StagePlan)[0]
            run = store.get("run", plan.id, Run)[0]
            original = store.get("native_profile", plan.review_profile, NativeProfile)[0]
            with self.assertRaisesRegex(ValueError, "exact unsubmitted signed-out preflight"):
                review_auth_recovery_profile(store, run, original, "0" * 64)
            recovery = review_auth_recovery_profile(store, run, original, first["capture"])
            admission = NativeAdmission(
                id="fresh-review-admission", run_id=run.id, binding=run.binding,
                profile=record_digest(recovery), policy=digest(recovery.seatbelt().encode()),
                owner="fixture-owner", reason="Bind the separate review after signed-out preflight.",
                accept_external_write_profile=True, accept_subscription_usage=True,
                allow_claude_auth_status=True, recovery_review=first["capture"],
            )
        decision = self.f.root / "review-recovery.json"
        decision.write_text(admission.model_dump_json())
        stage_step(self.area, "admit-native", decision)
        with patch("crewshal.bugfix_review._native_review_response",
                   side_effect=ValueError("legacy approval schema refused notes")):
            retained = stage_step(self.area, "review", admission_id=admission.id)
        self.assertEqual(retained["status"], "failed")
        with patch("subprocess.Popen") as launch:
            result = stage_step(self.area, "read-review", admission_id=admission.id)
        launch.assert_not_called()
        self.assertEqual(result["status"], "review_completed_limited")
        with patch("subprocess.Popen") as launch, self.assertRaisesRegex(ValueError, "exact unsubmitted signed-out preflight"):
            stage_step(self.area, "review", admission_id=admission.id)
        launch.assert_not_called()
        with contextlib.closing(CoordinatorStore(self.area / "state")) as store:
            attempts = {attempt.id: attempt.state for attempt in store.records("attempt", Attempt)}
            report = store.get("bugfix_review", "r3-review-after-auth-readback", BugfixReview)[0]
        self.assertEqual(attempts, {"r3-implementation": "completed", "r3-review": "failed",
                                    "r3-review-after-auth": "failed"})
        self.assertEqual(report.readback_of, retained["capture"])
        self.assertEqual(report.advisory_findings, ["A nonblocking observation."])

    def test_changed_review_baseline_refuses_before_auth_or_review_launch(self):
        self.decision()
        stage_step(self.area,"baseline")
        stage_step(self.area,"implement",admission_id=self.admit())
        self.decision(candidate=True)
        stage_step(self.area,"check")
        admitted=self.admit(review=True)
        (self.area/"baseline-check/README.md").write_bytes(b"stale comparison baseline")
        with patch("subprocess.Popen") as launch,self.assertRaisesRegex(ValueError,"comparison baseline"):
            stage_step(self.area,"review",admission_id=admitted)
        launch.assert_not_called()

    def test_stage_output_inside_original_and_unrelated_inspection_refuse_without_mutation(self):
        rejected=self.f.repository/"bad-stage-output"
        with self.assertRaises(ValueError):
            prepare_stages(self.f.root/"prepared",rejected,**self.stage_arguments)
        self.assertFalse(rejected.exists())
        self.assertEqual(self.f.inventory(),self.f.original)
        unknown=self.f.root/"unrelated-output"
        unknown.mkdir()
        with self.assertRaises((ValueError,OSError)):
            stage_step(unknown,"inspect")
        self.assertEqual(list(unknown.iterdir()),[])
        (unknown/"plan.json").write_bytes((self.area/"plan.json").read_bytes())
        (unknown/"plan.json").chmod(0o600)
        with self.assertRaisesRegex(ValueError,"another output"):
            stage_step(unknown,"inspect")
        self.assertFalse((unknown/"state").exists())

    def test_failed_version_receipt_does_not_claim_an_auth_response(self):
        self.decision()
        stage_step(self.area,"baseline")
        stage_step(self.area,"implement",admission_id=self.admit())
        self.decision(candidate=True)
        stage_step(self.area,"check")
        result=stage_step(self.area,"review",admission_id=self.admit(review=True))
        self.assertEqual(result["status"],"failed")
        store=CoordinatorStore(self.area/"state")
        try:
            review=store.get("native_capture","r3-review",NativeCapture)[0]
            self.assertIsNone(review.account_response)
            self.assertEqual(review.effective_route,{})
            self.assertEqual((store.directory/"artifacts"/review.stdout).read_bytes(),b"")
        finally:
            store.close()

    def test_optional_virtualenv_hook_is_discovered_and_exactly_bound(self):
        from crewshal.bugfix_validator import ValidatorProfile, _dependency_digest
        selected=self.f.root/"plain-venv"
        venv.EnvBuilder(with_pip=False,symlinks=True).create(selected)
        suffix=Path("lib")/f"python{sys.version_info.major}.{sys.version_info.minor}"/"site-packages"
        actual_site=Path(sys.executable).parent.parent/suffix
        site=selected/suffix
        for name in ("pydantic","pydantic_core","annotated_types","typing_inspection"):
            shutil.copytree(actual_site/name,site/name,ignore=shutil.ignore_patterns("__pycache__"))
        shutil.copy2(actual_site/"typing_extensions.py",site/"typing_extensions.py")
        helper=site/"_virtualenv.py"
        self.assertFalse(helper.exists())
        self.f.prepare("plain-prepared",interpreter=selected/"bin/python",allowed_path="README.md",
                       expected_stdout=digest(b"BASELINE: expected defect\n"))
        proposed=prepare_stages(self.f.root/"plain-prepared",self.f.root/"plain-staged",**self.stage_arguments)
        self.assertEqual((proposed["runtime_submissions"],proposed["check_submissions"]),(0,0))
        profile=ValidatorProfile.model_validate_json((self.f.root/"plain-staged/baseline-profile.json").read_bytes())
        self.assertNotIn(str(helper),profile.read_files)
        hook=site/"_virtualenv.pth"
        hook.write_text("import _virtualenv\n")
        helper.write_text("value = 1\n")
        prepare_stages(self.f.root/"plain-prepared",self.f.root/"hook-staged",**self.stage_arguments)
        bound=ValidatorProfile.model_validate_json((self.f.root/"hook-staged/baseline-profile.json").read_bytes())
        self.assertIn(str(helper),bound.read_files)
        self.assertIn(str(hook),bound.read_files)
        helper.write_text("value = 2\n")
        self.assertNotEqual(bound.dependency_bindings,_dependency_digest([*bound.read_roots,*bound.read_files]))
        helper.unlink()
        with self.assertRaisesRegex(ValueError,"missing _virtualenv.py"):
            prepare_stages(self.f.root/"plain-prepared",self.f.root/"missing-hook-staged",**self.stage_arguments)


class ClaudeUsageTests(unittest.TestCase):
    def test_pricing_model_does_not_replace_served_model(self):
        result={"type":"result","subtype":"success","is_error":False,
            "modelUsage":{"claude-sonnet-4-6":{"provider":"firstParty","canonicalModel":"pricing-alias"}}}
        self.assertEqual(claude_usage_model(result),"claude-sonnet-4-6")
        self.assertEqual(claude_usage_model({**result,"modelUsage":{"claude-opus-5":{"provider":"firstParty"}}}),"claude-opus-5")
        for groups in ({"sonnet":{"provider":"firstParty"}},
                       {"claude-sonnet-4-6":{"provider":"bedrock"}},
                       {"claude-sonnet-4-6":{"canonicalModel":"claude-sonnet-4-6"}},
                       {"claude-sonnet-4-6":{"provider":"firstParty"},"claude-haiku-4-5":{"provider":"firstParty"}}):
            with self.subTest(groups=groups):
                self.assertIsNone(claude_usage_model({**result,"modelUsage":groups}))


class StageExitTests(unittest.TestCase):
    def test_terminal_negative_statuses_return_nonzero_and_preserve_json(self):
        from crewshal.cli import main
        for status in ("implementation_failed","candidate_check_failed","identity_unavailable","failed","changes_requested"):
            with self.subTest(status=status),patch("crewshal.bugfix_flow.stage_step",return_value={"status":status,"capture":"retained"}):
                output=io.StringIO()
                with contextlib.redirect_stdout(output):
                    code=main(["bugfix-stage","/synthetic-stage","review","--admission-id","explicit"])
                self.assertEqual(code,1)
                self.assertEqual(json.loads(output.getvalue()),{"status":status,"capture":"retained"})

    def test_preparation_boundaries_and_inspection_keep_success_exit(self):
        from crewshal.cli import main
        for status in ("owner_decision_recorded","expected_failure_captured","awaiting_candidate_approval","inspection_only"):
            with self.subTest(status=status),patch("crewshal.bugfix_flow.stage_step",return_value={"status":status}):
                with contextlib.redirect_stdout(io.StringIO()):
                    self.assertEqual(main(["bugfix-stage","/synthetic-stage","inspect"]),0)
