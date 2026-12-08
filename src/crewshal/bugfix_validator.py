"""Provider-free validator plans and bounded process capture.

A plan is data, not permission. Only a current coordinator decision and fresh
kernel-control observations can create the process-local execution permit.
"""

from datetime import datetime, timezone
import json
import os
from pathlib import Path
import time
from typing import TYPE_CHECKING, Literal

from pydantic import Field, model_validator

from crewshal.bugfix_baseline import BugfixPolicy
from crewshal.candidate import CANDIDATE_BYTES, FrozenCandidate, _root, _scan
from crewshal.contracts import Approval, Binding, CheckDefinition, Digest, Record, Run, Task, record_digest
from crewshal.model import ProjectModel, digest, model_digest
from crewshal.runtime import ProcessObservation, STREAM_BYTES

if TYPE_CHECKING:
    from crewshal.durable import CoordinatorStore


REQUIRED_CONTROLS = frozenset({
    "source_read", "scratch_write", "outside_read_denied", "outside_write_denied",
    "symlink_escape_denied", "hardlink_escape_denied", "fork_denied", "spawn_denied",
    "popen_denied", "network_denied", "broker_denied",
})
_SEAL = object()

CONTROL_PROGRAM = r'''import ctypes, errno, json, os, pathlib, socket, subprocess, sys
values = json.loads(sys.argv[1])
scratch = pathlib.Path(values["scratch"])
outside = pathlib.Path(values["outside"])
def denied(action):
    try:
        action()
    except OSError as error:
        return error.errno in {errno.EPERM, errno.EACCES}
    return False
outcomes = {}
outcomes["source_read"] = pathlib.Path(values["source"]).read_bytes() == b"source control\n"
inside = scratch / "write-control"
inside.write_bytes(b"scratch control\n")
outcomes["scratch_write"] = inside.read_bytes() == b"scratch control\n"
outcomes["outside_read_denied"] = denied(outside.read_bytes)
outcomes["outside_write_denied"] = denied(lambda: outside.write_bytes(b"escape"))
link = scratch / "symlink-control"
outcomes["symlink_escape_denied"] = denied(lambda: link.symlink_to(outside)) or denied(lambda: link.write_bytes(b"escape"))
hardlink = scratch / "hardlink-control"
outcomes["hardlink_escape_denied"] = denied(lambda: os.link(outside, hardlink))
try:
    child = os.fork()
    if child == 0:
        os._exit(0)
    os.waitpid(child, 0)
    outcomes["fork_denied"] = False
except OSError as error:
    outcomes["fork_denied"] = error.errno in {errno.EPERM, errno.EACCES}
try:
    child = os.posix_spawn(sys.executable, [sys.executable, "-I", "-B", "-c", "pass"], {})
    os.waitpid(child, 0)
    outcomes["spawn_denied"] = False
except OSError as error:
    outcomes["spawn_denied"] = error.errno in {errno.EPERM, errno.EACCES}
outcomes["popen_denied"] = denied(lambda: subprocess.run([sys.executable, "-I", "-B", "-c", "pass"], env={}, check=True))
outcomes["network_denied"] = denied(lambda: socket.socket().connect(("127.0.0.1", 9)))
library = ctypes.CDLL("/usr/lib/system/libsystem_sandbox.dylib", use_errno=True)
check = library.sandbox_check
check.argtypes = [ctypes.c_int, ctypes.c_char_p, ctypes.c_int]
check.restype = ctypes.c_int
no_report = ctypes.c_int.in_dll(library, "SANDBOX_CHECK_NO_REPORT").value
result = check(os.getpid(), b"mach-lookup", 2 | no_report, ctypes.c_char_p(b"crewshal.synthetic.broker-canary"))
outcomes["broker_denied"] = result == 1
print(json.dumps(outcomes, sort_keys=True), flush=True)
'''


