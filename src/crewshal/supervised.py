"""Supervised native Codex pilot; diagnostic exception, never qualified execution.

No arbitrary command, task, model, provider or sandbox. Frozen README-only flow.
Snapshots are unqualified byte copies; descendant ownership remains unknown.
"""

from __future__ import annotations

import hashlib
import json
import os
import select
import shutil
import signal
import subprocess
import sys
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from crewshal.candidate import _scan, prepare_candidate
from crewshal.contracts import record_digest
from crewshal.durable import private_path
from crewshal.runtime_batch import AFTER, BEFORE, CHECK_SOURCE, REQUIREMENT

STREAM_LIMIT = 65536
DEFAULT_DEADLINE_SECONDS = 120
GRACE_SECONDS = 5
CAPTURE_CHUNK = 4096
SUBPROCESS_TIMEOUT_SECONDS = 10
EXPECTED_BASELINE_STDERR = b"phase-2d-check: README bytes differ\n"
CONFIG_OVERRIDES = (
    "approval_policy=never",
    'model_provider="crewshal_openai"',
    "model_reasoning_effort=low",
    "project_doc_max_bytes=0",
    "web_search=disabled",
    "features.multi_agent=false",
    'model_providers.crewshal_openai.name="OpenAI"',
    'model_providers.crewshal_openai.wire_api="responses"',
    "model_providers.crewshal_openai.requires_openai_auth=true",
    "model_providers.crewshal_openai.supports_websockets=false",
    "model_providers.crewshal_openai.request_max_retries=0",
    "model_providers.crewshal_openai.stream_max_retries=0",
    'forced_login_method="chatgpt"',
)
ENV_ALLOWLIST = ("HOME", "CODEX_HOME", "PATH", "TMPDIR", "LANG")
EXPECTED_ORIGINAL_FILES = ("README.md", "dirty-marker.txt", ".git/fixture-metadata")
SANDBOX = "/usr/bin/sandbox-exec"
SANDBOX_PROFILE = "(version 1)(allow default)(deny network*)"


class SupervisedRefused(ValueError):
    pass


def _utcnow() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def _sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(65536), b""):
            digest.update(chunk)
    return digest.hexdigest()


