# macOS offline software test

Date: 2026-12-01. Current package checkpoint: `0.27.37`. Original verified checkpoint: `0.27.36`.

This test checks existing portable software on the local macOS checkout.
It uses the nine modules selected by the [November 29 audit](CREWSHAL-PRODUCT-GOAL-AUDIT-2026-11-29.md).
It adds no product behavior, dependency, execution adapter, or evaluation observation.

## What this test checks

| Check | Required result |
| --- | --- |
| Environment | macOS, Python 3.12, Pydantic 2.12.5, and matching declared and imported local package versions. |
| Discovery | Existing fixtures pass discovery, confirmation, invalidation, CLI, and repository-preservation checks. |
| State and evidence | Existing fixtures pass persistence, recovery, stale evidence, and forged evidence checks. |
| Coordinator workflow | Existing fixtures pass candidate, validation, review, role reversal, conflict, and remediation checks. |
| Public evaluation records | Existing fixtures pass package and local declaration checks without performing evaluation. |
| Selected suite | Exactly 216 test occurrences pass, with no failures, errors, skips, expected failures, or unexpected successes. |
| Frozen package | The checker reports 23 artifacts, 768 planned units, the fixed digest, and both execution flags false. |
| Checkout | Git status and the tracked diff remain unchanged during this test. |

Runtime and validator fixtures are temporary Python programs. They do not launch Codex, Claude Code, or Hermes.
The test applies a network-denial policy to its Python process and descendants.
This policy does not qualify a coding-runtime sandbox or the full macOS execution platform.

## Prerequisites

Use the existing checkout at `/Volumes/X10Pro/Crewshal` and its existing `.venv`.
The test requires `rtk`, `/usr/bin/sandbox-exec`, Git, Python 3.12, and the already installed project dependencies.
It downloads and installs nothing. It creates no wheel and performs no fresh package installation.
If a prerequisite is missing, the test stops. Preserve the error and request an environment repair task.
Do not remove the network-denial policy or install dependencies to bypass a failure.

## Run the test

1. Open Terminal on this Mac.
2. Copy the complete block below, including both ending markers.
3. Paste the block into Terminal and press Return.
4. Wait for the process to finish. Do not edit the checkout during the test.

```bash
rtk proxy /bin/bash -euo pipefail <<'CREWSHAL_MACOS_TEST'
cd /Volumes/X10Pro/Crewshal
if [ ! -x .venv/bin/python ]; then
  echo 'BLOCKED: .venv/bin/python is missing or not executable.' >&2
  exit 1
fi
if [ ! -x /usr/bin/sandbox-exec ]; then
  echo 'BLOCKED: /usr/bin/sandbox-exec is unavailable.' >&2
  exit 1
fi
env -u PYTHONPATH -u PYTHONHOME PYTHONDONTWRITEBYTECODE=1 \
  /usr/bin/sandbox-exec -p '(version 1)(allow default)(deny network*)' \
  .venv/bin/python -B - <<'PY'
import json
from pathlib import Path
import subprocess
import sys
import tomllib
import unittest

root = Path.cwd().resolve()
if sys.platform != "darwin" or sys.version_info[:2] != (3, 12):
    raise SystemExit("BLOCKED: this recipe requires macOS and Python 3.12.")
try:
    import crewshal
    import pydantic
except ImportError as error:
    raise SystemExit(f"BLOCKED: an installed dependency is unavailable: {error}")
version = tomllib.loads((root / "pyproject.toml").read_text())["project"]["version"]
if crewshal.__version__ != version:
    raise SystemExit("BLOCKED: declared and imported local package versions must match.")
if Path(crewshal.__file__).resolve() != root / "src/crewshal/__init__.py":
    raise SystemExit("BLOCKED: Python imported Crewshal from another location.")
if pydantic.__version__ != "2.12.5":
    raise SystemExit("BLOCKED: Pydantic 2.12.5 is required.")

def checkout_state():
    return tuple(subprocess.run(
        ["git", *args], check=True, capture_output=True,
    ).stdout for args in (
        ["status", "--porcelain=v1", "--untracked-files=normal"],
        ["diff", "--no-ext-diff", "--no-textconv", "HEAD", "--"],
    ))

before = checkout_state()
print("PASS: environment and local package identity.", flush=True)
modules = [
    "tests.acceptance.test_phase_2a",
    "tests.acceptance.test_phase_2b",
    "tests.acceptance.test_phase_2d",
    "tests.acceptance.test_phase_2d_core",
    "tests.acceptance.test_phase_2d_dispatch",
    "tests.acceptance.test_phase_2e",
    "tests.acceptance.test_phase_3a",
    "tests.acceptance.test_phase_3a_freeze",
    "tests.acceptance.test_phase3b_development_ledger",
]
suite = unittest.defaultTestLoader.loadTestsFromNames(modules)
if suite.countTestCases() != 216:
    raise SystemExit("FAIL: the selected suite must contain exactly 216 tests.")
result = unittest.TextTestRunner(verbosity=1).run(suite)
if (result.testsRun != 216 or not result.wasSuccessful() or result.skipped
        or result.expectedFailures or result.unexpectedSuccesses):
    raise SystemExit("FAIL: all 216 tests must pass without skips or expected failures.")
print("PASS: 216 tests; zero failures, errors, skips, or expected failures.", flush=True)

checked = subprocess.run(
    [sys.executable, "-B", "scripts/check_phase_3a_freeze.py"],
    check=True, capture_output=True, text=True,
)
frozen = json.loads(checked.stdout)
expected = {
    "artifacts": 23,
    "planned_units": 768,
    "content_sha256": "4bd188deb0089a79d018ed13b2fd2467927a53efc4d3d4e323f8cf43bdc892c0",
    "status": "consistent-frozen-source-package",
    "execution_allowed": False,
    "phase_3b_execution_allowed": False,
}
if frozen != expected:
    print(checked.stdout, file=sys.stderr)
    raise SystemExit("FAIL: the frozen-package result differs from the required result.")
print("PASS: 23 frozen artifacts; 768 planned units; execution disabled.", flush=True)
if checkout_state() != before:
    raise SystemExit("FAIL: Git status or the tracked diff changed during the test.")
print("PASS: Git status and tracked diff unchanged.", flush=True)
print("PASS: macOS offline software test.", flush=True)
PY
CREWSHAL_MACOS_TEST
```