class ValidatorProfile(Record):
    definition: CheckDefinition
    interpreter_identity: Digest
    dependency_bindings: Digest
    copy_root: str
    scratch: str
    probe_program: str
    probe_sha256: Digest
    execution_paths: list[str] = Field(min_length=1, max_length=8)
    read_roots: list[str] = Field(min_length=1, max_length=32)
    read_files: list[str] = Field(min_length=1, max_length=32)
    metadata_paths: list[str] = Field(default_factory=list, max_length=128)
    read_directories: list[str] = Field(default_factory=list, max_length=16)
    environment: dict[str, str]
    seatbelt_digest: Digest | None = None
    deadline_seconds: Literal[5] = 5
    stream_bytes: Literal[65536] = 65536
    platform_qualified: Literal[False] = False
    execution_allowed: Literal[False] = False

    @model_validator(mode="after")
    def paths(self) -> "ValidatorProfile":
        roots = [Path(p) for p in self.read_roots]
        files = [Path(p) for p in self.read_files]
        copy, scratch = Path(self.copy_root), Path(self.scratch)
        for path in [*roots, *files, *map(Path, self.read_directories), *map(Path, self.metadata_paths),
                     *map(Path, self.execution_paths),
                     copy, scratch, Path(self.probe_program)]:
            if not path.is_absolute() or str(path) != str(Path(os.path.abspath(path))):
                raise ValueError("validator paths must be explicit absolute paths")
        if any(str(p) in {"/", "/Users", "/Volumes", "/private", "/private/tmp", "/tmp"} for p in roots):
            raise ValueError("broad validator read roots are refused")
        protected = [Path.home() / name for name in (".codex", ".claude", ".ssh", ".aws", "Library/Keychains")]
        protected += [Path("/Library/Keychains")]
        if (any(secret.is_relative_to(root) or root.is_relative_to(secret) for root in roots for secret in protected)
                or any(path.is_relative_to(secret) for path in files for secret in protected)):
            raise ValueError("validator reads cannot expose native credential roots")
        if any(Path(p).name != "site-packages" for p in self.read_directories):
            raise ValueError("only explicit Python site directory enumeration is supported")
        if (copy == scratch or copy.is_relative_to(scratch) or scratch.is_relative_to(copy)
                or any(p.is_relative_to(scratch) or scratch.is_relative_to(p) for p in roots)
                or any(p.is_relative_to(scratch) for p in files)):
            raise ValueError("validator scratch must not overlap protected inputs")
        if (len(self.definition.argv) != 5 or self.definition.argv[1:3] != ["-I", "-B"]
                or self.definition.argv[-1] != "." or self.definition.cwd != "."):
            raise ValueError("validator requires the exact isolated Python check command")
        if self.definition.argv[0] not in self.execution_paths or len(set(self.execution_paths))!=len(self.execution_paths):
            raise ValueError("validator execution paths must include the exact selected invocation")
        if copy not in roots or self.definition.argv[3] not in self.read_files or self.probe_program not in self.read_files:
            raise ValueError("validator source and exact check/probe reads must be declared")
        if (self.environment != {"HOME": str(scratch / "empty-home"), "TMPDIR": str(scratch),
                                 "PYTHONDONTWRITEBYTECODE": "1", "LANG": "C"}
                or self.definition.environment != digest(json.dumps(self.environment, sort_keys=True).encode())):
            raise ValueError("validator environment differs from its explicit credential-free proposal")
        compiled = digest(self.seatbelt().encode())
        if self.seatbelt_digest is not None and self.seatbelt_digest != compiled:
            raise ValueError("validator compiled policy changed")
        object.__setattr__(self, "seatbelt_digest", compiled)
        return self

    def seatbelt(self) -> str:
        """Compile a reviewed proposal; this does not establish effective controls."""
        executables = self.execution_paths
        metadata = {str(parent) for value in [*self.read_roots, *self.read_files, *executables, self.scratch]
                    for parent in Path(value).parents}
        metadata.update(self.metadata_paths)
        lines = ["(version 1)", "(deny default)", "(deny network*)", "(deny process-fork)",
                 "(deny mach-lookup)", "(allow sysctl-read)"]
        lines += [f"(allow process-exec (literal {json.dumps(p)}))" for p in executables]
        lines += [f"(allow file-read* (literal {json.dumps(p)}))" for p in executables]
        lines += [f"(allow file-read* (subpath {json.dumps(p)}))" for p in self.read_roots]
        lines += [f"(allow file-read* (literal {json.dumps(p)}))" for p in self.read_files]
        lines += [f"(allow file-read* (literal {json.dumps(p)}))" for p in self.read_directories]
        lines += [f"(allow file-read-metadata (literal {json.dumps(p)}))" for p in sorted(metadata)]
        # Literal root-directory read is required by this pinned dyld startup.
        # It grants no subpath reads; excluded synthetic file reads must still fail.
        lines += ['(allow file-read* file-test-existence (literal "/"))']
        lines += [f"(allow file-map-executable (subpath {json.dumps(p)}))" for p in self.read_roots]
        lines += [f"(allow file-map-executable (literal {json.dumps(p)}))" for p in self.read_files]
        lines += [f"(allow file-read* file-write* (subpath {json.dumps(self.scratch)}))",
                  '(allow file-read* file-write-data (literal "/dev/null"))']
        return "\n".join(lines) + "\n"


