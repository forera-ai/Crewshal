"""External reviews retain honest provenance in the production coordinator."""

import json
from pathlib import Path
import tempfile
import unittest

from crewshal.contracts import Task, record_digest
from crewshal.discovery import discover
from crewshal.durable import CoordinatorStore
from crewshal.model import HumanDecision, Notice, decide, digest


class ExternalReviewTests(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name).resolve()
        from crewshal.review_external import materialize, register_external_source

        self.candidate = self.root / "candidate"
        files = {"README.md": (b"after\n", "100644"),
                 "pyproject.toml": (b'[project]\nname="fixture"\n', "100644")}
        self.frozen = materialize(files, self.candidate)
        initial = materialize({**files, "README.md": (b"before\n", "100644")}, self.root / "before")
        proposal = discover(self.candidate)
        self.project = decide(proposal, [HumanDecision(
            fact_id=f.id, action="confirm" if f.value is not None else "reject",
            reason="Explicit fixture owner decision.") for f in proposal.facts])
        self.task = Task(id="review-task", requirement="Review the committed README change.",
                         checks=[], independent_provider=False)
        self.store = CoordinatorStore(self.root / "state")
        self.addCleanup(self.store.close)
        self.source = register_external_source(
            self.store, identifier="review-source", project=self.project, task=self.task,
            repository_identity=digest(b"fixture-repository"), base="a" * 40, head="b" * 40,
            allowed_paths=["README.md"], initial=initial, frozen=self.frozen,
            diff="--- a/README.md\n+++ b/README.md\n-before\n+after\n", policy=digest(b"policy"))

    def stream(self, report=None):
        report = report or {"decision": "approve", "findings": []}
        return b"".join(json.dumps(row).encode() + b"\n" for row in [
            {"type": "thread.started", "thread_id": "fixture"}, {"type": "turn.started"},
            {"type": "item.completed", "item": {"id": "m", "type": "agent_message",
                                                  "text": json.dumps(report)}},
            {"type": "turn.completed", "usage": {"input_tokens": 1, "output_tokens": 1}},
        ])

    def collect(self, **overrides):
        from crewshal.review_external import collect_external_review

        values = dict(source_id=self.source.id, configuration=digest(b"policy"),
                      status="completed", stdout=self.stream(), stderr=b"",
                      observation={"exit_code": 0, "stdout_complete": True,
                                   "stderr_complete": True, "elapsed_seconds": 1.0,
                                   "descendant_ownership": "unknown"}, candidate_root=self.candidate)
        values.update(overrides)
        return collect_external_review(self.store, **values)

    def test_external_source_does_not_invent_implementation_or_checks(self):
        self.assertEqual(self.source.origin, "external_change")
        self.assertEqual(self.source.checks_status, "not_run")
        self.assertEqual(self.source.binding.candidate, record_digest(self.frozen))
        self.assertEqual(self.store.connection.execute(
            "SELECT COUNT(*) FROM records WHERE kind IN ('collection','approval','evidence','attempt')").fetchone()[0], 0)
        capture = self.collect()
        self.assertEqual(capture.status, "completed")
        self.assertEqual(capture.report.decision, "approve")
        self.assertFalse(capture.platform_qualified)
        self.assertIsNone(capture.actual_model)
        self.assertEqual(capture.checks_status, "not_run")

    def test_duplicate_collection_cannot_replay(self):
        self.collect()
        with self.assertRaises(ValueError):
            self.collect()

    def test_mutated_candidate_refuses_capture(self):
        (self.candidate / "README.md").write_bytes(b"mutated\n")
        with self.assertRaises(ValueError):
            self.collect()

    def test_missing_output_cannot_complete(self):
        self.assertNotEqual(self.collect(stdout=b"").status, "completed")

    def test_partial_output_cannot_complete(self):
        self.assertNotEqual(self.collect(stdout=self.stream()[:-1]).status, "completed")

    def test_failed_native_event_cannot_complete(self):
        self.assertNotEqual(self.collect(stdout=self.stream().replace(
            b"turn.completed", b"turn.failed")).status, "completed")

    def test_non_event_output_cannot_complete(self):
        self.assertNotEqual(self.collect(stdout=b"{}\n").status, "completed")

    def test_nonzero_exit_cannot_complete(self):
        result = self.collect(observation={"exit_code": 1, "stdout_complete": True,
                                          "stderr_complete": True, "elapsed_seconds": 1.0})
        self.assertNotEqual(result.status, "completed")

    def test_changed_configuration_refuses_capture(self):
        with self.assertRaises(ValueError):
            self.collect(configuration=digest(b"different native profile"))

    def test_changed_stored_task_refuses_capture(self):
        changed = self.task.model_copy(update={"requirement": "A different task."})
        with self.store.transaction():
            self.store._put("task", changed.id, changed, 1)
        with self.assertRaises(ValueError):
            self.collect()

    def test_changed_stored_model_refuses_capture(self):
        changed = self.project.model_copy(deep=True)
        changed.notices.append(Notice(path="README.md", reason="Changed source facts."))
        with self.store.transaction():
            self.store._put("project", changed.project_id, changed, 1)
        with self.assertRaises(ValueError):
            self.collect()

    def test_changed_source_artifact_refuses_capture(self):
        artifact = self.store.directory / "artifacts" / record_digest(self.source)
        artifact.write_bytes(b"forged source artifact\n")
        with self.assertRaises(ValueError):
            self.collect()

    def test_duplicate_judgment_cannot_complete(self):
        rows = self.stream().splitlines(keepends=True)
        duplicate = b"".join(rows[:-1] + [rows[-2], rows[-1]])
        self.assertEqual(self.collect(stdout=duplicate).status, "malformed")

    def test_commentary_before_final_judgment_is_preserved(self):
        rows = self.stream().splitlines(keepends=True)
        commentary = json.dumps({"type": "item.completed", "item": {
            "id": "commentary", "type": "agent_message", "text": "I will inspect the source."}}).encode() + b"\n"
        raw = b"".join(rows[:2] + [commentary] + rows[2:])
        result = self.collect(stdout=raw)
        self.assertEqual(result.status, "completed")
        self.assertEqual(result.stdout, digest(raw))
        self.assertEqual(result.report.decision, "approve")

    def test_non_judgment_final_message_cannot_complete(self):
        rows = self.stream().splitlines(keepends=True)
        commentary = json.dumps({"type": "item.completed", "item": {
            "id": "later", "type": "agent_message", "text": "This is not a final report."}}).encode() + b"\n"
        result = self.collect(stdout=b"".join(rows[:-1] + [commentary, rows[-1]]))
        self.assertEqual(result.status, "malformed")

    def test_forged_test_claim_is_not_a_review_report(self):
        result = self.collect(stdout=self.stream({"decision": "approve", "findings": [],
                                                 "tests_passed": True}))
        self.assertEqual(result.status, "malformed")
        self.assertIsNone(result.report)

    def test_extra_directory_invalidates_candidate(self):
        (self.candidate / "unexpected").mkdir(mode=0o700)
        with self.assertRaises(ValueError):
            self.collect()

    def test_nested_static_files_preserve_safe_modes(self):
        from crewshal.review_external import materialize, verify_manifest

        target = self.root / "nested-candidate"
        manifest = materialize({"a/b/source.py": (b"pass\n", "100644")}, target)
        verify_manifest(target, manifest)
        self.assertEqual((target / "a").stat().st_mode & 0o777, 0o700)
        self.assertEqual((target / "a/b").stat().st_mode & 0o777, 0o700)

    def test_confirmed_model_cannot_bind_different_historical_inputs(self):
        from crewshal.review_external import materialize, register_external_source

        frozen = materialize({"README.md": (b"after\n", "100644"),
                              "pyproject.toml": (b'[project]\nname="other"\n', "100644")},
                             self.root / "different-head")
        with self.assertRaisesRegex(ValueError, "confirmed project inputs"):
            register_external_source(
                self.store, identifier="different-source", project=self.project, task=self.task,
                repository_identity=digest(b"fixture-repository"), base="a" * 40, head="c" * 40,
                allowed_paths=["README.md", "pyproject.toml"], initial=self.source.initial,
                frozen=frozen, diff="complete synthetic comparison\n", policy=digest(b"policy"))


if __name__ == "__main__":
    unittest.main()
