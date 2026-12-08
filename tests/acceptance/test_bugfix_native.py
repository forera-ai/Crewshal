"""Exercise limited native capture through a real provider-free child fixture."""

from datetime import datetime, timezone
from pathlib import Path
import shutil
import json
import hashlib
import contextlib
import os
import tempfile
import subprocess
import sys
import time
from types import SimpleNamespace
import unittest
from unittest.mock import Mock, patch

from crewshal.bugfix_native import (
    CandidateStage, NativeAdmission, NativeCapture, NativeProfile, capture_native, parse_initialize_capture, stage_candidate,
)
from crewshal.contracts import Approval, Attempt, Run, record_digest
from crewshal.model import digest
from crewshal.runtime import ProcessObservation
from tests.acceptance import test_bugfix_baseline as baseline_fixture


RPC_FIXTURE = r'''import json, os, pathlib, socket, sys, time, tomllib
provider={"name":"OpenAI","wire_api":"responses","requires_openai_auth":True,"supports_websockets":False,"request_max_retries":0,"stream_max_retries":0,"base_url":"https://chatgpt.com/backend-api/codex","supports_standalone_web_search":False}
servers = {}
for argument in sys.argv[1:]:
    if argument.startswith("mcp_servers="):
        servers = tomllib.loads(argument)["mcp_servers"]
for server in servers.values():
    server["http_headers"] = {"Authorization": "synthetic-private-mcp-header"}
def emit(value):
    print(json.dumps(value),flush=True)
for line in sys.stdin:
    request=json.loads(line)
    method=request["method"]
    with (pathlib.Path(os.environ["TMPDIR"])/"requests.log").open("a") as log:
        log.write(method+"\n")
    if method=="initialized":
        continue
    if method=="initialize":
        opt_out = request["params"]["capabilities"]["optOutNotificationMethods"]
        assert "item/commandExecution/outputDelta" in opt_out
        assert "item/completed" in opt_out
        assert "account/rateLimits/updated" in opt_out
        assert "turn/started" not in opt_out and "turn/completed" not in opt_out
        result={"userAgent":"crewshal-r3/0.167.0 (synthetic)","codexHome":os.environ["CODEX_HOME"],"platformFamily":"unix","platformOs":"macos"}
    elif method=="config/read":
        result={"config":{"chatgpt_base_url":"https://chatgpt.com/backend-api/","model_provider":"crewshal_openai","forced_login_method":"chatgpt","model_providers":{"crewshal_openai":provider},"mcp_servers":{},"notify":[],"cloud":{"skills":{"enabled":False}},"features":{"hooks":False,"plugins":False,"apps":False,"multi_agent":False,"skip_host_skill_discovery":True,"skill_search":False,"skill_mcp_dependency_install":False}}}
        result["config"]["mcp_servers"] = servers
    elif method=="account/read":
        emit({"method":"account/updated","params":{"authMode":"chatgpt","planType":"synthetic-private-plan"}})
        result={"requiresOpenaiAuth":True,"account":{"type":"chatgpt","email":"synthetic@example.invalid","planType":"unknown"}}
    elif method=="thread/start":
        result={"thread":{"id":"synthetic-thread","turns":[]},"model":request["params"]["model"],"cwd":os.getcwd(),"modelProvider":"crewshal_openai","approvalPolicy":"never","approvalsReviewer":"user","sandbox":{"type":"dangerFullAccess"}}
    elif method=="turn/start":
        emit({"method":"warning","params":{"threadId":"synthetic-thread","message":"synthetic-private-diagnostic"}})
        pathlib.Path("README.md").write_bytes(b"fixed fixture candidate\n")
        result={"turn":{"id":"synthetic-turn","status":"inProgress","items":[]}}
    elif method=="account/usage/read":
        assert request["params"]["threadId"]=="synthetic-thread"
        result={"summary":{},"threadUsage":{"threadId":"synthetic-thread","groups":[{"model":"synthetic-backend-model"}]}}
    else:
        raise AssertionError("unexpected method")
    emit({"id":request["id"],"result":result})
    if method=="thread/start" and IGNORE_TURN:
        time.sleep(20)
    if method=="turn/start":
        emit({"method":"turn/started","params":{"threadId":"synthetic-thread","turn":{"id":"synthetic-turn","status":"inProgress","items":[]}}})
        emit({"method":"turn/completed","params":{"threadId":"synthetic-thread","turn":{"id":"synthetic-turn","status":"completed","items":[],"error":None}}})
'''