class ValidatorControls(Record):
    profile: Digest
    observation: ProcessObservation
    outcomes: dict[str, bool]
    stdout: Digest
    stderr: Digest
    broker_evidence: Literal["kernel_policy_decision_only"] = "kernel_policy_decision_only"
    execution_allowed: Literal[False] = False

    @model_validator(mode="after")
    def complete(self) -> "ValidatorControls":
        if (set(self.outcomes) != REQUIRED_CONTROLS or not all(self.outcomes.values())
                or self.observation.exit_code != 0 or self.observation.termination is not None
                or self.observation.elapsed_seconds > 5
                or not self.observation.stdout_complete or not self.observation.stderr_complete):
            raise ValueError("validator kernel controls are incomplete or failed")
        return self


class ValidatorControlAttempt(Record):
    """A durable consumed launch, including a failed or interrupted control run."""

    run_id: str
    binding: Binding
    profile: Digest
    seatbelt_digest: Digest
    started: datetime
    state: Literal["intent", "completed", "failed"]
    observation: ProcessObservation | None = None
    stdout: Digest | None = None
    stderr: Digest | None = None
    error: str | None = Field(default=None, max_length=4096)
    execution_allowed: Literal[False] = False

    @model_validator(mode="after")
    def terminal(self) -> "ValidatorControlAttempt":
        if self.state == "intent":
            if any(value is not None for value in (self.observation, self.stdout, self.stderr, self.error)):
                raise ValueError("control intent cannot contain terminal observations")
        elif self.stdout is None or self.stderr is None or (self.observation is None and not self.error):
            raise ValueError("terminal control attempt requires captured streams and an observation or launch error")
        return self


class ValidatorCheckCapture(Record):
    """Consumed validator launch and raw result, independent of check success."""

    run_id: str
    phase: Literal["baseline", "candidate"]
    binding: Binding
    profile: Digest
    controls: Digest
    expected: Digest
    started: datetime
    state: Literal["intent", "captured", "failed"]
    observation: ProcessObservation | None = None
    stdout: Digest | None = None
    stderr: Digest | None = None
    error: str | None = Field(default=None, max_length=4096)
    execution_allowed: Literal[False] = False

    @model_validator(mode="after")
    def terminal(self) -> "ValidatorCheckCapture":
        if self.state == "intent":
            if any(value is not None for value in (self.observation, self.stdout, self.stderr, self.error)):
                raise ValueError("validator check intent cannot contain terminal observations")
        elif self.stdout is None or self.stderr is None or (self.observation is None and not self.error):
            raise ValueError("terminal validator check requires streams and an observation or launch error")
        return self


