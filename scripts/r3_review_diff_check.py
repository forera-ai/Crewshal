"""Proposed single-process R3 check; all runtime effects are synthetic fixtures."""

from datetime import datetime, timezone
import json
from pathlib import Path
import sys
import time


def main(root: Path) -> int:
    sys.path.insert(0, str(root))
    sys.path.insert(0, str(root / "src"))

    from tests.acceptance.test_phase_2e import Phase2E
    from crewshal.review import _review_diff
    from crewshal.runtime import ProcessObservation

    header = "--- before/README.md\n+++ after/README.md\n@@ -1 +1 @@\n"
    marker = "\\ No newline at end of file\n"
    cases = [
        ("both_terminated", b"before\n", b"after\n", header + "-before\n+after\n"),
        ("old_unterminated", b"before", b"after\n", header + "-before\n" + marker + "+after\n"),
        ("new_unterminated", b"before\n", b"after", header + "-before\n+after\n" + marker),
        ("both_unterminated", b"before", b"after", header + "-before\n" + marker + "+after\n" + marker),
    ]
    failures = []
    for name, before, after, expected in cases:
        fixture = Phase2E()
        fixture.setUp()
        original_identity = fixture.identity_for

        def fixture_identity(runtime, provider=None):
            return original_identity(runtime, provider="fixture")

        def external_fixture(argv, candidate_root, data=None):
            """Simulate only the external boundary, without creating an OS process.

            Nested process observations are synthetic fixture inputs.
            They are not actual coding-runtime or qualification evidence.
            """
            request = json.loads(data)
            assert request["execution_allowed"] is False
            assert request["requirement"] == "Change README only."
            assert request["identity"]["runtime"] == "codex"
            assert argv[-3:] == ["codex", "implementation", "pass"]
            started = datetime.now(timezone.utc)
            clock = time.monotonic()
            (candidate_root / "README.md").write_bytes(after)
            events = [
                {"type": "thread.started", "thread_id": "in-process-test-fixture"},
                {"type": "turn.started"},
                {"type": "item.completed", "item": {
                    "id": "fixture", "type": "agent_message", "text": "Deterministic fixture."}},
                {"type": "turn.completed", "usage": {"input_tokens": 3, "output_tokens": 2}},
            ]
            stdout = "".join(json.dumps(event) + "\n" for event in events).encode()
            observation = ProcessObservation(
                started=started, ended=datetime.now(timezone.utc),
                elapsed_seconds=time.monotonic() - clock, exit_code=0,
                stdout_complete=True, stderr_complete=True, tree_stopped=True,
            )
            return 0, observation, stdout, b""

        fixture.identity_for = fixture_identity
        fixture.external = external_fixture
        try:
            (fixture.original / "README.md").write_bytes(before)
            fixture.begin()
            collection = fixture.collect()
            assert collection.outcome.status == "completed", "Synthetic fixture collection failed."
            actual = _review_diff(fixture.store, collection, fixture.frozen)
            if actual != expected:
                failures.append(name)
                print(f"FAIL {name}: {actual!r}", flush=True)
            else:
                print(f"PASS {name}", flush=True)
        finally:
            fixture.doCleanups()
    if failures:
        return 1
    print("PASS: all four review-diff newline cases.", flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main(Path(sys.argv[1]).resolve(strict=True)))
