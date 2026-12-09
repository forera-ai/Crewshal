"""Trusted R4 regression check for LF boundaries in review diffs."""

from pathlib import Path
import sys
import tempfile
from types import SimpleNamespace


def main(root: Path) -> int:
    sys.path.insert(0, str(root / "src"))
    from crewshal.candidate import _scan
    from crewshal.contracts import Binding
    from crewshal.model import digest
    from crewshal.review import ReviewBaseline, _review_diff

    class FixtureStore:
        def __init__(self, path, baseline):
            self.directory = path
            self.baseline = baseline

        def get(self, kind, key, contract):
            assert kind == "review_baseline" and key == "fixture" and contract is ReviewBaseline
            return self.baseline, 1

        def _verify_artifact(self, fingerprint):
            assert digest((self.directory / "artifacts" / fingerprint).read_bytes()) == fingerprint

    header = "--- before/README.md\n+++ after/README.md\n@@ -1 +1 @@\n"
    marker = "\\ No newline at end of file\n"
    cases = [
        ("lf_terminated", b"before\n", b"after\n", header + "-before\n+after\n"),
        ("last_line_unterminated", b"before", b"after\n", header + "-before\n" + marker + "+after\n"),
        ("bare_cr", b"old\rcontent\n", b"new\rcontent\n", header + "-old\rcontent\n+new\rcontent\n"),
        ("unicode_line_separator", "old\u2028content\n".encode(), "new\u2028content\n".encode(),
         header + "-old\u2028content\n+new\u2028content\n"),
    ]

    failed = []
    binding = Binding(**dict.fromkeys(("model", "task", "policy", "scope", "candidate"), "0" * 64))
    for name, old, new, expected in cases:
        with tempfile.TemporaryDirectory() as path:
            fixture = Path(path)
            candidate = fixture / "candidate"
            candidate.mkdir()
            (candidate / "README.md").write_bytes(old)
            initial, _ = _scan(candidate)
            artifacts = fixture / "artifacts"
            artifacts.mkdir()
            fingerprint = digest(old)
            (artifacts / fingerprint).write_bytes(old)
            baseline = ReviewBaseline(id="fixture", run_id="fixture", binding=binding,
                                      chunks={"README.md": [fingerprint]})
            (candidate / "README.md").write_bytes(new)
            frozen, _ = _scan(candidate)
            collection = SimpleNamespace(run_id="fixture", launch_binding=binding,
                                         initial=initial, frozen=frozen)
            if _review_diff(FixtureStore(fixture, baseline), collection, candidate) == expected:
                print(f"PASS {name}")
            else:
                print(f"FAIL {name}")
                failed.append(name)
    return int(bool(failed))


if __name__ == "__main__":
    raise SystemExit(main(Path(sys.argv[1]).resolve(strict=True)))