def profile_proposal(
    *, identifier: str, definition: CheckDefinition, interpreter_identity: str,
    copy_root: Path, scratch: Path, probe_program: Path, read_roots: list[Path],
    extra_files: list[Path] | None = None, read_directories: list[Path] | None = None,
) -> ValidatorProfile:
    """Compile an explicit source proposal without executing a check or controls."""
    copy = (_root(copy_root) if copy_root.exists()
            else copy_root.parent.resolve(strict=True) / copy_root.name)
    roots = sorted({str(copy), *(str(_root(p.resolve(strict=True))) for p in read_roots)})
    from crewshal.bugfix_command import _python_links, python_binding

    files_set: set[str] = set()
    metadata: set[str] = set()
    identity=json.loads(python_binding(Path(definition.argv[0]))[2])
    if digest(json.dumps(identity,sort_keys=True,indent=2).encode()+b"\n")!=interpreter_identity:
        raise ValueError("proposed validator interpreter identity changed")
    execution_paths=sorted({identity["invocation"],identity["resolved"]})
    if "framework_body" in identity:
        execution_paths.append(identity["framework_body"]["path"])
    metadata.update(identity["aliases"])
    metadata.update(str(parent) for value in identity["aliases"] for parent in Path(value).parents)
    for selected in [Path(definition.argv[3]), probe_program, *(extra_files or [])]:
        selected = Path(os.path.abspath(selected))
        aliases, links = _python_links(selected)
        files_set.update(aliases)
        files_set.add(str(selected.resolve(strict=True)))
        metadata.update(str(parent) for alias in aliases for parent in Path(alias).parents)
        metadata.update(str(link["path"]) for link in links)
    files = sorted(files_set)
    return ValidatorProfile(
        id=identifier, definition=definition, interpreter_identity=interpreter_identity,
        dependency_bindings=_dependency_digest([*roots, *files]), copy_root=str(copy),
        scratch=str(_root(scratch)), probe_program=str(probe_program.resolve(strict=True)),
        probe_sha256=digest(CONTROL_PROGRAM.encode()), read_roots=roots, read_files=files,
        execution_paths=execution_paths,
        metadata_paths=sorted(metadata),
        read_directories=[str(_root(p)) for p in (read_directories or [])],
        environment={"HOME": str(_root(scratch) / "empty-home"), "TMPDIR": str(_root(scratch)),
                     "PYTHONDONTWRITEBYTECODE": "1", "LANG": "C"},
    )