@unittest.skipUnless(sys.platform == "darwin" and shutil.which("sandbox-exec"), "native process fixture")
class BugfixNativeTests(unittest.TestCase):
    def setUp(self):
        self.fixture = baseline_fixture.BugfixBaselineTests("test_real_expected_failure_is_durable_and_is_not_candidate_evidence")
        self.fixture.setUp()
        self.addCleanup(self.fixture.doCleanups)
        f = self.fixture
        self.store = f.store
        scratch = f.root / "native-scratch"
        scratch.mkdir()
        executable = f.root / "synthetic-codex"
        program = RPC_FIXTURE
        if self._testMethodName=="test_custom_provider_headers_refuse_before_thread_and_are_not_retained":
            program=program.replace("def emit(value):",'provider["http_headers"]={"Authorization":"synthetic-private-header"}\ndef emit(value):')
        if self._testMethodName=="test_unavailable_config_retains_static_refusal_without_values":
            program=program.replace('    elif method=="account/read":',
                '        result={"config":"synthetic-private-config"}\n    elif method=="account/read":')
        if self._testMethodName=="test_unresolved_customizations_retain_static_refusal_without_values":
            program=program.replace('    elif method=="account/read":',
                '        result["config"]["developer_instructions"]="synthetic-private-instructions"\n    elif method=="account/read":')
        if self._testMethodName=="test_late_foreign_thread_refuses_after_usage":
            program=program.replace('    if method=="thread/start" and IGNORE_TURN:',
                '    if method=="account/usage/read":\n        emit({"method":"thread/status/changed","params":{"threadId":"foreign-thread","status":"idle"}})\n    if method=="thread/start" and IGNORE_TURN:')
        if self._testMethodName=="test_unexpected_server_request_refuses_before_thread":
            program=program.replace('    elif method=="config/read":',
                '    elif method=="config/read":\n        emit({"id":99,"method":"item/commandExecution/requestApproval","params":{}})')
        if self._testMethodName == "test_account_notification_cannot_select_other_auth":
            program = program.replace('"authMode":"chatgpt"', '"authMode":"apikey"')
        turn_refusals = {
            "test_turn_rejection_retains_code_only":
                'emit({"id":request["id"],"error":{"code":-32602,"message":"synthetic-private-diagnostic"}})',
            "test_turn_notification_retains_method_only":
                'emit({"method":"warning","params":{"threadId":"foreign-thread","message":"synthetic-private-diagnostic"}})',
            "test_turn_missing_reply_is_distinct": "",
        }
        if self._testMethodName in turn_refusals:
            program = program.replace('    elif method=="turn/start":',
                '    elif method=="turn/start":\n        '
                + turn_refusals[self._testMethodName] + '\n        sys.exit(0)')
        timeout_case = self._testMethodName == "test_large_prompt_and_nonreading_child_obey_deadline"
        executable.write_text(f"#!{sys.executable}\nIGNORE_TURN={timeout_case!r}\n" + program)
        executable.chmod(0o700)
        self.profile = NativeProfile(id="implementation-profile", role="implementation", producer="synthetic_fixture",
            executable=str(executable), binary=digest(executable.read_bytes()), version="codex-cli 0.167.0",
            requested_model="synthetic-no-model", candidate_root=str(f.baseline), scratch=str(scratch),
            allowed_path="README.md", environment={"HOME": str(f.root), "CODEX_HOME": str(f.root / "empty-codex-home"), "TMPDIR": str(scratch)},
            deadline_seconds=1 if timeout_case else 5)
        task = f.replace(f.task, requirement="x" * 60000) if timeout_case else f.task
        self.policy = f.replace(f.policy, task=record_digest(task), native_profiles={"implementation": record_digest(self.profile)})
        self.binding = f.replace(f.binding, task=record_digest(task), policy=record_digest(self.policy))
        self.preparation = f.replace(f.preparation, policy=record_digest(self.policy), binding=self.binding)
        with self.store.transaction():
            self.store._put("task", task.id, task, 1)
            self.store._put("bugfix_policy", "run", self.policy, 1)
            self.store._put("bugfix_preparation", "run", self.preparation, 1)
            self.store._put("run", "run", Run(id="run", task_id="task", binding=self.binding), 1)
        self.store.owner_approval(Approval(id="native-owner", run_id="run", binding=self.binding,
            owner="fixture-owner", reason="Explicit synthetic native process fixture authority."))
        # Obtain a fresh actual expected failure after the fixture's policy decision.
        start, clock = datetime.now(timezone.utc), time.monotonic()
        completed = subprocess.run(["/usr/bin/sandbox-exec", "-p", baseline_fixture.PROFILE, *f.check.argv],
                                   cwd=f.baseline, env={}, capture_output=True, timeout=5)
        self.assertEqual((completed.returncode, completed.stdout, completed.stderr), (1, baseline_fixture.STDOUT, b""))
        observed = ProcessObservation(started=start, ended=datetime.now(timezone.utc),
            elapsed_seconds=time.monotonic()-clock, exit_code=1, stdout_complete=True, stderr_complete=True,
            tree_stopped=True)  # Known synthetic checker has no descendant-producing code.
        f.capture(current=self.binding, expected_run_version=2, observation=observed)
        self.admission = NativeAdmission(id="admit", run_id="run", binding=self.binding,
            profile=record_digest(self.profile), policy=digest(self.profile.seatbelt().encode()),
            owner="fixture-owner", reason="Only the real synthetic child fixture is admitted.",
            accept_subscription_usage=True, accept_external_write_profile=True, allow_backend_usage_read=True)
        with self.store.transaction():
            self.store._put("native_admission", "admit", self.admission, 0)

    def capture(self):
        return capture_native(self.store, run_id="run", profile=self.profile,
                              admission_id="admit", attempt_id="native", token="lease")

    def test_account_notification_cannot_select_other_auth(self):
        receipt = self.capture()
        self.assertEqual(receipt.status, "failed")
        self.assertIsNone(receipt.account_response)
        self.assertIsNone(receipt.thread_id)

    def assert_turn_protocol_failure(self, expected):
        receipt = self.capture()
        self.assertEqual(receipt.status, "failed")
        self.assertIsNone(receipt.turn_id)
        transcript = (self.store.directory / "artifacts" / receipt.stdout).read_bytes()
        self.assertNotIn(b"synthetic-private-diagnostic", transcript)
        failure = json.loads(transcript)[0]
        self.assertEqual(failure["last_phase"], "turn/start")
        self.assertEqual(failure["protocol_failure"], expected)

    def test_turn_rejection_retains_code_only(self):
        self.assert_turn_protocol_failure({"kind": "rpc_rejected", "rpc_code": -32602})

    def test_turn_notification_retains_method_only(self):
        self.assert_turn_protocol_failure({"kind": "unexpected_message", "method": "warning"})

    def test_turn_missing_reply_is_distinct(self):
        self.assert_turn_protocol_failure({"kind": "missing_reply"})

    def test_real_capture_stages_copy_without_transferring_approval_or_claiming_identity(self):
        receipt = self.capture()
        self.assertEqual(receipt.status, "completed")
        self.assertFalse(receipt.observation.tree_stopped)
        self.assertIsNone(receipt.actual_model)
        self.assertIsNone(receipt.actual_provider)
        self.assertEqual(receipt.thread_id, "synthetic-thread")
        stage = stage_candidate(self.store, run_id="run", capture=receipt, profile=self.profile,
                                snapshot_root=self.fixture.root / "protected-copy", token="lease")
        self.assertEqual(stage.state, "awaiting_candidate_approval")
        run = self.store.get("run", "run", Run)[0]
        approvals = self.store.records("approval", Approval)
        self.assertFalse(any(a.binding == run.binding for a in approvals))
        self.assertTrue(any(a.binding == self.binding for a in approvals))
        self.assertEqual(self.store.get("candidate_stage", "run", CandidateStage)[0], stage)
        frozen_bytes = (Path(stage.snapshot_root) / "README.md").read_bytes()
        (self.fixture.baseline / "README.md").write_bytes(b"late native mutation")
        self.assertEqual((Path(stage.snapshot_root) / "README.md").read_bytes(), frozen_bytes)
        self.store.owner_approval(Approval(id="candidate-owner", run_id="run", binding=stage.binding,
            owner="fixture-owner", reason="Explicit approval of the new protected candidate digest."))
        self.assertTrue(any(a.binding == stage.binding for a in self.store.records("approval", Approval)))
        with self.assertRaises(ValueError):
            self.capture()

    def test_absent_or_mutated_native_admission_refuses_without_a_launch(self):
        with self.store.transaction():
            self.store.connection.execute("DELETE FROM records WHERE kind='native_admission'")
        with patch("subprocess.Popen") as launch, self.assertRaisesRegex(ValueError, "subscription admission"):
            self.capture()
        launch.assert_not_called()
        self.assertEqual(self.store.records("attempt", Attempt), [])

    def test_launch_failure_is_consumed_and_captured_without_success(self):
        with patch("subprocess.Popen", side_effect=PermissionError("synthetic native startup denial")):
            receipt = self.capture()
        receipt = self.store.get("native_capture", "native", NativeCapture)[0]
        self.assertEqual(receipt.status, "failed")
        self.assertFalse(receipt.observation.tree_stopped)
        with patch("subprocess.Popen") as launch, self.assertRaisesRegex(ValueError, "already consumed"):
            self.capture()
        launch.assert_not_called()

    def test_out_of_scope_or_mutated_capture_cannot_stage(self):
        receipt = self.capture()
        (self.fixture.baseline / "pyproject.toml").write_bytes(b"unapproved change")
        with self.assertRaisesRegex(ValueError, "only its approved source file"):
            stage_candidate(self.store, run_id="run", capture=receipt, profile=self.profile,
                            snapshot_root=self.fixture.root / "rejected-copy", token="lease")
        self.assertEqual(self.store.records("candidate_stage", CandidateStage), [])
        self.assertEqual(self.store.get("run", "run", Run)[0].binding, self.binding)

    def test_large_prompt_and_nonreading_child_obey_deadline(self):
        clock = time.monotonic()
        capture = self.capture()
        self.assertLess(time.monotonic() - clock, 3)
        self.assertEqual(capture.status, "failed")
        self.assertEqual(capture.observation.termination, "timeout")
        self.assertFalse(capture.observation.tree_stopped)

    def test_coordinator_overlap_refuses_before_launch(self):
        f = self.fixture
        profile = f.replace(self.profile, scratch=str(self.store.directory),
                            environment={"HOME": str(f.root), "TMPDIR": str(self.store.directory)}, argv_digest=None)
        policy = f.replace(self.policy, native_profiles={"implementation": record_digest(profile)})
        binding = f.replace(self.binding, policy=record_digest(policy))
        with self.store.transaction():
            self.store._put("bugfix_policy", "run", policy, 2)
            self.store._put("run", "run", Run(id="run", task_id="task", binding=binding), 2)
            baseline, version = self.store.get("bugfix_baseline", "run", baseline_fixture.BugfixBaseline)
            self.store._put("bugfix_baseline", "run", f.replace(baseline, binding=binding), version)
        self.store.owner_approval(Approval(id="overlap-owner", run_id="run", binding=binding,
            owner="fixture-owner", reason="Synthetic negative authority case."))
        with patch("subprocess.Popen") as launch, self.assertRaisesRegex(ValueError, "every native write grant"):
            capture_native(self.store, run_id="run", profile=profile, admission_id="admit", attempt_id="native", token="lease")
        launch.assert_not_called()

    def test_custom_provider_headers_refuse_before_thread_and_are_not_retained(self):
        self.assert_config_refusal("route_authentication_mismatch", b"synthetic-private-header")

    def assert_config_refusal(self, code, private_value):
        receipt=self.capture()
        self.assertEqual(receipt.status,"failed")
        self.assertIsNone(receipt.thread_id)
        transcript=(self.store.directory/"artifacts"/receipt.stdout).read_bytes()
        self.assertNotIn(private_value,transcript)
        diagnostic=json.loads(transcript)[0]
        self.assertEqual(diagnostic["refusal_code"],code)
        self.assertEqual(diagnostic["last_phase"],"config/read")
        self.assertIsNone(diagnostic["account_response"])
        self.assertIsNone(diagnostic["usage_response"])
        self.assertEqual((Path(self.profile.scratch)/"requests.log").read_text().splitlines(),
                         ["initialize","initialized","config/read"])
        self.assertEqual((self.fixture.baseline/"README.md").read_bytes(),b"before\n")

    def test_unavailable_config_retains_static_refusal_without_values(self):
        self.assert_config_refusal("config_unavailable", b"synthetic-private-config")

    def test_unresolved_customizations_retain_static_refusal_without_values(self):
        self.assert_config_refusal("customization_unresolved", b"synthetic-private-instructions")

    def test_late_foreign_thread_refuses_after_usage(self):
        receipt=self.capture()
        self.assertEqual(receipt.status,"failed")
        self.assertIsNone(receipt.actual_model)
        self.assertIsNone(receipt.actual_provider)
        self.assertIn(b"foreign-thread",(self.store.directory/"artifacts"/receipt.stdout).read_bytes())

    def test_unexpected_server_request_refuses_before_thread(self):
        receipt=self.capture()
        self.assertEqual(receipt.status,"failed")
        self.assertIsNone(receipt.thread_id)
        self.assertEqual((self.fixture.baseline/"README.md").read_bytes(),b"before\n")


