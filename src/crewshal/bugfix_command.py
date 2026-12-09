"""Passive installed bug-fix preparation; no check or coding runtime executes."""

import json
import os
from pathlib import Path
import stat
import time
from typing import Any

from crewshal.bugfix_baseline import BugfixPolicy, BugfixPreparation, check_toolchain
from crewshal.candidate import CANDIDATE_BYTES, _scan
from crewshal.contracts import Binding, CheckDefinition, Task, record_digest
from crewshal.discovery import discover
from crewshal.durable import CoordinatorStore, private_path
from crewshal.integration import scope_digest
from crewshal.model import DecisionBatch, ProjectModel, decide, digest, model_digest, reconcile
from crewshal.review_command import _output_path, write_json
from crewshal.review_external import materialize
from crewshal.review_snapshot import (
    GIT_TIMEOUT_SECONDS, _canonical_root, _git_dir, _identity, _read_blob,
    _resolve_commit, _tree_index, _validate_allowed_paths,
)
from crewshal.runtime import STREAM_BYTES
from crewshal.supervised import _write_private


def _read_regular(path: Path, limit: int) -> bytes:
    descriptor = os.open(path, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK)
    with os.fdopen(descriptor, "rb") as stream:
        before = os.fstat(stream.fileno())
        if not stat.S_ISREG(before.st_mode) or before.st_size > limit or before.st_nlink != 1:
            raise ValueError("preparation input must be a bounded regular file without hardlinks")
        raw = stream.read(limit + 1)
        after = os.fstat(stream.fileno())
        fields = ("st_dev", "st_ino", "st_size", "st_mtime_ns", "st_ctime_ns", "st_mode", "st_nlink")
        if len(raw) != before.st_size or len(raw) > limit or any(
            getattr(before, field) != getattr(after, field) for field in fields
        ):
            raise ValueError("preparation input changed during capture")
        return raw


def python_binding(selected: Path) -> tuple[Path, bytes, bytes]:
    """Keep the virtualenv invocation separate from its resolved binary identity.

    Configuration fingerprints do not qualify dependencies or execution controls.
    """
    invocation = selected.parent.resolve(strict=True) / selected.name
    if not selected.name or selected.name in {".", ".."}:
        raise ValueError("a selected interpreter file is required")
    resolved = invocation.resolve(strict=True)
    protected=[Path.home()/name for name in (".ssh",".aws",".codex",".claude","Library/Keychains")]
    protected.append(Path("/Library/Keychains"))
    if any(resolved.is_relative_to(path) for path in protected) or not os.access(invocation, os.X_OK):
        raise ValueError("proposed interpreter is not an allowed executable input")
    aliases, links = _python_links(invocation)
    before = resolved.stat()
    invocation_before = invocation.lstat()
    binary = _read_regular(resolved, CANDIDATE_BYTES)
    configuration = invocation.parent.parent / "pyvenv.cfg"
    venv = None
    if configuration.exists() or configuration.is_symlink():
        venv = {"path": str(configuration), "sha256": digest(_read_regular(configuration, STREAM_BYTES))}
    fields = ("st_dev", "st_ino", "st_mode", "st_size", "st_mtime_ns", "st_ctime_ns", "st_nlink")
    after = resolved.stat()
    invocation_after = invocation.lstat()
    if (invocation.resolve(strict=True) != resolved
            or any(getattr(before, field) != getattr(after, field) for field in fields)
            or any(getattr(invocation_before, field) != getattr(invocation_after, field) for field in fields)):
        raise ValueError("selected interpreter changed during binding")
    identity = {
        "invocation": str(invocation), "resolved": str(resolved), "binary": digest(binary),
        "binary_metadata": {field: getattr(after, field) for field in fields},
        "invocation_metadata": {field: getattr(invocation_after, field) for field in fields},
        "venv_configuration": venv, "dependency_qualification": "not_run",
        "aliases": aliases, "symlinks": links,
    }
    body = resolved.parent.parent / "Resources/Python.app/Contents/MacOS/Python"
    if "Python.framework" in resolved.parts and body.exists():
        body = body.resolve(strict=True)
        body_before = body.stat()
        body_data = _read_regular(body, 268435456)
        body_after = body.stat()
        if any(getattr(body_before, field) != getattr(body_after, field) for field in fields):
            raise ValueError("Python framework body changed during binding")
        identity["framework_body"] = {"path": str(body), "sha256": digest(body_data),
            "metadata": {field: getattr(body_after, field) for field in fields}}
    if _python_links(invocation) != (aliases, links):
        raise ValueError("Python execution symlink chain changed during binding")
    return invocation, binary, json.dumps(identity, sort_keys=True, indent=2).encode() + b"\n"


