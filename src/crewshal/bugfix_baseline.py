"""Bug-fix preparation and separately authorized trusted baseline capture.

Hermes supplied the partial baseline record and its capture validator.
Codex repaired its formatting and added policy, persistence, and capture checks.
These records do not launch commands or grant execution authority.
"""

import json
from pathlib import Path
from typing import TYPE_CHECKING, Literal

from pydantic import Field, model_validator

from crewshal.candidate import FrozenCandidate, _root, _scan
from crewshal.contracts import (
    Approval, Attempt, Binding, CheckDefinition, Digest, Evidence, Identifier, Record,
    Run, Task, record_digest,
)
from crewshal.model import ProjectModel, digest, model_digest
from crewshal.review_snapshot import _validate_allowed_paths
from crewshal.runtime import ProcessObservation, STREAM_BYTES

if TYPE_CHECKING:
    from crewshal.durable import CoordinatorStore


def check_toolchain(interpreter: str, program: str, identity: str | None = None) -> str:
    values = {"interpreter": interpreter, "program": program}
    if identity is not None:
        values["identity"] = identity
    return digest(json.dumps(values, sort_keys=True).encode())


class BugfixPolicy(Record):
    """Proposed source, check, and expected failure; profile admission is separate."""

    repository: Digest
    revision: str = Field(pattern=r"^[0-9a-f]{40}$")
    included_paths: list[str]
    allowed_paths: list[str]
    initial: Digest
    model: Digest
    task: Digest
    definition: CheckDefinition
    check_program: Digest
    interpreter: Digest
    interpreter_identity: Digest | None = None
    expected_exit_code: int = Field(strict=True, ge=1, le=255)
    expected_stdout: Digest
    expected_stderr: Digest
    deadline_seconds: Literal[5] = 5
    baseline_profile: Digest | None = None
    candidate_profile: Digest | None = None
    native_profiles: dict[Literal["implementation", "review"], Digest] = Field(default_factory=dict)
    execution_allowed: Literal[False] = False

    @model_validator(mode="after")
    def projection(self) -> "BugfixPolicy":
        included = _validate_allowed_paths(self.included_paths)
        allowed = _validate_allowed_paths(self.allowed_paths)
        if included != sorted(included) or allowed != sorted(allowed) or not set(allowed) <= set(included):
            raise ValueError("bug-fix policy requires a sorted projection and an explicit included writable scope")
        if self.definition.toolchain != check_toolchain(self.interpreter, self.check_program, self.interpreter_identity):
            raise ValueError("check toolchain differs from the bound interpreter and program")
        argv = self.definition.argv
        if (self.definition.cwd != "." or len(argv) != 5 or argv[1:3] != ["-I", "-B"]
                or argv[-1] != "." or not Path(argv[0]).is_absolute() or not Path(argv[3]).is_absolute()):
            raise ValueError("bug-fix check requires the explicit isolated Python command shape")
        return self


class BugfixPreparation(Record):
    project_id: Digest
    repository_root: str | None = None
    binding: Binding
    initial: FrozenCandidate
    policy: Digest
    excluded_files: int = Field(ge=0)
    excluded_paths_digest: Digest
    execution_allowed: Literal[False] = False

    @model_validator(mode="after")
    def initial_binding(self) -> "BugfixPreparation":
        if self.binding.candidate != record_digest(self.initial) or self.binding.policy != self.policy:
            raise ValueError("bug-fix preparation binding differs from its source or policy")
        return self


class BugfixBaseline(Record):
    """Separate receipt for an expected failing baseline capture.

    This is not check evidence or execution permission.
    The coordinator policy binds the expected failure signature before capture.
    Matching bytes do not establish that authority.
    """

    run_id: Identifier
    binding: Binding
    initial: Digest
    definition: CheckDefinition
    expected_exit_code: int = Field(strict=True, ge=1, le=255)
    expected_stdout: Digest
    expected_stderr: Digest
    deadline_seconds: Literal[5] = 5
    observation: ProcessObservation
    stdout: Digest
    stderr: Digest
    execution_allowed: Literal[False] = False

    @model_validator(mode="after")
    def consistent_capture(self) -> "BugfixBaseline":
        if self.initial != self.binding.candidate:
            raise ValueError("baseline initial identity differs from binding")
        if self.observation.exit_code != self.expected_exit_code:
            raise ValueError("expected failure exit code mismatch")
        if self.observation.termination is not None:
            raise ValueError("baseline capture must not be terminated")
        if (self.observation.elapsed_seconds > self.deadline_seconds
                or (self.observation.ended - self.observation.started).total_seconds() > self.deadline_seconds):
            raise ValueError("baseline capture exceeded its approved deadline")
        if not (self.observation.stdout_complete and self.observation.stderr_complete
                and self.observation.tree_stopped):
            raise ValueError("baseline capture incomplete or tree not stopped")
        if self.stdout != self.expected_stdout or self.stderr != self.expected_stderr:
            raise ValueError("baseline stream digests differ from expected signature")
        return self


