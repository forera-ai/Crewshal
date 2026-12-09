"""Prove passive source preparation through the installed command seam."""

import contextlib
import io
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
import venv

from crewshal.bugfix_baseline import BugfixPolicy, BugfixPreparation
from crewshal.bugfix_command import prepare_bugfix, python_binding
from crewshal.cli import main
from crewshal.contracts import Approval, Attempt, Evidence, Run, Task
from crewshal.durable import CoordinatorStore
from crewshal.model import DecisionBatch, HumanDecision, ProjectModel, digest


class BugfixCommandTests(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name).resolve()
        self.repository = self.root / "repository"
        self.repository.mkdir()
        self.git("init", "-q")
        (self.repository / "README.md").write_text("Fixture instructions must not execute.\n")
        (self.repository / "pyproject.toml").write_text('[project]\nname="bugfix-fixture"\n')
        (self.repository / "bug.py").write_text("value = False\n")
        (self.repository / "excluded.txt").write_bytes(b"excluded tracked bytes\n")
        self.git("add", ".")
        self.git("-c", "user.name=Fixture", "-c", "user.email=fixture@example.invalid", "commit", "-qm", "fixture")
        self.revision = self.git("rev-parse", "HEAD").strip()
        (self.repository / "bug.py").write_bytes(b"preserve dirty source\n")
        (self.repository / "untracked.txt").write_bytes(b"preserve untracked\n")
        self.original = self.inventory()
        self.program = self.root / "check.py"
        self.marker = self.root / "unexpected-execution"
        self.program.write_text(f"from pathlib import Path\nPath({str(self.marker)!r}).touch()\nraise SystemExit(1)\n")

    def git(self, *args):
        return subprocess.run(["git", *args], cwd=self.repository, check=True, capture_output=True,
                              env={**os.environ, "GIT_CONFIG_GLOBAL": "/dev/null", "GIT_CONFIG_NOSYSTEM": "1"}).stdout.decode()

    def inventory(self):
        return {str(p.relative_to(self.repository)): (p.read_bytes(), p.stat().st_mode)
                for p in self.repository.rglob("*") if p.is_file()}

    def prepare(self, name="output", **changes):
        values = dict(
            revision=self.revision, included_paths=["README.md", "pyproject.toml", "bug.py"],
            allowed_path="bug.py", requirement="Fix the concrete captured defect.",
            check_program=self.program, check_sha256=digest(self.program.read_bytes()),
            interpreter=Path(sys.executable), expected_exit_code=1,
            expected_stdout=digest(b"expected failure\n"), expected_stderr=digest(b""),
            dirty_policy="exclude", prepare_only=True,
        )
        return prepare_bugfix(self.repository, self.root / name, **{**values, **changes})

    def test_preparation_preserves_original_and_creates_no_execution_records(self):
        result = self.prepare()
        self.assertEqual(result["status"], "bugfix_prepared")
        self.assertEqual(result["runtime_submissions"], 0)
        self.assertEqual(result["check_submissions"], 0)
        self.assertEqual(result["model_confirmation"], "pending")
        self.assertEqual((self.root / "output/baseline/bug.py").read_bytes(), b"value = False\n")
        self.assertFalse((self.root / "output/baseline/excluded.txt").exists())
        self.assertFalse(self.marker.exists())
        self.assertEqual(self.inventory(), self.original)
        store = CoordinatorStore(self.root / "output/state")
        try:
            self.assertEqual(len(store.records("bugfix_preparation", BugfixPreparation)), 1)
            self.assertIsNone(store.records("bugfix_policy", BugfixPolicy)[0].baseline_profile)
            self.assertEqual(len(store.records("task", Task)), 1)
            for kind, record in (("run", Run), ("attempt", Attempt), ("evidence", Evidence), ("approval", Approval)):
                self.assertEqual(store.records(kind, record), [])
        finally:
            store.close()

    def test_explicit_decisions_are_reused_without_automatic_confirmation(self):
        result = self.prepare("proposal-output")
        proposal = ProjectModel.model_validate_json((self.root / "proposal-output/proposal.json").read_bytes())
        batch = DecisionBatch(schema_version=1, model_digest=result["proposal_digest"], decisions=[
            HumanDecision(fact_id=f.id, action="confirm" if f.value is not None else "reject",
                          reason="Explicit fixture owner decision.") for f in proposal.facts
        ])
        path = self.root / "decisions.json"
        path.write_text(batch.model_dump_json())
        self.assertEqual(self.prepare("confirmed-output", decisions=path)["model_confirmation"], "explicit_decisions_recorded")
        stale = batch.model_copy(update={"model_digest": digest(b"stale")})
        path.write_text(stale.model_dump_json())
        with self.assertRaises(ValueError):
            self.prepare("stale-output", decisions=path)

        model_path = self.root / "confirmed-output" / "project.json"
        self.prepare("repeat-output", reuse_model=model_path)
        repeated = ProjectModel.model_validate_json((self.root / "repeat-output" / "project.json").read_bytes())
        self.assertEqual(repeated.unresolved, ["project:egress"])

        (self.repository / "pyproject.toml").write_text('[project]\nname="changed-fixture"\n')
        self.git("add", "pyproject.toml")
        self.git("-c", "user.name=Fixture", "-c", "user.email=fixture@example.invalid", "commit", "-qm", "change")
        revision = self.git("rev-parse", "HEAD").strip()
        self.prepare("changed-output", revision=revision, reuse_model=model_path)
        changed = ProjectModel.model_validate_json((self.root / "changed-output" / "project.json").read_bytes())
        self.assertIn("pyproject.toml:package", changed.unresolved)

    def test_existing_output_bad_scope_revision_program_and_execution_refuse(self):
        self.prepare()
        with self.assertRaises(ValueError):
            self.prepare()
        cases = [
            {"prepare_only": False}, {"revision": "HEAD"}, {"allowed_path": "excluded.txt"},
            {"included_paths": ["../escape"]}, {"check_sha256": digest(b"wrong")},
            {"expected_exit_code": 0}, {"included_paths": ["missing.py"]},
        ]
        for i, values in enumerate(cases):
            with self.subTest(values=list(values)), self.assertRaises(ValueError):
                self.prepare(f"refusal-{i}", **values)
        self.assertFalse(self.marker.exists())
        self.assertEqual(self.inventory(), self.original)

    def test_cli_exposes_only_passive_preparation(self):
        arguments = ["bugfix", str(self.repository), "--revision", self.revision,
                     "--scope", "bug.py", "--requirement", "Fix the defect.",
                     "--check-program", str(self.program), "--check-sha256", digest(self.program.read_bytes()),
                     "--interpreter", sys.executable, "--expected-exit-code", "1",
                     "--expected-stdout", digest(b"expected failure\n"), "--expected-stderr", digest(b""),
                     "--dirty-policy", "exclude", "--output", str(self.root / "cli-output")]
        for path in ("README.md", "pyproject.toml", "bug.py"):
            arguments += ["--include", path]
        with contextlib.redirect_stderr(io.StringIO()):
            self.assertEqual(main(arguments), 2)
        with contextlib.redirect_stdout(io.StringIO()) as output:
            self.assertEqual(main([*arguments, "--prepare-only"]), 0)
        self.assertEqual(json.loads(output.getvalue())["checks_status"], "not_run")
        self.assertFalse(self.marker.exists())

    def test_intermediate_link_and_framework_body_changes_invalidate_identity(self):
        framework = self.root / "Python.framework/Versions/3.12"
        wrapper = framework / "bin/python3.12"
        wrapper.parent.mkdir(parents=True)
        wrapper.write_bytes(b"synthetic launcher")
        wrapper.chmod(0o700)
        body = framework / "Resources/Python.app/Contents/MacOS/Python"
        body.parent.mkdir(parents=True)
        body.write_bytes(b"synthetic executable body")
        middle = self.root / "python-alias"
        middle.symlink_to(wrapper)
        selected = self.root / "selected-python"
        selected.symlink_to(middle)
        first = python_binding(selected)[2]
        identity = json.loads(first)
        self.assertEqual(identity["framework_body"]["sha256"], digest(body.read_bytes()))
        self.assertIn(str(middle), identity["aliases"])
        body.write_bytes(b"changed executable body")
        self.assertNotEqual(python_binding(selected)[2], first)
        body.write_bytes(b"synthetic executable body")
        second = python_binding(selected)[2]
        middle.unlink()
        middle.symlink_to(wrapper)
        self.assertNotEqual(python_binding(selected)[2], second)

    @unittest.skipUnless(sys.platform == "darwin", "network-denied virtualenv import fixture")
    def test_selected_virtualenv_dependency_survives_isolated_command(self):
        selected = self.root / "selected-venv"
        venv.EnvBuilder(with_pip=False, symlinks=True).create(selected)
        site = selected / "lib" / f"python{sys.version_info.major}.{sys.version_info.minor}" / "site-packages"
        site.mkdir(parents=True, exist_ok=True)
        (site / "crewshal_unique_venv_dependency.py").write_text('value = "venv dependency loaded"\n')
        program = self.root / "venv-check.py"
        program.write_text('import crewshal_unique_venv_dependency as dependency\nprint(dependency.value)\nraise SystemExit(1)\n')
        invocation = selected / "bin/python"
        self.prepare("venv-output", interpreter=invocation, check_program=program,
                     check_sha256=digest(program.read_bytes()), expected_stdout=digest(b"venv dependency loaded\n"))
        task = Task.model_validate_json((self.root / "venv-output/task.json").read_bytes())
        completed = subprocess.run(
            ["/usr/bin/sandbox-exec", "-p", "(version 1)(allow default)(deny network*)", *task.checks[0].argv],
            cwd=self.root / "venv-output/baseline", env={}, capture_output=True, timeout=5,
        )
        self.assertEqual((completed.returncode, completed.stdout, completed.stderr),
                         (1, b"venv dependency loaded\n", b""))
        self.assertEqual(task.checks[0].argv[0], str(invocation))
        refused = subprocess.run(
            ["/usr/bin/sandbox-exec", "-p", "(version 1)(allow default)(deny network*)",
             str(invocation.resolve()), *task.checks[0].argv[1:]],
            cwd=self.root / "venv-output/baseline", env={}, capture_output=True, timeout=5,
        )
        self.assertEqual(refused.returncode, 1)
        self.assertEqual(refused.stdout, b"")
        self.assertIn(b"ModuleNotFoundError", refused.stderr)