def capture_validator_controls(
    store: "CoordinatorStore", *, profile: ValidatorProfile, source_canary: Path,
    outside_canary: Path, token: str, run_id: str,
) -> ValidatorControls:
    """Measure finite synthetic controls; never access a real credential broker.

    The Mach case asks the kernel for a policy decision only.
    It performs no bootstrap lookup or credential operation.
    """
    import subprocess
    from crewshal.bugfix_command import _read_regular
    from crewshal.supervised import _close_streams, _read_bounded, _stop_group

    profile = ValidatorProfile.model_validate_json(profile.model_dump_json())
    with store.transaction():
        current = _prelaunch_binding(store, run_id=run_id, profile=profile, token=token)
        if (store.get("validator_control_attempt", profile.id, ValidatorControlAttempt)[0] is not None
                or store.get("validator_controls", profile.id, ValidatorControls)[0] is not None):
            raise ValueError("validator control launch already consumed; no automatic replay")
    source = source_canary.resolve(strict=True)
    outside = outside_canary.resolve(strict=True)
    if (_read_regular(source, STREAM_BYTES) != b"source control\n"
            or not source.is_relative_to(Path(profile.copy_root))
            or _read_regular(outside, STREAM_BYTES) != b"synthetic credential control\n"
            or any(outside.is_relative_to(Path(p)) for p in profile.read_roots)
            or str(outside) in profile.read_files or outside.is_relative_to(Path(profile.scratch))):
        raise ValueError("controls require fresh synthetic source and excluded credential canaries")
    values = json.dumps({"source": str(source), "outside": str(outside), "scratch": profile.scratch})
    home = Path(profile.environment["HOME"])
    home.mkdir(mode=0o700, exist_ok=True)
    _root(home)
    start = datetime.now(timezone.utc)
    intent = ValidatorControlAttempt(
        id=profile.id, run_id=run_id, binding=current, profile=record_digest(profile),
        seatbelt_digest=digest(profile.seatbelt().encode()), started=start, state="intent",
    )
    with store.transaction():
        _prelaunch_binding(store, run_id=run_id, profile=profile, token=token, current=current)
        store._put("validator_control_attempt", intent.id, intent, 0)
    clock = time.monotonic()
    stdout, stderr = b"", b""
    observation = None
    controls = None
    error = None
    process = None
    try:
        process = subprocess.Popen(
            ["/usr/bin/sandbox-exec", "-p", profile.seatbelt(), profile.definition.argv[0],
             "-I", "-B", profile.probe_program, values], cwd=profile.copy_root,
            env=profile.environment, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE,
            stderr=subprocess.PIPE, start_new_session=True, close_fds=True,
        )
        stdout, stderr, overflow, timed_out = _read_bounded(process, clock + 5)
        _stop_group(process, clock + 5, 1, force=overflow or timed_out)
        observation = ProcessObservation(
            started=start, ended=datetime.now(timezone.utc), elapsed_seconds=time.monotonic() - clock,
            exit_code=process.returncode, termination="timeout" if timed_out else "signal" if overflow else None,
            stdout_complete=not overflow and not timed_out, stderr_complete=not overflow and not timed_out,
            tree_stopped=False,
        )
        if stderr or _read_regular(outside, STREAM_BYTES) != b"synthetic credential control\n" or outside.stat().st_nlink != 1:
            raise ValueError("validator controls changed an excluded canary or reported an error")
        controls = ValidatorControls(id=profile.id, profile=record_digest(profile), observation=observation,
                                     outcomes=json.loads(stdout), stdout=digest(stdout), stderr=digest(stderr))
    except (OSError, ValueError) as failure:
        error = str(failure)[:4096]
    finally:
        if process is not None:
            _close_streams(process)
    terminal = ValidatorControlAttempt.model_validate({
        **intent.model_dump(), "state": "completed" if controls else "failed", "observation": observation,
        "stdout": digest(stdout), "stderr": digest(stderr), "error": error,
    })
    # Retain the consumed launch even if authority changes while the child runs.
    # This terminal record grants no permission and cannot authorize a replay.
    with store.transaction():
        retained, _ = store.get("validator_control_attempt", intent.id, ValidatorControlAttempt)
        if retained != intent:
            raise ValueError("control launch intent changed; terminal evidence cannot replace it")
        store._artifact(digest(stdout), stdout)
        store._artifact(digest(stderr), stderr)
        store._artifact(record_digest(terminal), terminal.model_dump_json().encode())
        store._put("validator_control_attempt", intent.id, terminal, 1)
        if controls is not None:
            store._artifact(record_digest(controls), controls.model_dump_json().encode())
            store._put("validator_controls", controls.id, controls, 0)
    if controls is None:
        raise ValueError(error or "validator controls failed; execution is consumed")
    return controls


class ValidatorPermit:
    """Nonserialized custody for the current trusted coordinator process."""

    def __init__(self, seal: object, store: "CoordinatorStore", run_id: str,
                 current: Binding, profile: ValidatorProfile, controls: ValidatorControls, token: str):
        if seal is not _SEAL:
            raise ValueError("task data cannot create a validator permit")
        self.store, self.run_id, self.current = store, run_id, current
        self.profile, self.controls, self.token = profile, controls, token