def _python_links(invocation: Path) -> tuple[list[str], list[dict[str, Any]]]:
    """Record only the selected invocation's bounded symlink resolution chain."""
    pending = invocation
    aliases = {str(pending)}
    links: list[dict[str, Any]] = []
    for _ in range(32):
        for prefix in reversed([pending, *pending.parents]):
            if not prefix.is_symlink():
                continue
            info = prefix.lstat()
            target = os.readlink(prefix)
            links.append({"path": str(prefix), "target": target,
                "metadata": {field: getattr(info, field) for field in
                    ("st_dev", "st_ino", "st_mode", "st_size", "st_mtime_ns", "st_ctime_ns", "st_nlink")}})
            pending = Path(os.path.abspath(prefix.parent / target / pending.relative_to(prefix)))
            aliases.add(str(pending))
            break
        else:
            return sorted(aliases), links
    raise ValueError("Python execution symlink chain exceeds its bound")


def prepare_bugfix(
    repository: Path, output: Path, *, revision: str, included_paths: list[str],
    allowed_path: str | list[str], requirement: str, check_program: Path, check_sha256: str,
    interpreter: Path, expected_exit_code: int, expected_stdout: str,
    expected_stderr: str, dirty_policy: str, prepare_only: bool,
    decisions: Path | None = None,
    reuse_model: Path | None = None,
) -> dict[str, Any]:
    """Save a source and command proposal without executing repository instructions.

    Model decisions are optional explicit overlays. No runtime, check, approval,
    run, or evidence is invented when a proposal is saved.
    """
    if not prepare_only:
        raise ValueError("only --prepare-only is available; task and check execution remain closed")
    if dirty_policy != "exclude" or not requirement.strip() or len(requirement) > 65536:
        raise ValueError("explicit dirty exclusion and a bounded requirement are required")
    included = sorted(_validate_allowed_paths(included_paths))
    allowed = sorted(_validate_allowed_paths([allowed_path] if isinstance(allowed_path, str) else allowed_path))
    if not set(allowed) <= set(included):
        raise ValueError("writable scope must be inside the included projection")
    deadline = time.monotonic() + GIT_TIMEOUT_SECONDS
    root = _canonical_root(repository, deadline)
    output = _output_path(root, output)
    git_dir = _git_dir(root, deadline)
    repository_identity = _identity(root, git_dir)
    _resolve_commit(root, revision, "revision", deadline)
    index = _tree_index(root, revision, deadline)
    if not set(included) <= set(index):
        raise ValueError("included paths must exist as regular files in the exact revision")
    if sum(index[path][2] for path in included) > CANDIDATE_BYTES:
        raise ValueError("included projection exceeds the candidate byte limit")
    program = _read_regular(check_program, STREAM_BYTES)
    if digest(program) != check_sha256:
        raise ValueError("check program differs from its explicit digest")
    invocation, interpreter_bytes, interpreter_identity = python_binding(interpreter)
    decision_bytes = _read_regular(decisions, 4194304) if decisions is not None else None
    previous = None
    if reuse_model is not None:
        previous = ProjectModel.model_validate_json(_read_regular(reuse_model, 4194304))
        if previous.project_id != digest(os.fsencode(root)):
            raise ValueError("the reused model belongs to another project")
        # A previous task's sharing decision cannot approve the next task.
        previous = previous.model_copy(update={"facts": [fact for fact in previous.facts if fact.kind != "egress"]})
    files = {path: (_read_blob(root, index[path][0], index[path][2], deadline), index[path][1])
             for path in included}
    if _identity(root, _git_dir(root, deadline)) != repository_identity:
        raise ValueError("repository identity changed during bug-fix preparation")
    output.mkdir(mode=0o700)
    private_path(output)
    materialize(files, output / "baseline")
    initial = _scan(output / "baseline")[0]
    proposal = discover(output / "baseline")
    proposal.project_id = digest(os.fsencode(root))
    proposal = reconcile(proposal, previous)
    write_json(output / "proposal.json", proposal.model_dump())
    project = proposal
    if decision_bytes is not None:
        batch = DecisionBatch.model_validate_json(decision_bytes)
        if batch.model_digest != model_digest(proposal):
            raise ValueError("bug-fix model decision batch is stale")
        project = decide(proposal, batch.decisions)
    program_path = output / "check.py"
    _write_private(program_path, program)
    _write_private(output / "interpreter.json", interpreter_identity)
    environment = {"PYTHONDONTWRITEBYTECODE": "1"}
    definition = CheckDefinition(
        id="bugfix-check", argv=[str(invocation), "-I", "-B", str(program_path), "."], cwd=".",
        environment=digest(json.dumps(environment, sort_keys=True).encode()),
        toolchain=check_toolchain(digest(interpreter_bytes), digest(program), digest(interpreter_identity)),
    )
    task = Task(id="bugfix-task", requirement=requirement, checks=[definition],
                review_required=True, independent_provider=True)
    policy = BugfixPolicy(
        id="bugfix-run", repository=repository_identity, revision=revision,
        included_paths=included, allowed_paths=allowed, initial=record_digest(initial),
        model=model_digest(project), task=record_digest(task), definition=definition,
        check_program=digest(program), interpreter=digest(interpreter_bytes),
        interpreter_identity=digest(interpreter_identity),
        expected_exit_code=expected_exit_code, expected_stdout=expected_stdout,
        expected_stderr=expected_stderr,
    )
    binding = Binding(model=model_digest(project), task=record_digest(task), policy=record_digest(policy),
                      scope=scope_digest(allowed), candidate=record_digest(initial))
    excluded = sorted(set(index) - set(included))
    preparation = BugfixPreparation(
        id=policy.id, project_id=project.project_id, repository_root=str(root), binding=binding, initial=initial,
        policy=record_digest(policy), excluded_files=len(excluded),
        excluded_paths_digest=digest(json.dumps(excluded).encode()),
    )
    store = CoordinatorStore(output / "state")
    try:
        with store.transaction():
            store._put("project", project.project_id, project, 0)
            store._put("task", task.id, task, 0)
            store._put("bugfix_policy", policy.id, policy, 0)
            store._put("bugfix_preparation", preparation.id, preparation, 0)
            for record in (policy, preparation):
                store._artifact(record_digest(record), record.model_dump_json().encode())
            store._artifact(digest(program), program)
            store._artifact(digest(interpreter_identity), interpreter_identity)
            if _scan(output / "baseline")[0] != initial:
                raise ValueError("prepared baseline changed before persistence")
    finally:
        store.close()
    write_json(output / "project.json", project.model_dump())
    write_json(output / "task.json", task.model_dump())
    write_json(output / "policy.json", policy.model_dump())
    write_json(output / "preparation.json", preparation.model_dump())
    write_json(output / "environment.json", environment)
    write_json(output / "excluded-paths.json", excluded)
    result: dict[str, Any] = {
        "status": "bugfix_prepared", "preparation": record_digest(preparation),
        "proposal_digest": model_digest(proposal), "model_digest": model_digest(project),
        "model_confirmation": "pending" if project.unresolved else "explicit_decisions_recorded",
        "source_revision": revision, "repository_identity": repository_identity,
        "included_paths": included, "excluded_files": len(excluded), "allowed_paths": allowed,
        "dirty_policy": "exclude", "checks_status": "not_run", "baseline_status": "not_run",
        "runtime_submissions": 0, "check_submissions": 0, "execution_allowed": False,
        "platform_qualified": False, "baseline_profile": None,
        "actual_provider": None, "actual_model": None, "billing": "unknown",
        "subscription_usage": "unknown", "output": str(output),
        "limitations": ["This projection excludes repository files listed in excluded-paths.json.",
                        "Check bytes and commands are proposals, not execution authority.",
                        "Required runtime identity, isolation, and resource admission remain pending."],
    }
    write_json(output / "result.json", result)
    return result