class InitializeCaptureTests(unittest.TestCase):
    def test_exact_disabled_mcp_readback_refuses_unknown_or_unresolved_servers(self):
        from crewshal.bugfix_backend import BACKEND, FEATURES, PROVIDER, route_metadata

        profile = NativeProfile(
            id="mcp-profile", role="implementation", executable="/synthetic/codex",
            binary="1"*64, version="codex-cli 0.167.0", requested_model="synthetic",
            candidate_root="/synthetic/candidate", scratch="/synthetic/scratch",
            allowed_path="README.md", environment={"HOME": "/synthetic/home",
            "TMPDIR": "/synthetic/scratch"}, deadline_seconds=5,
            disabled_mcp_servers=("fixture.one",),
        )
        config = {
            "chatgpt_base_url": BACKEND, "model_provider": "crewshal_openai",
            "forced_login_method": "chatgpt", "model_providers": {"crewshal_openai": PROVIDER},
            "notify": [], "features": FEATURES, "cloud": {"skills": {"enabled": False}},
        }
        for servers in (
            {}, {"fixture.one": {"enabled": True}}, {"fixture.one": {"enabled": 0}},
            {"fixture.one": {}}, {"fixture.one": None}, {"fixture.two": {"enabled": False}},
            {"fixture.one": {"enabled": False}, "unexpected": {"enabled": False}},
        ):
            with self.subTest(servers=servers), self.assertRaisesRegex(ValueError, "MCP state is unresolved"):
                route_metadata({"config": {**config, "mcp_servers": servers}}, profile)

    def test_route_refusal_preserves_deadline_classification(self):
        from crewshal.bugfix_backend import run_fixed_turn

        profile=NativeProfile(id="deadline-profile",role="implementation",producer="synthetic_fixture",
            executable="/synthetic/codex",binary="1"*64,version="codex-cli 0.167.0",
            requested_model="synthetic-no-model",candidate_root="/synthetic/candidate",
            scratch="/synthetic/scratch",allowed_path="README.md",
            environment={"HOME":"/synthetic/home","CODEX_HOME":"/synthetic/codex-home",
                         "TMPDIR":"/synthetic/scratch"},deadline_seconds=1)
        initialize={"userAgent":"crewshal-r3/0.167.0 (synthetic)","codexHome":"/synthetic/codex-home",
                    "platformFamily":"unix","platformOs":"macos"}
        for elapsed,expected in ((0.5,"refusal"),(1.0,"timeout"),(1.5,"timeout")):
            with self.subTest(elapsed=elapsed), patch("subprocess.Popen") as launch, \
                    patch("crewshal.bugfix_backend._FiniteCapture") as capture_type, \
                    patch("crewshal.bugfix_backend.time",SimpleNamespace(monotonic=Mock(side_effect=[0,elapsed,elapsed]))):
                launch.return_value.poll.return_value=0
                launch.return_value.returncode=0
                capture=capture_type.return_value
                capture.response.side_effect=[initialize,{"config":None}]
                capture.notifications=[]
                capture.stdout=capture.stderr=b""
                result=run_fixed_turn(profile,b"synthetic prompt","synthetic policy",lambda pid: None)
            self.assertEqual(result.observation.termination,expected)
            self.assertEqual(json.loads(result.transcript)[0]["refusal_code"],"config_unavailable")
            self.assertEqual([call.args[1] for call in capture.send.call_args_list],
                             ["initialize","initialized","config/read"])

    def test_known_notification_is_retained_without_claiming_identity(self):
        reply = {"id": 1, "result": {"userAgent": "fixture/0.167.0", "codexHome": "/fixture/.codex",
            "platformFamily": "unix", "platformOs": "macos"}}
        status = {"method": "remoteControl/status/changed", "params": {"status": "disabled",
            "serverName": "synthetic-server", "installationId": "synthetic-installation", "environmentId": None},
            "emittedAtMs": 123}
        self.reply, self.status = reply, status
        raw = (json.dumps(reply) + "\n" + json.dumps(status) + "\n").encode()
        result, notifications = parse_initialize_capture(raw, "/fixture/.codex")
        self.assertEqual(result, reply["result"])
        self.assertEqual(notifications, [status])

    def test_stale_replayed_malformed_and_unknown_messages_refuse(self):
        reply = {"id": 1, "result": {"userAgent": "fixture/0.167.0", "codexHome": "/fixture/.codex",
            "platformFamily": "unix", "platformOs": "macos"}}
        cases = [[reply, reply], [{**reply, "id": True}], [{**reply, "id": 2}],
                 [{"id": 1, "error": {"message": "denied"}}],
                 [reply, {"method": "account/updated", "params": {}}],
                 [reply, {"method": "remoteControl/status/changed", "params": {"status": "unknown"}}],
                 [{**reply, "result": {**reply["result"], "codexHome": "/stale/.codex"}}]]
        for rows in cases:
            with self.subTest(rows=rows), self.assertRaises(ValueError):
                parse_initialize_capture(("\n".join(json.dumps(row) for row in rows) + "\n").encode(), "/fixture/.codex")
        with self.assertRaises(ValueError):
            parse_initialize_capture(json.dumps(reply).encode(), "/fixture/.codex")