## Acceptance criteria

The test passes only when the command exits `0` and prints all five `PASS:` lines below.

```text
PASS: environment and local package identity.
PASS: 216 tests; zero failures, errors, skips, or expected failures.
PASS: 23 frozen artifacts; 768 planned units; execution disabled.
PASS: Git status and tracked diff unchanged.
PASS: macOS offline software test.
```

The standard unittest summary must also report `Ran 216 tests` and `OK` without a skip or expected-failure suffix.
The elapsed seconds and progress dots can vary. They do not change acceptance.
Test fixtures can print deliberate refusal messages. These are acceptable only when every required criterion above passes.

A `BLOCKED:` message means the environment does not meet the stated prerequisites.
A `FAIL:`, traceback, nonzero exit, interruption, or missing final `PASS:` line means the test did not pass.
Stop at that result. Preserve the complete Terminal output, failing test name, command, and revision.
Do not change expected counts, disable checks, or claim a partial run as passing.
Use `rtk proxy git rev-parse HEAD` to record the tested revision.

## Scope and deferred work

This test verifies selected existing software behavior in the source checkout.
It does not establish a fresh installed-wheel result, live runtime conformance, calibration, human quality grades, or product value.
It excludes all `tests.acceptance.test_phase_2c*` modules.
It excludes all `tests.acceptance.test_phase_2d_*` modules except `test_phase_2d_core` and `test_phase_2d_dispatch`.
Those exclusions remain deferred, not passing. The explicit `test_phase_2d` module remains included.
The exact nine-module list is authoritative. Do not replace it with broad unittest discovery.

Linux remains in final product scope. The owner's Linux deferral remains effective.
The B1 script, operational bindings, actual conformance, evaluation observations, and human grader identities remain unavailable.
Keep all 192 development rows planned and all 576 sealed rows unexposed.
Preserve frozen bytes, order, roles, thresholds, failures, charges, and scoring interpretation gaps.
Keep zero evaluation spending, zero subscription quota allowance, and zero paid-host allowance.
Qualification, calibration, sealed exposure, Phase 3C, merge, deployment, and release remain closed.
Apple, Hermes, native-build, and private-translator work remain parked.

## Preparation evidence

This dated section preserves the original `0.27.36` verification and its original block digest.
The current recipe removes only the hard-coded patch-version requirement. It still checks local import identity and synchronized versions.
Current-recipe verification is recorded separately below. The historical block digest does not identify the revised block.

The preparation started from clean revision `22bcccfe8cb3c5b66fc7f3a31dd302f05732d43b` on `codex/phase1-architecture`.
The owner requested a clear local macOS test with exact steps and acceptance criteria.
This is a test-guide milestone. It does not repeat completed product development or the three prepared procedures.
The exact saved block passed on macOS 27.3 arm64 with CPython 3.12.16 and Pydantic 2.12.5.
RTK was 1.2.0. Current local session metadata identified `gpt-6.1-sol`.
The block exited 0 in 19.101 seconds. Unittest reported 216 tests in 18.404 seconds and `OK`.
All five required `PASS:` lines appeared. No test failed, errored, skipped, or reported an expected failure or unexpected success.
The frozen checker returned the exact required result. Git status and the tracked diff remained unchanged during execution.
The tested working tree contained the synchronized version change and this guide, based on the initial revision above.
Later preparation changes add documentary results and publication records. They do not change the tested block or production behavior.

