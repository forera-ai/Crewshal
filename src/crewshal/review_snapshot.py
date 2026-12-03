"""Passive committed-range snapshot for Crewshal review intake.

Read-only inspection of two full 40-hex commits in a local repository.
Never materializes anything into the repository, never checks out, and
never runs hooks, filters, or repository code. Standard library only.
"""

from __future__ import annotations

import hashlib
import os
import re
import selectors
import signal
import subprocess
import time
import unicodedata
from pathlib import Path, PurePosixPath
from typing import TypedDict

MAX_ENTRIES = 2000
MAX_SOURCE_BYTES = 64 * 1024 * 1024
MAX_FILE_BYTES = 16 * 1024 * 1024
MAX_DIFF_BYTES = 262144
MAX_METADATA_BYTES = 2 * 1024 * 1024
GIT_TIMEOUT_SECONDS = 120
FULL_HEX = re.compile(r"^[0-9a-f]{40}$")
SECRET_BASENAMES = {
    ".env",
    ".envrc",
    ".npmrc",
    ".netrc",
    "id_rsa",
    "id_ed25519",
    "id_rsa.pub",
    "id_ed25519.pub",
}
SECRET_SUFFIXES = (".pem", ".key", ".p12", ".pfx", ".jks", ".kdbx")
ALLOWED_MODES = {"100644", "100755"}
EXCLUDED_PARTS = {
    ".git", ".venv", "venv", "node_modules", "dist", "build", "__pycache__",
    ".mypy_cache", ".ruff_cache", ".crewshal", "artifacts", ".ssh", ".aws",
    ".secrets", "secrets",
}


class SnapshotData(TypedDict):
    repository: str
    base: str
    head: str
    before: dict[str, tuple[bytes | None, str | None]]
    after: dict[str, tuple[bytes | None, str | None]]
    changed_paths: list[str]
    diff: bytes
    files: dict[str, tuple[bytes, str]]
    base_files: dict[str, tuple[bytes, str]]


class SnapshotError(ValueError):
    """Raised for any refusal or validation failure."""


def _env() -> dict[str, str]:
    env: dict[str, str] = {}
    for key in ("PATH", "HOME", "LANG"):
        value = os.environ.get(key)
        if value is not None:
            env[key] = value
    env["GIT_CONFIG_NOSYSTEM"] = "1"
    env["GIT_CONFIG_GLOBAL"] = "/dev/null"
    env["GIT_TERMINAL_PROMPT"] = "0"
    env["GIT_NO_LAZY_FETCH"] = "1"
    env["GIT_OPTIONAL_LOCKS"] = "0"
    return env


def _run(
    repo: Path,
    args: list[str],
    *,
    limit: int = MAX_METADATA_BYTES,
    deadline: float | None = None,
) -> bytes:
    cmd = [
        "git",
        "--no-pager",
        "--no-replace-objects",
        "-c",
        "core.hooksPath=/dev/null",
        "-c",
        "core.fsmonitor=false",
        "-c",
        "diff.noprefix=false",
        "-c",
        "diff.mnemonicPrefix=false",
        "-c",
        "diff.renames=false",
        *args,
    ]
    ends = deadline if deadline is not None else time.monotonic() + GIT_TIMEOUT_SECONDS
    if time.monotonic() >= ends:
        raise SnapshotError("Git snapshot deadline exceeded")
    try:
        proc = subprocess.Popen(
            cmd,
            cwd=str(repo),
            env=_env(),
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            stdin=subprocess.DEVNULL,
            start_new_session=True,
        )
    except OSError as exc:
        raise SnapshotError(f"git invocation failed: {exc}") from exc
    output = bytearray()
    errors = bytearray()
    assert proc.stdout is not None and proc.stderr is not None
    try:
        with selectors.DefaultSelector() as selector:
            selector.register(proc.stdout, selectors.EVENT_READ, (output, limit))
            selector.register(proc.stderr, selectors.EVENT_READ, (errors, 65536))
            while selector.get_map():
                remaining = ends - time.monotonic()
                if remaining <= 0:
                    raise SnapshotError("Git snapshot deadline exceeded")
                for key, _ in selector.select(min(remaining, 0.1)):
                    buffer, ceiling = key.data
                    chunk = os.read(key.fd, min(65536, ceiling - len(buffer) + 1))
                    if not chunk:
                        selector.unregister(key.fileobj)
                        continue
                    buffer.extend(chunk)
                    if len(buffer) > ceiling:
                        raise SnapshotError("Git capture byte limit exceeded")
        remaining = ends - time.monotonic()
        if remaining <= 0:
            raise SnapshotError("Git snapshot deadline exceeded")
        proc.wait(timeout=remaining)
    except subprocess.TimeoutExpired as exc:
        raise SnapshotError("Git snapshot deadline exceeded") from exc
    finally:
        # A Git child can retain a capture pipe after the parent exits.
        # The group belongs exclusively to this invocation.
        try:
            os.killpg(proc.pid, signal.SIGKILL)
        except ProcessLookupError:
            pass
        proc.wait()
        proc.stdout.close()
        proc.stderr.close()
    if proc.returncode != 0:
        detail = bytes(errors).decode("utf-8", errors="replace").strip()
        raise SnapshotError(f"git {' '.join(args)} failed: {detail}")
    return bytes(output)