def _sha256_data(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def _write_private(path: Path, data: bytes, mode: int = 0o600) -> None:
    path.parent.mkdir(parents=True, mode=0o700, exist_ok=True)
    fd = os.open(path, os.O_CREAT | os.O_EXCL | os.O_WRONLY | os.O_NOFOLLOW, mode)
    with os.fdopen(fd, "wb") as stream:
        os.fchmod(stream.fileno(), mode)
        stream.write(data)
        stream.flush()
        os.fsync(stream.fileno())
    directory = os.open(path.parent, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW)
    try:
        os.fsync(directory)
    finally:
        os.close(directory)


def _write_json(path: Path, payload: dict[str, Any]) -> None:
    _write_private(path, (json.dumps(payload, indent=2, sort_keys=True) + "\n").encode())


def _read_bounded(process: Any, deadline: float) -> tuple[bytes, bytes, bool, bool]:
    stdout = bytearray()
    stderr = bytearray()
    process._pilot_capture = (stdout, stderr)
    overflow = False
    timed_out = False
    open_fds = {process.stdout.fileno(): "stdout", process.stderr.fileno(): "stderr"}
    while open_fds:
        remaining = deadline - time.monotonic()
        if remaining <= 0:
            timed_out = True
            return bytes(stdout), bytes(stderr), overflow, timed_out
        readable, _, _ = select.select(list(open_fds), [], [], remaining)
        if not readable:
            timed_out = True
            return bytes(stdout), bytes(stderr), overflow, timed_out
        for fd in readable:
            chunk = os.read(fd, CAPTURE_CHUNK)
            if not chunk:
                open_fds.pop(fd)
                continue
            target = stdout if open_fds[fd] == "stdout" else stderr
            if len(target) + len(chunk) > STREAM_LIMIT:
                target.extend(chunk[: max(0, STREAM_LIMIT - len(target))])
                overflow = True
                return bytes(stdout), bytes(stderr), overflow, timed_out
            target.extend(chunk)
    return bytes(stdout), bytes(stderr), overflow, timed_out


def _stop_group(
    process: Any, deadline: float, grace: float, *, force: bool = False
) -> dict[str, Any]:
    """Reap the direct child and signal its group; escaped descendants stay unknown."""
    cleanup: dict[str, Any] = {"pid": process.pid, "cleanup": "unavailable", "timed_out": False}
    try:
        if not force:
            try:
                process.wait(timeout=max(0.0, deadline - time.monotonic()))
            except subprocess.TimeoutExpired:
                cleanup["timed_out"] = True
        natural_exit = process.poll()
        for sig in (signal.SIGTERM, signal.SIGKILL):
            try:
                os.killpg(process.pid, sig)
            except ProcessLookupError:
                pass
            if process.poll() is None:
                try:
                    process.wait(timeout=max(grace, 0.1))
                except subprocess.TimeoutExpired:
                    if sig == signal.SIGKILL:
                        cleanup["error"] = "direct child did not close within cleanup grace"
                        return cleanup
        cleanup.update(
            cleanup="exited" if natural_exit is not None else "terminated",
            exit_code=process.returncode,
            process_group_cleanup_attempted=True,
            descendant_ownership="unknown",
        )
    except OSError as error:
        cleanup["error"] = f"process-group cleanup failed: {error}"
    return cleanup


def _close_streams(process: Any) -> None:
    for stream in (process.stdin, process.stdout, process.stderr):
        try:
            if stream is not None:
                stream.close()
        except Exception:
            pass


def _nested_error_type(obj: Any, depth: int = 0) -> bool:
    if depth > 16:
        return False
    if isinstance(obj, dict):
        event_type = obj.get("type")
        if isinstance(event_type, str) and (
            "error" in event_type or "failed" in event_type or "fatal" in event_type
        ):
            return True
        return any(_nested_error_type(value, depth + 1) for value in obj.values())
    if isinstance(obj, list):
        return any(_nested_error_type(value, depth + 1) for value in obj[:64])
    return False


def _parse_jsonl(data: bytes) -> tuple[dict[str, Any] | None, list[str]]:
    if not data:
        return None, ["empty stdout"]
    if not data.endswith(b"\n"):
        return None, ["final event not newline-terminated"]
    rows: list[dict[str, Any]] = []
    for line in data.splitlines():
        stripped = line.strip()
        if not stripped:
            continue
        try:
            row = json.loads(stripped)
        except (ValueError, UnicodeDecodeError):
            return None, ["JSONL row is not JSON"]
        if not isinstance(row, dict):
            return None, ["JSONL row is not a JSON object"]
        if _nested_error_type(row):
            return None, ["event reports an error"]
        rows.append(row)
    if not rows:
        return None, ["no JSONL rows"]
    threads = [index for index, row in enumerate(rows) if row.get("type") == "thread.started"]
    turns = [index for index, row in enumerate(rows) if row.get("type") == "turn.started"]
    completed = [index for index, row in enumerate(rows) if row.get("type") == "turn.completed"]
    if len(threads) != 1:
        return None, ["expected exactly one thread.started"]
    if len(turns) != 1:
        return None, ["expected exactly one turn.started"]
    if threads[0] > turns[0]:
        return None, ["thread.started must precede turn.started"]
    if len(completed) != 1:
        return None, ["expected exactly one terminal turn.completed"]
    if completed[0] != len(rows) - 1:
        return None, ["terminal event must be last"]
    if completed[0] < turns[0]:
        return None, ["turn.completed must follow turn.started"]
    return rows[-1], []


def _run_checker(checker: Path, candidate: Path) -> dict[str, Any]:
    command = [
        SANDBOX,
        "-p",
        SANDBOX_PROFILE,
        sys.executable,
        "-I",
        "-B",
        str(checker.resolve()),
        str(candidate.resolve()),
    ]
    identity = {"command": command, "command_digest": _sha256_data(json.dumps(command).encode())}
    if not Path(SANDBOX).exists():
        return {**identity, "exit_code": None, "stdout": b"", "stderr": b"", "unavailable": "sandbox-exec missing"}
    try:
        process = subprocess.run(
            command,
            capture_output=True,
            env={},
            timeout=SUBPROCESS_TIMEOUT_SECONDS,
            check=False,
        )
    except subprocess.TimeoutExpired:
        return {**identity, "exit_code": None, "stdout": b"", "stderr": b"", "unavailable": "checker timed out"}
    except OSError as error:
        return {**identity, "exit_code": None, "stdout": b"", "stderr": b"", "unavailable": str(error)}
    return {
        **identity,
        "exit_code": process.returncode,
        "stdout": process.stdout,
        "stderr": process.stderr,
        "unavailable": None,
        "stdout_digest": _sha256_data(process.stdout),
        "stderr_digest": _sha256_data(process.stderr),
    }


def _check_original(original: Path, inventory: dict[str, dict[str, Any]]) -> list[str]:
    errors: list[str] = []
    expected = set(EXPECTED_ORIGINAL_FILES) | {".git"}
    observed: set[str] = set()
    for directory in (original, original / ".git"):
        if (
            directory.is_symlink() or not directory.is_dir()
            or directory.stat().st_mode & 0o777 != 0o700
        ):
            return ["original directory changed"]
        with os.scandir(directory) as entries:
            for entry in entries:
                relative = (directory / entry.name).relative_to(original).as_posix()
                if relative not in expected or entry.is_symlink():
                    return ["unexpected original entry: " + relative]
                if relative in observed:
                    return ["duplicate original entry"]
                observed.add(relative)
    if observed != expected:
        return ["original inventory differs"]
    for name in EXPECTED_ORIGINAL_FILES:
        path = original / name
        if not path.is_file() or path.is_symlink():
            errors.append(f"missing/unsafe original file: {name}")
            continue
        stat = path.stat()
        expected_info = inventory[name]
        if _sha256_file(path) != expected_info["sha256"]:
            errors.append(f"original bytes differ: {name}")
        if stat.st_mode & 0o777 != expected_info["mode"]:
            errors.append(f"original mode differs: {name}")
    return errors


def run_supervised_pilot(
    output: Path,
    *,
    supervised_pilot: bool,
    accept_subscription_usage: bool,
    platform: str | None = None,
    deadline_seconds: float = DEFAULT_DEADLINE_SECONDS,
    grace_seconds: float = GRACE_SECONDS,
) -> dict[str, Any]:
    output = Path(output)
    result: dict[str, Any] = {
        "status": "refused",
        "qualified": False,
        "execution_allowed": False,
        "platform_qualified": False,
        "usage_billing_unknown": True,
        "descendant_ownership": "unknown",
        "version": None,
        "native_version": None,
        "requested_model": "gpt-6.1-sol",
        "requested_provider": "openai",
        "actual_model_unknown": True,
        "actual_provider_unknown": True,
        "started_at": _utcnow(),
        "ended_at": None,
        "elapsed_seconds": None,
        "submission": "one, no retry",
        "failures": [],
    }
    failures: list[str] = []
    started_monotonic = time.monotonic()
    owned = False
    process: subprocess.Popen[bytes] | None = None

    def persist() -> None:
        result["failures"] = failures
        result["ended_at"] = _utcnow()
        result["elapsed_seconds"] = round(time.monotonic() - started_monotonic, 3)
        if owned:
            try:
                _write_json(output / "result.json", result)
            except OSError as error:
                result["status"] = "supervised_pilot_failed"
                failures.append(f"terminal report could not be saved: {error}")
                result["failures"] = failures

    try:
        import crewshal

        result["version"] = crewshal.__version__
        if not (supervised_pilot and accept_subscription_usage):
            raise SupervisedRefused("both --supervised-pilot and --accept-subscription-usage are required")
        plat = platform or sys.platform
        if plat != "darwin":
            raise SupervisedRefused(f"native macOS launch refused on platform {plat!r}")
        if not (0 < deadline_seconds <= DEFAULT_DEADLINE_SECONDS):
            raise SupervisedRefused("deadline_seconds must be in 0<deadline<=120")
        if not (0 <= grace_seconds <= GRACE_SECONDS):
            raise SupervisedRefused("grace_seconds must be in 0<=grace<=5")

        parent = output.parent.resolve(strict=True)
        resolved = parent / output.name
        checkout = Path.cwd().resolve()
        if resolved == checkout or checkout in resolved.parents or resolved in checkout.parents:
            raise SupervisedRefused("output must be outside the current checkout")
        if resolved.is_relative_to(Path(__file__).resolve().parent):
            raise SupervisedRefused("output must be outside the installed package")
        if any((ancestor / ".git").exists() for ancestor in resolved.parents):
            raise SupervisedRefused("pilot output must be outside Git repositories")
        if resolved.exists() or resolved.is_symlink():
            raise SupervisedRefused("output path already exists")

        resolved.mkdir(mode=0o700)
        owned = True
        private_path(resolved)
        output = resolved

        # Original README-before fixture with original inventory.
        original = output / "original"
        original.mkdir(mode=0o700)
        (original / "README.md").write_bytes(BEFORE)
        (original / "dirty-marker.txt").write_bytes(b"original uncommitted marker\n")
        (original / ".git").mkdir(mode=0o700)
        (original / ".git" / "fixture-metadata").write_bytes(b"synthetic original metadata\n")
        inventory: dict[str, dict[str, Any]] = {}
        for name in EXPECTED_ORIGINAL_FILES:
            path = original / name
            stat = path.stat()
            inventory[name] = {"sha256": _sha256_file(path), "mode": stat.st_mode & 0o777}

        candidate_dir = output / "candidate"
        initial = prepare_candidate(original, candidate_dir, ["README.md"])
        initial_digest = record_digest(initial)
        if [file.path for file in initial.files] != ["README.md"]:
            raise SupervisedRefused("initial candidate inventory differs")
        initial_readme = initial.files[0]

        checker = output / "check" / "check.py"
        _write_private(checker, CHECK_SOURCE, 0o600)

        # Baseline checker: must fail exactly as expected before launch.
        baseline = _run_checker(checker, candidate_dir)
        if baseline.get("unavailable") or baseline["exit_code"] != 1:
            raise SupervisedRefused(f"baseline checker unavailable or not expected to fail: {baseline.get('unavailable') or baseline['exit_code']}")
        if baseline["stderr"] != EXPECTED_BASELINE_STDERR:
            raise SupervisedRefused("baseline checker stderr differs")

        # Native version probe, finite timeout, before any launch.
        codex_path = shutil.which("codex")
        if not codex_path:
            raise SupervisedRefused("codex executable not resolved")
        codex_resolved = Path(codex_path).resolve(strict=True)
        codex_digest = _sha256_file(codex_resolved)
        native_version = None
        try:
            version_process = subprocess.run(
                [str(codex_resolved), "--version"],
                capture_output=True,
                env={key: os.environ[key] for key in ENV_ALLOWLIST if os.environ.get(key)},
                timeout=SUBPROCESS_TIMEOUT_SECONDS,
                check=False,
            )
            native_version = (
                version_process.stdout or version_process.stderr
            ).decode("utf-8", "replace").strip()[:500]
            if version_process.returncode != 0 or not native_version.startswith("codex-cli "):
                raise SupervisedRefused("native version probe did not identify Codex")
        except (subprocess.TimeoutExpired, OSError) as error:
            raise SupervisedRefused(f"native version probe failed: {error}")

        login = subprocess.run(
            [str(codex_resolved), "login", "status"],
            capture_output=True,
            env={key: os.environ[key] for key in ENV_ALLOWLIST if os.environ.get(key)},
            timeout=SUBPROCESS_TIMEOUT_SECONDS,
            check=False,
        )
        if login.returncode != 0 or (login.stdout + login.stderr).strip() != b"Logged in using ChatGPT":
            raise SupervisedRefused("a native ChatGPT login is required; API billing is not admitted")
        result["authentication"] = "native_chatgpt_login_observed"

        argv = [
            str(codex_resolved),
            "exec",
            "--ephemeral",
            "--ignore-user-config",
            "--ignore-rules",
            "--skip-git-repo-check",
            "--color",
            "never",
            "--json",
            "-C",
            str(candidate_dir),
            "-s",
            "workspace-write",
            "-m",
            "gpt-6.1-sol",
        ]
        for override in CONFIG_OVERRIDES:
            argv += ["--config", override]

        intent = {
            "created_at": _utcnow(),
            "status": "intent_recorded",
            "version": result["version"],
            "native_version_stdout": native_version,
            "admission": {
                "supervised_pilot_acknowledged": supervised_pilot,
                "subscription_usage_acknowledged": accept_subscription_usage,
                "authority": "explicit local operator flags; unqualified pilot only",
            },
            "validator": {
                "command": baseline["command"],
                "source_sha256": _sha256_data(CHECK_SOURCE),
                "interpreter_sha256": _sha256_file(Path(sys.executable).resolve()),
                "provider_credentials": "not inherited",
                "network": "denied by Seatbelt",
            },
            "base": {
                "original_inventory_digest": _sha256_data(
                    json.dumps(inventory, sort_keys=True).encode()
                ),
                "original_hashes": {name: info["sha256"] for name, info in inventory.items()},
                "initial_candidate_manifest_digest": initial_digest,
                "initial_candidate_files": [file.path for file in initial.files],
            },
            "command": {
                "resolved_executable": str(codex_resolved),
                "resolved_executable_sha256": codex_digest,
                "native_version_stdout": native_version,
                "argv": argv,
                "argv_digest": _sha256_data(json.dumps(argv).encode()),
                "task_digest": _sha256_data(REQUIREMENT.encode()),
                "config_overrides": list(CONFIG_OVERRIDES),
                "config_digest": _sha256_data(json.dumps(CONFIG_OVERRIDES).encode()),
                "requested_model": "gpt-6.1-sol",
                "requested_provider": "openai",
                "native_provider_profile": "crewshal_openai",
                "actual_model": None,
                "actual_provider": None,
                "actual_model_unknown": True,
                "actual_provider_unknown": True,
                "deadline_seconds": deadline_seconds,
                "submission": "one, no automatic retry",
            },
            "task": {"kind": "README-only synthetic fixture", "requirement": REQUIREMENT},
            "env_allowlist_keys": [key for key in ENV_ALLOWLIST if os.environ.get(key)],
            "capture": {"stdout_bytes": STREAM_LIMIT, "stderr_bytes": STREAM_LIMIT},
            "qualified": False,
            "execution_allowed": False,
        }
        _write_json(output / "intent.json", intent)
        result["native_version"] = native_version
        result["intent_path"] = str(output / "intent.json")

        captures_dir = output / "captures"
        captures_dir.mkdir(mode=0o700)
        captures_dir.chmod(0o700)

        start_time = time.monotonic()
        deadline = start_time + deadline_seconds
        result["native_started_at"] = _utcnow()
        process = subprocess.Popen(
            argv,
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            env={key: os.environ[key] for key in ENV_ALLOWLIST if os.environ.get(key)},
            cwd=str(candidate_dir),
            start_new_session=True,
            close_fds=True,
        )
        result["pid"] = process.pid
        result["capture_complete"] = False

        outcome = None
        try:
            try:
                if process.stdin is not None:
                    process.stdin.write(REQUIREMENT.encode())
                    process.stdin.flush()
                    process.stdin.close()
            except (BrokenPipeError, OSError, ValueError) as error:
                raise SupervisedRefused(f"task input delivery failed: {error}")

            stdout, stderr, overflow, timed_out = _read_bounded(process, deadline)
            result["capture_complete"] = not (overflow or timed_out)
            outcome = _stop_group(process, deadline, grace_seconds, force=overflow or timed_out)
            _close_streams(process)
            result["native_ended_at"] = _utcnow()
            result["native_elapsed_seconds"] = round(time.monotonic() - start_time, 3)
            _write_private(captures_dir / "stdout.bin", stdout)
            _write_private(captures_dir / "stderr.bin", stderr)
            result["stdout_path"] = str(captures_dir / "stdout.bin")
            result["stderr_path"] = str(captures_dir / "stderr.bin")
            result["cleanup"] = outcome
            result["termination"] = outcome.get("cleanup")
            result["exit_code"] = outcome.get("exit_code")
            result["stdout_bytes"] = len(stdout)
            result["stderr_bytes"] = len(stderr)
            result["stdout_digest"] = _sha256_data(stdout)
            result["stderr_digest"] = _sha256_data(stderr)
            result["overflow"] = bool(overflow)
            result["timed_out"] = bool(timed_out or outcome["timed_out"])
            result["elapsed_seconds"] = round(time.monotonic() - start_time, 3)

            cleanup_ok = outcome.get("cleanup") in ("exited", "terminated", "killed", "already_gone")
            if not cleanup_ok:
                raise SupervisedRefused("cleanup unavailable: " + str(outcome))
            if overflow:
                raise SupervisedRefused("stream capture exceeded the bound")
            if result["timed_out"]:
                raise SupervisedRefused("deadline exceeded")
            if outcome.get("exit_code") != 0:
                raise SupervisedRefused(f"native command exited {outcome.get('exit_code')}")

            last_event, errors = _parse_jsonl(stdout)
            if last_event is None:
                raise SupervisedRefused("terminal JSONL invalid: " + "; ".join(errors))

            # Original and candidate scope.
            original_errors = _check_original(original, inventory)
            if original_errors:
                raise SupervisedRefused("original changed: " + "; ".join(original_errors))

            manifest, contents = _scan(candidate_dir)
            paths = [file.path for file in manifest.files]
            if paths != ["README.md"]:
                raise SupervisedRefused("candidate must contain exactly README.md: " + ",".join(paths))
            file_info = manifest.files[0]
            if file_info.kind != "file":
                raise SupervisedRefused("README.md is not a regular file")
            if file_info.mode != initial_readme.mode:
                raise SupervisedRefused("README.md mode changed")
            if contents.get("README.md") != AFTER:
                raise SupervisedRefused("README bytes differ from expected")
            candidate_digest = record_digest(manifest)
            if candidate_digest == initial_digest:
                raise SupervisedRefused("candidate unchanged unexpectedly")

            # Snapshot and validation copy, both unqualified byte copies.
            snapshot_dir = output / "snapshot"
            snapshot = prepare_candidate(candidate_dir, snapshot_dir, ["README.md"])
            snapshot_digest = record_digest(snapshot)
            validation_dir = output / "validation"
            validation = prepare_candidate(snapshot_dir, validation_dir, ["README.md"])
            validation_digest = record_digest(validation)

            # Stable bytes of snapshot, validation and candidate must match manifests.
            snapshot_scan, _ = _scan(snapshot_dir)
            validation_scan, _ = _scan(validation_dir)
            candidate_scan, _ = _scan(candidate_dir)
            if record_digest(snapshot_scan) != snapshot_digest:
                raise SupervisedRefused("snapshot drifted after copy")
            if record_digest(validation_scan) != validation_digest:
                raise SupervisedRefused("validation drifted after copy")
            if record_digest(candidate_scan) != candidate_digest:
                raise SupervisedRefused("candidate drifted after verification")
            if snapshot_digest != validation_digest:
                raise SupervisedRefused("snapshot and validation differ")

            # Credential-free, network-denied validation of the validation copy.
            if checker.is_symlink() or checker.read_bytes() != CHECK_SOURCE:
                raise SupervisedRefused("trusted checker changed before validation")
            final = _run_checker(checker, validation_dir)
            if final.get("unavailable") or final["exit_code"] != 0:
                raise SupervisedRefused(f"validation checker failed: {final.get('unavailable') or final['exit_code']}")
            for directory, expected_digest in (
                (snapshot_dir, snapshot_digest), (validation_dir, validation_digest),
                (candidate_dir, candidate_digest),
            ):
                if record_digest(_scan(directory)[0]) != expected_digest:
                    raise SupervisedRefused("candidate or validation snapshot changed during validation")
            if _check_original(original, inventory):
                raise SupervisedRefused("original changed during validation")
            if checker.is_symlink() or checker.read_bytes() != CHECK_SOURCE:
                raise SupervisedRefused("trusted checker changed during validation")

            result["status"] = "supervised_pilot_passed"
            result["snapshot_digest"] = snapshot_digest
            result["validation_digest"] = validation_digest
            result["candidate_manifest_digest"] = candidate_digest
            result["initial_candidate_manifest_digest"] = initial_digest
            result["final_event_type"] = last_event.get("type")
            result["native_exit_code"] = outcome.get("exit_code")
            result["baseline_checker"] = {
                "command_digest": baseline["command_digest"],
                "exit_code": baseline["exit_code"],
                "stderr_digest": baseline.get("stderr_digest"),
            }
            result["final_checker"] = {
                "command_digest": final["command_digest"],
                "exit_code": final["exit_code"],
                "stdout_digest": final.get("stdout_digest"),
                "stderr_digest": final.get("stderr_digest"),
            }
            result["result_path"] = str(output / "result.json")
            result["baseline_checker_ok"] = True
            result["final_checker_ok"] = True

        finally:
            if outcome is None:
                outcome = _stop_group(process, deadline, grace_seconds, force=True)
            if outcome is not None:
                prior_cleanup = result.get("cleanup")
                if prior_cleanup is None:
                    result["cleanup"] = outcome
                    result["termination"] = outcome.get("cleanup")
                    result["exit_code"] = outcome.get("exit_code")
                _close_streams(process)
            result.setdefault("native_ended_at", _utcnow())
            result.setdefault("native_elapsed_seconds", round(time.monotonic() - start_time, 3))
            partial = getattr(process, "_pilot_capture", (b"", b""))
            for name, data in zip(("stdout", "stderr"), partial, strict=True):
                path = captures_dir / f"{name}.bin"
                if not path.exists():
                    _write_private(path, bytes(data))
                result.setdefault(f"{name}_path", str(path))
                result.setdefault(f"{name}_bytes", len(data))
                result.setdefault(f"{name}_digest", _sha256_data(bytes(data)))

        persist()
        return result

    except SupervisedRefused as error:
        failures.append(str(error))
        if owned:
            result["status"] = "supervised_pilot_failed"
        else:
            result["status"] = "refused"
        persist()
        return result
    except KeyboardInterrupt:
        failures.append("interrupted: KeyboardInterrupt")
        result["status"] = "supervised_pilot_interrupted"
        persist()
        return result
    except BaseException as error:
        failures.append(f"{type(error).__name__}: {error}")
        if owned:
            result["status"] = "supervised_pilot_failed"
        else:
            result["status"] = "refused"
        persist()
        return result
