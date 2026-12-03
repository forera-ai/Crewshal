"""External-change provenance and judgment capture in the existing coordinator.

Static Git materialization makes no implementation or process-closure claim.
The external manifest has its own bounds. Legacy candidate limits stay intact.
"""

from __future__ import annotations

import json
import os
from pathlib import Path
import stat
from typing import Any, Literal, TYPE_CHECKING

from pydantic import Field, field_validator, model_validator

from crewshal.candidate import CandidateFile, _entry_fd, _paths, _retain_root, _verify_root
from crewshal.contracts import Binding, Digest, Record, Task, record_digest
from crewshal.model import Contract, ProjectModel, digest, model_digest
from crewshal.qualification_bundle import _json
from crewshal.review import ReviewReport
from crewshal.review_snapshot import _validate_allowed_paths, _validate_full_commit

if TYPE_CHECKING:
    from crewshal.durable import CoordinatorStore

MAX_MANIFEST_BYTES = 64 * 1024 * 1024
MAX_MANIFEST_FILES = 2000
MAX_DIFF_BYTES = 262144
MAX_CAPTURE_BYTES = 65536
Status = Literal["completed", "failed", "malformed", "timeout", "cancelled",
                 "capture_limit", "interrupted", "refused"]


class ExternalManifest(Contract):
    files: list[CandidateFile] = Field(max_length=MAX_MANIFEST_FILES)
    execution_allowed: Literal[False] = False

    @model_validator(mode="after")
    def bounded(self) -> ExternalManifest:
        names = [entry.path for entry in self.files]
        _paths(names)
        if names != sorted(names):
            raise ValueError("external manifest must be sorted")
        if any(entry.kind != "file" or entry.mode not in {0o644, 0o755} for entry in self.files):
            raise ValueError("external manifest requires ordinary file records")
        if sum(entry.size for entry in self.files) > MAX_MANIFEST_BYTES:
            raise ValueError("external manifest exceeds its 64 MiB bound")
        return self


class ExternalReviewSource(Record):
    project: ProjectModel
    binding: Binding
    task: Task
    repository_identity: Digest
    base: str
    head: str
    dirty_policy: Literal["exclude"] = "exclude"
    allowed_paths: list[str]
    changed_paths: list[str]
    initial: ExternalManifest
    frozen: ExternalManifest
    diff: str
    origin: Literal["external_change"] = "external_change"
    checks_status: Literal["not_run"] = "not_run"
    execution_allowed: Literal[False] = False

    @field_validator("base", "head")
    @classmethod
    def commit_id(cls, value: str) -> str:
        return _validate_full_commit(value, "external revision")

    @model_validator(mode="after")
    def consistent(self) -> ExternalReviewSource:
        _validate_allowed_paths(self.allowed_paths)
        if self.project.unresolved or len(self.diff.encode()) > MAX_DIFF_BYTES:
            raise ValueError("external source requires a confirmed model and bounded complete diff")
        before = {entry.path: entry for entry in self.initial.files}
        after = {entry.path: entry for entry in self.frozen.files}
        if any(source.path not in after or after[source.path].sha256 != source.digest
               for source in self.project.inputs):
            raise ValueError("confirmed project inputs differ from the frozen historical source")
        changed = sorted(name for name in before.keys() | after.keys() if before.get(name) != after.get(name))
        if not changed or self.changed_paths != changed or not set(changed) <= set(self.allowed_paths):
            raise ValueError("external source changes differ from explicit scope")
        if (self.binding.model != model_digest(self.project)
                or self.binding.task != record_digest(self.task)
                or self.binding.scope != digest(json.dumps(sorted(self.allowed_paths)).encode())
                or self.binding.candidate != record_digest(self.frozen)):
            raise ValueError("external source binding differs from its records")
        return self


class ExternalReviewCapture(Record):
    source: Digest
    binding: Binding
    configuration: Digest
    status: Status
    report: ReviewReport | None
    stdout: Digest
    stderr: Digest
    observation: dict[str, Any]
    actual_provider: None = None
    actual_model: None = None
    platform_qualified: Literal[False] = False
    checks_status: Literal["not_run"] = "not_run"
    execution_allowed: Literal[False] = False

    @model_validator(mode="after")
    def consistent(self) -> ExternalReviewCapture:
        if (self.status == "completed") != (self.report is not None):
            raise ValueError("external capture status and judgment disagree")
        return self