def _canonical_root(repository: Path, deadline: float) -> Path:
    repo = Path(repository)
    if not repo.is_dir() or repo.is_symlink():
        raise SnapshotError("repository is not a directory")
    if Path(os.path.abspath(repo)) != repo.resolve(strict=True):
        raise SnapshotError("repository aliases are refused")
    out = _run(repo, ["rev-parse", "--show-toplevel"], deadline=deadline)
    root = out.decode("utf-8", errors="strict").strip()
    if not root:
        raise SnapshotError("git rev-parse --show-toplevel returned empty")
    try:
        real = Path(root).resolve()
    except OSError as exc:
        raise SnapshotError(f"cannot resolve repository root: {exc}") from exc
    if not real.is_dir():
        raise SnapshotError("repository root is not a directory")
    if real != repo.resolve(strict=True):
        raise SnapshotError("repository must be its exact Git root")
    return real


def _git_dir(repo: Path, deadline: float) -> Path:
    out = _run(repo, ["rev-parse", "--absolute-git-dir"], deadline=deadline)
    value = out.decode("utf-8", errors="strict").strip()
    path = Path(value)
    if not path.is_absolute():
        path = repo / path
    return path.resolve()


def _identity(root: Path, git_dir: Path) -> str:
    st = root.stat()
    git_st = git_dir.stat()
    parts = [str(root), str(git_dir), str(st.st_dev), str(st.st_ino),
             str(git_st.st_dev), str(git_st.st_ino)]
    return hashlib.sha256("\0".join(parts).encode("utf-8")).hexdigest()


def _validate_full_commit(value: str, label: str) -> str:
    if not isinstance(value, str) or not FULL_HEX.fullmatch(value):
        raise SnapshotError(
            f"{label} must be a full 40-hex commit id; expressions, options, and abbreviations are refused"
        )
    return value


def _resolve_commit(root: Path, value: str, label: str, deadline: float) -> str:
    commit = _validate_full_commit(value, label)
    out = _run(root, ["rev-parse", f"{commit}^{{commit}}"], deadline=deadline)
    resolved = out.decode("utf-8", errors="strict").strip()
    if resolved != commit:
        raise SnapshotError(f"{label} {commit} does not resolve to an exact commit")
    return commit


def _validate_path(path: object, label: str) -> str:
    if not isinstance(path, str) or not path:
        raise SnapshotError(f"{label} must be a non-empty relative POSIX path")
    if "\\" in path or any(ord(char) < 32 or ord(char) == 127 for char in path):
        raise SnapshotError(f"{label} contains forbidden characters")
    p = PurePosixPath(path)
    if p.is_absolute() or p.drive != "":
        raise SnapshotError(f"{label} must be a relative POSIX path")
    parts = p.parts
    if any(part in ("", ".") for part in parts) or ".." in parts:
        raise SnapshotError(f"{label} contains traversal or empty components")
    normalized = str(p)
    if normalized != path:
        raise SnapshotError(f"{label} must be a canonical POSIX path")
    if normalized == "." or normalized.endswith("/"):
        raise SnapshotError(f"{label} is not a file path")
    return normalized


def _is_excluded_path(path: str) -> bool:
    parts = path.casefold().split("/")
    if any(part in EXCLUDED_PARTS for part in parts):
        return True
    name = parts[-1]
    if name in SECRET_BASENAMES or name.startswith(".env."):
        return True
    if any(name.lower().endswith(suffix) for suffix in SECRET_SUFFIXES):
        return True
    return False


def _validate_allowed_paths(values: object) -> list[str]:
    if not isinstance(values, list) or not values:
        raise SnapshotError("allowed_paths must be a non-empty list of relative POSIX paths")
    result: list[str] = []
    for item in values:
        normalized = _validate_path(item, "allowed_paths entry")
        if _is_excluded_path(normalized):
            raise SnapshotError(f"allowed_paths entry is an excluded path: {normalized}")
        result.append(normalized)
    if len(set(result)) != len(result):
        raise SnapshotError("allowed_paths contains duplicates")
    return result