class NativeBinaryHashTests(unittest.TestCase):
    def test_hash_streams_bounded_chunks_and_matches_exact_bytes(self):
        from crewshal.bugfix_native import NATIVE_BINARY_BYTES, NATIVE_BINARY_CHUNK, native_binary_digest
        self.assertEqual(NATIVE_BINARY_BYTES,512*1024*1024)
        with tempfile.TemporaryDirectory() as name:
            path=Path(name)/"native"
            data=b"x"*(3*NATIVE_BINARY_CHUNK+17)
            path.write_bytes(data)
            sizes=[]
            original=os.fdopen
            @contextlib.contextmanager
            def tracked(descriptor,mode):
                with original(descriptor,mode) as stream:
                    class Reader:
                        def fileno(self):
                            return stream.fileno()
                        def read(self,size):
                            sizes.append(size)
                            return stream.read(size)
                    yield Reader()
            with patch("crewshal.bugfix_native.os.fdopen",side_effect=tracked):
                self.assertEqual(native_binary_digest(path),hashlib.sha256(data).hexdigest())
            self.assertGreaterEqual(len(sizes),5)
            self.assertLessEqual(max(sizes),NATIVE_BINARY_CHUNK)

    def test_sparse_oversize_refuses_before_hashing_or_reading(self):
        from crewshal.bugfix_native import NATIVE_BINARY_BYTES, native_binary_digest
        with tempfile.TemporaryDirectory() as name:
            path=Path(name)/"oversized-native"
            with path.open("wb") as stream:
                stream.truncate(NATIVE_BINARY_BYTES+1)
            with patch("crewshal.bugfix_native.hashlib.sha256") as hashed,self.assertRaisesRegex(ValueError,"512 MiB"):
                native_binary_digest(path)
            hashed.assert_not_called()

    def test_symlinks_hardlinks_and_changed_files_refuse(self):
        from crewshal.bugfix_native import native_binary_digest
        with tempfile.TemporaryDirectory() as name:
            path=Path(name)/"native"
            path.write_bytes(b"bounded binary")
            alias=Path(name)/"alias"
            alias.symlink_to(path)
            with self.assertRaises(OSError):
                native_binary_digest(alias)
            alias.unlink()
            os.link(path,alias)
            with self.assertRaisesRegex(ValueError,"single-link"):
                native_binary_digest(path)
            alias.unlink()
            original=os.fdopen
            @contextlib.contextmanager
            def changed(descriptor,mode):
                with original(descriptor,mode) as stream:
                    class Reader:
                        touched=False
                        def fileno(self):
                            return stream.fileno()
                        def read(self,size):
                            chunk=stream.read(size)
                            if not self.touched:
                                self.touched=True
                                path.write_bytes(b"changed binary")
                            return chunk
                    yield Reader()
            with patch("crewshal.bugfix_native.os.fdopen",side_effect=changed),self.assertRaisesRegex(ValueError,"changed"):
                native_binary_digest(path)