def materialize(files: dict[str, tuple[bytes, str]], target: Path) -> ExternalManifest:
    """Exclusively copy static object bytes; retain failed copies for inspection."""
    from crewshal.supervised import _write_private

    _paths(list(files))
    _validate_allowed_paths(list(files))
    records = []
    for path in sorted(files):
        data, mode = files[path]
        if mode not in {"100644", "100755"}:
            raise ValueError("external source file mode refused")
        records.append(CandidateFile(path=path, kind="file", mode=0o755 if mode == "100755" else 0o644,
                                     size=len(data), sha256=digest(data)))
    manifest = ExternalManifest(files=records)
    if target.exists() or target.is_symlink():
        raise ValueError("external candidate target must not exist")
    target = target.parent.resolve(strict=True) / target.name
    target.mkdir(mode=0o700)
    for entry in records:
        destination = target / entry.path
        parent = target
        for component in Path(entry.path).parts[:-1]:
            parent = parent / component
            parent.mkdir(mode=0o700, exist_ok=True)
            if parent.is_symlink() or stat.S_IMODE(parent.stat().st_mode) != 0o700:
                raise ValueError("unsafe external candidate parent")
        _write_private(destination, files[entry.path][0], entry.mode)
    verify_manifest(target, manifest)
    return manifest


def verify_manifest(root: Path, expected: ExternalManifest) -> None:
    """Refuse extra paths and unsafe files through retained directory descriptors."""
    root, descriptor = _retain_root(root)
    expected_directories = {str(parent) for entry in expected.files
                            for parent in Path(entry.path).parents if str(parent) != "."}
    names: set[str] = set()
    directories: set[str] = set()
    pending = [("", os.dup(descriptor))]
    try:
        if stat.S_IMODE(os.fstat(descriptor).st_mode) != 0o700:
            raise ValueError("external candidate root mode changed")
        while pending:
            prefix, current = pending.pop()
            try:
                with os.scandir(current) as entries:
                    for entry in entries:
                        name = prefix + entry.name
                        info = os.stat(entry.name, dir_fd=current, follow_symlinks=False)
                        if stat.S_ISDIR(info.st_mode):
                            if name not in expected_directories or stat.S_IMODE(info.st_mode) != 0o700:
                                raise ValueError("unexpected or unsafe candidate directory")
                            child = os.open(entry.name, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW, dir_fd=current)
                            actual = os.fstat(child)
                            if (actual.st_dev, actual.st_ino) != (info.st_dev, info.st_ino):
                                os.close(child)
                                raise ValueError("candidate directory changed during scan")
                            directories.add(name)
                            pending.append((name + "/", child))
                        elif stat.S_ISREG(info.st_mode):
                            names.add(name)
                            if len(names) > MAX_MANIFEST_FILES:
                                raise ValueError("external candidate file count exceeded")
                        else:
                            raise ValueError("candidate symlink or special file refused")
            finally:
                os.close(current)
        if names != {entry.path for entry in expected.files} or directories != expected_directories:
            raise ValueError("external candidate inventory changed")
        for expected_entry in expected.files:
            observed, _ = _entry_fd(descriptor, expected_entry.path)
            if observed != expected_entry:
                raise ValueError("external candidate bytes or modes changed")
        _verify_root(root, descriptor)
    finally:
        os.close(descriptor)
        for _, current in pending:
            os.close(current)