def _tree_index(root: Path, commit: str, deadline: float) -> dict[str, tuple[str, str, int]]:
    out = _run(root, ["ls-tree", "-rlz", "--full-tree", commit], deadline=deadline)
    index: dict[str, tuple[str, str, int]] = {}
    aliases: dict[str, str] = {}
    total = 0
    for record in out.split(b"\0"):
        if not record:
            continue
        parts = record.split(b"\t", 1)
        if len(parts) != 2:
            raise SnapshotError("malformed ls-tree record")
        meta = parts[0].split()
        if len(meta) != 4:
            raise SnapshotError("malformed ls-tree meta")
        mode_s = meta[0].decode("ascii", errors="strict")
        type_s = meta[1].decode("ascii", errors="strict")
        sha = meta[2].decode("ascii", errors="strict")
        path = parts[1].decode("utf-8", errors="strict")
        if type_s != "blob":
            raise SnapshotError(f"unsupported entry type for {path}: {type_s}")
        if mode_s not in ALLOWED_MODES:
            raise SnapshotError(f"unsupported blob mode {mode_s} for {path}")
        _validate_path(path, f"tree path {path}")
        if _is_excluded_path(path):
            raise SnapshotError(f"snapshot contains an excluded path: {path}")
        for end in range(1, len(path.split("/")) + 1):
            prefix = "/".join(path.split("/")[:end])
            key = unicodedata.normalize("NFD", prefix).casefold()
            if key in aliases and aliases[key] != prefix:
                raise SnapshotError("snapshot contains filesystem path aliases")
            aliases[key] = prefix
        size = int(meta[3])
        total += size
        if size > MAX_FILE_BYTES or total > MAX_SOURCE_BYTES:
            raise SnapshotError("snapshot source byte limit exceeded")
        if len(index) >= MAX_ENTRIES:
            raise SnapshotError(f"tree exceeds {MAX_ENTRIES} entries")
        index[path] = (sha, mode_s, size)
    return index


def _read_blob(root: Path, sha: str, size: int, deadline: float) -> bytes:
    out = _run(root, ["cat-file", "blob", sha], limit=size, deadline=deadline)
    blob = b"blob " + str(len(out)).encode("ascii") + b"\x00" + out
    if len(out) != size or hashlib.sha1(blob).hexdigest() != sha:
        raise SnapshotError("Git blob changed during snapshot capture")
    return out


def read_range(
    repository: Path,
    base: str,
    head: str,
    allowed_paths: list[str],
    dirty_policy: str,
) -> SnapshotData:
    """Capture full trees; before and after project only the changed paths."""
    if dirty_policy != "exclude":
        raise SnapshotError("dirty_policy must be 'exclude'")
    deadline = time.monotonic() + GIT_TIMEOUT_SECONDS
    root = _canonical_root(Path(repository), deadline)
    git_dir = _git_dir(root, deadline)
    identity = _identity(root, git_dir)
    commit_base = _resolve_commit(root, base, "base", deadline)
    commit_head = _resolve_commit(root, head, "head", deadline)
    allowed = _validate_allowed_paths(allowed_paths)

    before_tree = _tree_index(root, commit_base, deadline)
    after_tree = _tree_index(root, commit_head, deadline)

    all_paths = sorted(set(before_tree) | set(after_tree))
    changed: list[str] = []
    for path in all_paths:
        b = before_tree.get(path)
        a = after_tree.get(path)
        if (b[0] if b else None, b[1] if b else None) != (a[0] if a else None, a[1] if a else None):
            changed.append(path)
    if not changed:
        raise SnapshotError("no changed paths between base and head")

    for path in changed:
        if _is_excluded_path(path):
            raise SnapshotError(f"changed excluded path refused: {path}")
        if path not in allowed:
            raise SnapshotError(f"changed path is not explicitly allowed: {path}")

    cache: dict[str, bytes] = {}

    def contents(tree: dict[str, tuple[str, str, int]]) -> dict[str, tuple[bytes, str]]:
        files: dict[str, tuple[bytes, str]] = {}
        for path, (sha, mode, size) in tree.items():
            if sha not in cache:
                cache[sha] = _read_blob(root, sha, size, deadline)
            files[path] = (cache[sha], mode)
        return files

    base_files = contents(before_tree)
    files = contents(after_tree)
    before: dict[str, tuple[bytes | None, str | None]] = {}
    after: dict[str, tuple[bytes | None, str | None]] = {}
    for path in changed:
        before[path] = base_files.get(path, (None, None))
        after[path] = files.get(path, (None, None))

    diff_out = _run(
        root,
        [
            "diff",
            "--binary",
            "--no-ext-diff",
            "--no-textconv",
            "--no-color",
            "--no-relative",
            "--src-prefix=a/",
            "--dst-prefix=b/",
            "--unified=3",
            "--inter-hunk-context=0",
            "--diff-algorithm=myers",
            "--indent-heuristic",
            "-O/dev/null",
            commit_base,
            commit_head,
            "--",
        ],
        limit=MAX_DIFF_BYTES,
        deadline=deadline,
    )
    if _identity(root, _git_dir(root, deadline)) != identity:
        raise SnapshotError("repository identity changed during capture")

    return {
        "repository": identity,
        "base": commit_base,
        "head": commit_head,
        "before": before,
        "after": after,
        "changed_paths": changed,
        "diff": diff_out,
        "files": files,
        "base_files": base_files,
    }