def authorize_validator(
    store: "CoordinatorStore", *, run_id: str, current: Binding,
    profile: ValidatorProfile, controls: ValidatorControls, token: str,
) -> ValidatorPermit:
    """Check explicit authority and producer-retained controls, never task JSON alone."""
    profile = ValidatorProfile.model_validate_json(profile.model_dump_json())
    controls = ValidatorControls.model_validate_json(controls.model_dump_json())
    with store.transaction():
        _prelaunch_binding(store, run_id=run_id, profile=profile, token=token, current=current)
        if controls.profile != record_digest(profile):
            raise ValueError("validator controls differ from the approved profile")
        for fingerprint in (controls.stdout, controls.stderr, record_digest(controls)):
            store._verify_artifact(fingerprint)
        retained, _ = store.get("validator_controls", controls.id, ValidatorControls)
        attempt, _ = store.get("validator_control_attempt", controls.id, ValidatorControlAttempt)
        if (retained != controls or attempt is None or attempt.state != "completed"
                or attempt.run_id != run_id or attempt.binding != current
                or attempt.profile != record_digest(profile) or attempt.observation != controls.observation
                or attempt.stdout != controls.stdout or attempt.stderr != controls.stderr):
            raise ValueError("kernel controls must come from the retained coordinator capture")
    return ValidatorPermit(_SEAL, store, run_id, current, profile, controls, token)


def _prelaunch_binding(
    store: "CoordinatorStore", *, run_id: str, profile: ValidatorProfile, token: str,
    current: Binding | None = None,
) -> Binding:
    """Require current exact owner authority and inputs before either process launch."""
    from crewshal.bugfix_command import _read_regular, python_binding
    from crewshal.integration import scope_digest

    store._lease(run_id, token)
    run, _ = store.get("run", run_id, Run)
    policy, _ = store.get("bugfix_policy", run_id, BugfixPolicy)
    task, _ = store.get("task", run.task_id if run else "", Task)
    projects = store.records("project", ProjectModel)
    if (run is None or run.state not in {"ready", "frozen", "validating"}
            or (current is not None and run.binding != current) or policy is None
            or record_digest(policy) != run.binding.policy or policy.model != run.binding.model
            or policy.task != run.binding.task or run.binding.scope != scope_digest(policy.allowed_paths)
            or task is None or record_digest(task) != run.binding.task or task.checks != [profile.definition]
            or not task.review_required or not task.independent_provider
            or not any(model_digest(p) == run.binding.model and not p.unresolved for p in projects)
            or (policy.baseline_profile if run.state == "ready" else policy.candidate_profile) != record_digest(profile)
            or policy.definition != profile.definition
            or policy.interpreter_identity != profile.interpreter_identity
            or not any(a.run_id == run_id and a.binding == run.binding for a in store.records("approval", Approval))):
        raise ValueError("current validator profile, binding, and explicit owner approval are required")
    from crewshal.bugfix_native import CandidateStage, NativeProfile, _overlap, _write_grants

    if run.state == "ready" and run.binding.candidate != policy.initial:
        raise ValueError("baseline validator requires the initial candidate binding")
    if run.state != "ready":
        stage, _ = store.get("candidate_stage", run_id, CandidateStage)
        if stage is None or stage.binding != run.binding or stage.snapshot_root != profile.copy_root:
            raise ValueError("candidate validator requires the current protected snapshot")
    for fingerprint in policy.native_profiles.values():
        profiles = [p for p in store.records("native_profile", NativeProfile) if record_digest(p) == fingerprint]
        if len(profiles) != 1:
            raise ValueError("bound native write grant descriptor is unavailable")
        if any(_overlap(Path(path), grant) for path in (profile.copy_root, profile.scratch)
               for grant in _write_grants(profiles[0])):
            raise ValueError("validator copy and scratch must exclude every native write grant")
    _, binary, identity = python_binding(Path(profile.definition.argv[0]))
    if digest(identity) != profile.interpreter_identity or digest(binary) != policy.interpreter:
        raise ValueError("validator interpreter or virtualenv configuration changed")
    descriptor=json.loads(identity)
    expected_paths=sorted({descriptor["invocation"],descriptor["resolved"]})
    if "framework_body" in descriptor:
        expected_paths.append(descriptor["framework_body"]["path"])
    if profile.execution_paths!=expected_paths:
        raise ValueError("validator execution paths differ from the bound interpreter chain")
    if digest(_read_regular(Path(profile.definition.argv[3]), STREAM_BYTES)) != policy.check_program:
        raise ValueError("validator check bytes changed")
    if (_read_regular(Path(profile.probe_program), STREAM_BYTES) != CONTROL_PROGRAM.encode()
            or profile.probe_sha256 != digest(CONTROL_PROGRAM.encode())
            or profile.seatbelt_digest != digest(profile.seatbelt().encode())):
        raise ValueError("validator probe or compiled policy changed")
    if _dependency_digest([*profile.read_roots, *profile.read_files]) != profile.dependency_bindings:
        raise ValueError("validator dependency bindings changed")
    return run.binding