def capture_bugfix_baseline(
    store: "CoordinatorStore", *, run_id: str, project_id: str, current: Binding,
    expected_run_version: int, initial: FrozenCandidate, baseline_root: Path,
    observed: CheckDefinition, observation: ProcessObservation, stdout: bytes,
    stderr: bytes, profile: str, environment: str, toolchain: str,
    credential_free: bool, network_disabled: bool, token: str,
) -> BugfixBaseline:
    """Persist a trusted expected failure without candidate evidence or a launch.

    The supervisor supplies actual check, isolation, and process observations.
    A policy digest or caller-supplied boolean does not establish those facts.
    Filesystem artifacts can remain after a failed transaction; capture never retries.
    """
    from crewshal.durable import Conflict
    from crewshal.integration import CodexCollection, scope_digest

    current = Binding.model_validate_json(current.model_dump_json())
    initial = FrozenCandidate.model_validate_json(initial.model_dump_json())
    observed = CheckDefinition.model_validate_json(observed.model_dump_json())
    observation = ProcessObservation.model_validate_json(observation.model_dump_json())
    if type(stdout) is not bytes or type(stderr) is not bytes:
        raise ValueError("baseline streams must be captured bytes")
    if len(stdout) > STREAM_BYTES or len(stderr) > STREAM_BYTES:
        raise ValueError("baseline capture exceeds its byte limit")
    with store.transaction():
        store._lease(run_id, token)
        run, version = store.get("run", run_id, Run)
        policy, _ = store.get("bugfix_policy", run_id, BugfixPolicy)
        preparation, _ = store.get("bugfix_preparation", run_id, BugfixPreparation)
        model, _ = store.get("project", project_id, ProjectModel)
        if type(expected_run_version) is not int or expected_run_version < 1 or version != expected_run_version:
            raise Conflict("baseline run version changed")
        task, _ = store.get("task", run.task_id if run else "", Task)
        if (run is None or run.state != "ready" or run.binding != current
                or policy is None or record_digest(policy) != current.policy
                or preparation is None or preparation.binding != current
                or preparation.project_id != project_id or preparation.initial != initial
                or model is None or model_digest(model) != current.model or model.unresolved
                or not any(f.kind == "boundary" and f.decision == "confirmed" for f in model.facts)
                or task is None or record_digest(task) != current.task
                or not task.review_required or not task.independent_provider or len(task.checks) != 1
                or policy.model != current.model or policy.task != current.task
                or policy.initial != record_digest(initial) or current.candidate != policy.initial
                or sorted(f.path for f in initial.files if f.kind == "file") != policy.included_paths
                or current.scope != scope_digest(policy.allowed_paths)):
            raise ValueError("current baseline preparation, model, task, policy, or source differs")
        if policy.baseline_profile is None or profile != policy.baseline_profile:
            raise ValueError("baseline requires the exact separately admitted profile")
        if not any(a.run_id == run_id and a.binding == current for a in store.records("approval", Approval)):
            raise ValueError("current owner approval required before baseline capture")
        if (any(a.run_id == run_id for a in store.records("attempt", Attempt))
                or any(c.run_id == run_id for c in store.records("collection", CodexCollection))
                or any(b.run_id == run_id for b in store.records("bugfix_baseline", BugfixBaseline))
                or any(e.run_id == run_id for e in store.records("evidence", Evidence))):
            raise ValueError("baseline cannot follow an attempt, collection, evidence, or prior capture")
        checks = [check for check in task.checks if check.id == observed.id]
        if (len(checks) != 1 or checks[0] != observed or policy.definition != observed
                or environment != observed.environment or toolchain != observed.toolchain):
            raise ValueError("baseline check command, environment, or toolchain differs")
        if credential_free is not True or network_disabled is not True:
            raise ValueError("baseline requires separate credential-free denied-network validation")
        root = _root(baseline_root)
        if root.is_relative_to(store.directory) or store.directory.is_relative_to(root):
            raise ValueError("baseline copy must exclude coordinator state")
        if _scan(root)[0] != initial:
            raise ValueError("baseline copy differs from the initial source")
        receipt = BugfixBaseline(
            id=run_id, run_id=run_id, binding=current, initial=record_digest(initial),
            definition=observed, expected_exit_code=policy.expected_exit_code,
            expected_stdout=policy.expected_stdout, expected_stderr=policy.expected_stderr,
            deadline_seconds=policy.deadline_seconds,
            observation=observation, stdout=digest(stdout), stderr=digest(stderr),
        )
        store._artifact(receipt.stdout, stdout)
        store._artifact(receipt.stderr, stderr)
        store._artifact(record_digest(receipt), receipt.model_dump_json().encode())
        store._put("bugfix_baseline", run_id, receipt, 0)
        if _scan(root)[0] != initial:
            raise ValueError("baseline source changed during capture")
        return receipt