def register_external_source(
    store: CoordinatorStore, *, identifier: str, project: ProjectModel, task: Task,
    repository_identity: str, base: str, head: str, allowed_paths: list[str],
    initial: ExternalManifest, frozen: ExternalManifest, diff: str, policy: str,
) -> ExternalReviewSource:
    before = {entry.path: entry for entry in initial.files}
    after = {entry.path: entry for entry in frozen.files}
    changed = sorted(name for name in before.keys() | after.keys() if before.get(name) != after.get(name))
    source = ExternalReviewSource(
        id=identifier, project=project, task=task, repository_identity=repository_identity,
        base=base, head=head, allowed_paths=allowed_paths, changed_paths=changed,
        initial=initial, frozen=frozen, diff=diff,
        binding=Binding(model=model_digest(project), task=record_digest(task), policy=policy,
                        scope=digest(json.dumps(sorted(allowed_paths)).encode()), candidate=record_digest(frozen)))
    with store.transaction():
        previous, _ = store.get("project", project.project_id, ProjectModel)
        if previous is not None and previous != project:
            raise ValueError("external review project model conflicts with stored state")
        if previous is None:
            store._put("project", project.project_id, project, 0)
        prior_task, _ = store.get("task", task.id, Task)
        if prior_task is not None and prior_task != task:
            raise ValueError("external review task conflicts with stored state")
        if prior_task is None:
            store._put("task", task.id, task, 0)
        store._artifact(record_digest(source), source.model_dump_json().encode())
        store._put("external_review_source", identifier, source, 0)
    return source


def collect_external_review(
    store: CoordinatorStore, *, source_id: str, configuration: str, status: str,
    stdout: bytes, stderr: bytes, observation: dict[str, Any], candidate_root: Path,
) -> ExternalReviewCapture:
    from crewshal.supervised import _parse_jsonl

    with store.transaction():
        source, _ = store.get("external_review_source", source_id, ExternalReviewSource)
        if source is None or source.binding.policy != configuration:
            raise ValueError("external review source or native configuration differs")
        store._verify_artifact(record_digest(source))
        project, _ = store.get("project", source.project.project_id, ProjectModel)
        task, _ = store.get("task", source.task.id, Task)
        if project != source.project or task != source.task:
            raise ValueError("external review model or task became stale")
        verify_manifest(candidate_root, source.frozen)
        if len(stdout) > MAX_CAPTURE_BYTES or len(stderr) > MAX_CAPTURE_BYTES:
            raise ValueError("external capture exceeds its byte limit")
        report = None
        if status == "completed":
            if (observation.get("exit_code") != 0 or observation.get("stdout_complete") is not True
                    or observation.get("stderr_complete") is not True):
                status = "failed"
            else:
                try:
                    terminal, errors = _parse_jsonl(stdout)
                    if errors or terminal is None:
                        raise ValueError("native terminal stream is malformed")
                    events = [_json(line) for line in stdout.splitlines() if line.strip()]
                    messages = [event["item"]["text"] for event in events
                                if isinstance(event, dict) and event.get("type") == "item.completed"
                                and isinstance(event.get("item"), dict)
                                and event["item"].get("type") == "agent_message"]
                    if not messages or any(not isinstance(message, str) for message in messages):
                        raise ValueError("native reviewer messages are missing or malformed")
                    judgments: list[tuple[int, ReviewReport]] = []
                    for index, message in enumerate(messages):
                        try:
                            judgment = ReviewReport.model_validate(_json(message.encode()))
                        except (ValueError, TypeError, RecursionError):
                            continue
                        judgments.append((index, judgment))
                    if len(judgments) != 1 or judgments[0][0] != len(messages) - 1:
                        raise ValueError("exactly one final native reviewer judgment is required")
                    report = judgments[0][1]
                    native_usage = terminal.get("usage")
                    if isinstance(native_usage, dict) and all(
                        isinstance(key, str) and type(value) is int and value >= 0
                        for key, value in native_usage.items()
                    ):
                        observation = {**observation, "native_reported_usage": native_usage}
                except (ValueError, KeyError, TypeError, RecursionError):
                    status = "malformed"
        capture = ExternalReviewCapture.model_validate({
            "id": source_id, "source": record_digest(source), "binding": source.binding.model_dump(),
            "configuration": configuration, "status": status,
            "report": report.model_dump() if report is not None else None,
            "stdout": digest(stdout), "stderr": digest(stderr), "observation": observation})
        for fingerprint, raw in ((capture.stdout, stdout), (capture.stderr, stderr),
                                 (record_digest(capture), capture.model_dump_json().encode())):
            store._artifact(fingerprint, raw)
        store._put("external_review_capture", source_id, capture, 0)
        verify_manifest(candidate_root, source.frozen)
        return capture