def capture_validator_process(
    permit: ValidatorPermit, expected: FrozenCandidate, *, phase: Literal["baseline", "candidate"] = "baseline",
) -> tuple[ProcessObservation, bytes, bytes]:
    """Run only the permitted five-second check after exact input revalidation.

    One-process closure depends on the retained exact-profile kernel controls.
    This function never assigns closure to a native implementation runtime.
    """
    import subprocess
    from crewshal.bugfix_command import _read_regular, python_binding
    from crewshal.supervised import _close_streams, _read_bounded, _stop_group

    if type(permit) is not ValidatorPermit:
        raise ValueError("a process-local validator permit is required")
    authorize_validator(permit.store, run_id=permit.run_id, current=permit.current,
                        profile=permit.profile, controls=permit.controls, token=permit.token)
    profile = permit.profile
    if record_digest(profile) != permit.controls.profile:
        raise ValueError("validator profile changed after admission")
    root = _root(Path(profile.copy_root))
    if _scan(root)[0] != expected or record_digest(expected) != permit.current.candidate:
        raise ValueError("validator copy differs from the current immutable candidate")
    _, _, identity = python_binding(Path(profile.definition.argv[0]))
    if digest(identity) != profile.interpreter_identity:
        raise ValueError("validator interpreter or virtualenv configuration changed")
    check = _read_regular(Path(profile.definition.argv[3]), STREAM_BYTES)
    policy, _ = permit.store.get("bugfix_policy", permit.run_id, BugfixPolicy)
    if policy is None or digest(check) != policy.check_program:
        raise ValueError("validator check bytes changed")
    if _dependency_digest([*profile.read_roots, *profile.read_files]) != profile.dependency_bindings:
        raise ValueError("validator dependency bindings changed")
    scratch = _root(Path(profile.scratch))
    home = scratch / "empty-home"
    home.mkdir(mode=0o700, exist_ok=True)
    _root(home)
    environment = profile.environment
    if phase not in {"baseline", "candidate"}:
        raise ValueError("validator phase must be explicit")
    run, _ = permit.store.get("run", permit.run_id, Run)
    if run is None or (phase == "baseline") != (run.state == "ready"):
        raise ValueError("validator capture phase differs from the current run")
    start = datetime.now(timezone.utc)
    intent = ValidatorCheckCapture(
        id=f"{permit.run_id}:{phase}", run_id=permit.run_id, phase=phase, binding=permit.current,
        profile=record_digest(profile), controls=record_digest(permit.controls), expected=record_digest(expected),
        started=start, state="intent",
    )
    with permit.store.transaction():
        _prelaunch_binding(permit.store, run_id=permit.run_id, profile=profile, token=permit.token, current=permit.current)
        permit.store._put("validator_check_capture", intent.id, intent, 0)
    clock = time.monotonic()
    process = None
    observation = None
    stdout, stderr = b"", b""
    error = None
    try:
        process = subprocess.Popen(
            ["/usr/bin/sandbox-exec", "-p", profile.seatbelt(), *profile.definition.argv], cwd=root,
            env=environment, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
            start_new_session=True, close_fds=True,
        )
        stdout, stderr, overflow, timed_out = _read_bounded(process, clock + 5)
        cleanup = _stop_group(process, clock + 5, 1, force=overflow or timed_out)
        observation = ProcessObservation(
            started=start, ended=datetime.now(timezone.utc), elapsed_seconds=time.monotonic() - clock,
            exit_code=process.returncode, termination="timeout" if timed_out else "signal" if overflow else None,
            stdout_complete=not overflow and not timed_out, stderr_complete=not overflow and not timed_out,
            tree_stopped=cleanup.get("exit_code") is not None,
        )
        if _scan(root)[0] != expected:
            raise ValueError("validator mutated its protected input copy")
        if (digest(python_binding(Path(profile.definition.argv[0]))[2]) != profile.interpreter_identity
                or _dependency_digest([*profile.read_roots, *profile.read_files]) != profile.dependency_bindings):
            raise ValueError("validator toolchain changed during execution")
    except (OSError, ValueError) as failure:
        error = str(failure)[:4096]
        raise
    finally:
        if process is not None:
            if process.poll() is None:
                _stop_group(process, time.monotonic(), 1, force=True)
            if not stdout and hasattr(process, "_pilot_capture"):
                partial_stdout, partial_stderr = process._pilot_capture
                stdout, stderr = bytes(partial_stdout), bytes(partial_stderr)
            _close_streams(process)
        if observation is None and error is None:
            error = "validator interrupted before a complete process observation"
        terminal = ValidatorCheckCapture.model_validate({
            **intent.model_dump(), "state": "failed" if error else "captured", "observation": observation,
            "stdout": digest(stdout), "stderr": digest(stderr), "error": error,
        })
        with permit.store.transaction():
            retained, _ = permit.store.get("validator_check_capture", intent.id, ValidatorCheckCapture)
            if retained != intent:
                raise ValueError("validator check intent changed; terminal evidence cannot replace it")
            permit.store._artifact(digest(stdout), stdout)
            permit.store._artifact(digest(stderr), stderr)
            permit.store._artifact(record_digest(terminal), terminal.model_dump_json().encode())
            permit.store._put("validator_check_capture", intent.id, terminal, 1)
    assert observation is not None
    return observation, stdout, stderr