The reproduction command is the complete saved `bash` block in this file.
The preparation executed that block through `/bin/bash` and captured stdout, stderr, exit status, and elapsed time outside Git.
The code-block digest covers its UTF-8 bytes between the opening and closing Markdown fences, excluding their adjacent newlines.

| Captured item | SHA-256 |
| --- | --- |
| Saved test block | `ac8a397214ae1b939525d6ca8a68eff6a837a7224d99ff4f68f67b71be95569d` |
| stdout | `45e4c58ae12a36779af1622037a40121c99a6eaab0eab653e2af10ecb7e5fdf4` |
| stderr, including unittest summary | `cd6d167702f8a8842c034310b17c47299b6c1a820711df445b75833ba73bce2e` |

The mandatory companion skills resolved to these exact files:

- `/Users/hamedprooshani/.agents/skills/codebase-memory/SKILL.md`.
- `/Users/hamedprooshani/.codex/skills/caveman/SKILL.md`.
- `/Users/hamedprooshani/.codex/skills/jev/SKILL.md`.

Graph Verify used generation `2026-11-29T15:33:07Z` with matching pre-edit metadata for selected existing evidence paths.
Coverage is best effort. Exact source reads confirmed synthetic runtime fixtures and the existing module selection.
The fresh same-chat synthetic Jev check reported probability 0.03, confidence 0.94, cost USD 0, and latency 263 milliseconds.
Actual Jev billing remains unknown. This bounded governance check changes no evaluation allowance.
No source worker, live coding runtime, Linux operation, credential-store access, or sealed access ran.
Fresh wheel build, package installation, Ruff, and mypy were not run for this documentation and version-only change.
Publication checks passed the seven-file scope, synchronized single patch bump, unchanged historical suffixes, and 1,162 local links.
The saved block retained its verified digest and passed Bash and Python syntax checks.
`rtk proxy git diff --check` exited 0.
Codex reviewed the full publication diff and this complete guide with `production-code-review`: `NO FINDINGS`.
The review accepts the guide and its stated local evidence only. It grants no operational qualification or product decision.
The delivery commit binds the complete guide and publication records.

## Next session

Return to owner review after this guide's publication. No further source or operational milestone is admitted.
Use this initial prompt:

> Use `$crewshal`. Read the current handoff and the macOS test guide.
> Review the recorded local results and assess any concrete new portable requirement against existing contracts.
> Keep Linux deferred and all operational, evaluation, spending, custody, and release gates closed.
> Do not repeat this guide or the prepared procedures as another milestone.

Supply `AGENTS.md`, `docs/HANDOFF.md`, `docs/DEVELOPMENT-PLAN.md`, and `docs/MACOS-OFFLINE-TEST.md`.
Also supply `docs/ARCHITECTURE.md` and ADRs 0009 and 0010.
Load the global Crewshal skill, its three companion skills, and `/Users/hamedprooshani/.codex/RTK.md`.
The [owner-review prompt](PHASE-3B-PORTABLE-REPORTING-NEXT-SESSION-2026-11-29.md) retains the exact procedure and frozen-record inputs.

## Current recipe verification — 0.27.37

The saved revised block passed on the same macOS 27.3 arm64 host with CPython 3.12.16 and Pydantic 2.12.5.
It exited 0 in 18.788 seconds. Unittest reported 216 tests in 18.172 seconds and `OK`.
All five success lines appeared. No test failed, errored, skipped, or reported an expected failure or unexpected success.
The frozen checker returned the exact required result, and Git status and the tracked diff remained unchanged during execution.
This rerun verifies the changed version preflight. It is not another completed source milestone or native platform qualification.

| Captured item | SHA-256 |
| --- | --- |
| Current saved test block | `0aac6c51473f955f5ae8b3973a8f3e8eda18ad16a6543ce6263df76ecfa652f1` |
| Current stdout | `45e4c58ae12a36779af1622037a40121c99a6eaab0eab653e2af10ecb7e5fdf4` |
| Current stderr | `021098c8c72178c665b71084c3fd3d75419709eea4a29ad2da386dc77c936f3b` |

The owner's native macOS selection supersedes the earlier next-scope boundary in the historical section above.
Use the [native task and exact inputs](MACOS-LIVE-TEST.md#next-session-task-and-inputs) for the next implementation milestone.