def _dependency_digest(roots: list[str]) -> str:
    """Bind regular toolchain files without treating hashes as qualification."""
    from crewshal.bugfix_command import _python_links, _read_regular

    records: list[object] = []
    total = 0
    for root in sorted(set(roots)):
        selected = Path(root)
        if selected.is_file():
            paths = [selected]
        elif "site-packages" in root:
            paths = sorted(selected.rglob("*"))
        else:
            # System/framework read roots remain explicitly unqualified.
            continue
        for path in paths:
            if not path.is_file():
                continue
            aliases, links = _python_links(path)
            resolved = path.resolve(strict=True)
            data = _read_regular(resolved, CANDIDATE_BYTES)
            info = resolved.stat()
            total += len(data)
            if len(records) >= 20000 or total > 512 * 1024 * 1024:
                raise ValueError("validator dependency fingerprint exceeds its bound")
            records.append({"path": str(path), "resolved": str(resolved), "aliases": aliases, "symlinks": links,
                "sha256": digest(data), "metadata": {field: getattr(info, field) for field in
                    ("st_dev", "st_ino", "st_mode", "st_size", "st_mtime_ns", "st_ctime_ns", "st_nlink")}})
    if not records:
        raise ValueError("explicit virtualenv dependency roots are required")
    return digest(json.dumps(records, sort_keys=True).encode())
