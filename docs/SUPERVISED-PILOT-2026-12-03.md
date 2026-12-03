# Supervised native pilot

Date: 2026-12-03. Package checkpoint: `0.29.0`.
Base revision: `b36e7549b8bcbec56331e2f6aa98f6fda83c0c7e`. Branch: `codex/phase1-architecture`.
The checkout started clean. Codex owns authority, documentation, versions, independent review, live submission, and publication.
Hermes prepared the runner candidate. Codex integrated the CLI, independent tests, and review repairs.

## Authority and fixed scope

The owner requested a feature freeze and a runnable current product.
The owner explicitly selected: "Allow this supervised pilot and its subscription use".
[ADR 0012](decisions/0012-supervised-native-pilot.md) records the disclosed scope and policy exception.
The exception permits one supervised native Codex submission before full platform qualification.
It does not amend frozen evaluation inputs or grant general repository execution authority.

The pilot uses this existing literal requirement:

> Replace README.md content with exactly phase-2d-after followed by one newline. Change no other path.

The source original and candidate are disposable. The runner must preserve the original and retain private evidence after failure.
Success means only that the admitted pilot's observed checks passed. It is not a full coordinator verdict or platform qualification.
The native sandbox does not establish complete credential containment or descendant ownership.
Process-group cleanup does not establish complete descendant ownership. Subscription use and billing remain unknown unless actual evidence observes them.

## Operator command

Use the existing macOS checkout, its installed dependencies, the installed Codex CLI, and an existing ChatGPT CLI login.
Choose a new output directory. Do not retry a failed or interrupted run automatically.

```bash
rtk proxy .venv/bin/crewshal run --supervised-pilot --accept-subscription-usage --output /tmp/crewshal-supervised-pilot
```

Read `result.json` and the private captures before another decision. A failure remains a failed observation.
Do not copy raw authentication data or private captures into Git.

## Required acceptance

- Require both owner acknowledgements before any native submission.
- Require the expected baseline byte-check failure before the agent starts.
- Require normal process exit and a successful native terminal event.
- Require the exact final README bytes and the admitted inventory, without symlink or mode drift.
- Require separate frozen and validation copies. Deny network and remove provider credentials during the trusted validation command.
- Require an unchanged original, frozen candidate, and validation copy after their relevant checks.
- Refuse existing output directories. Preserve durable launch intent and a failed or interrupted terminal report.
- Enforce a 120-second deadline, bounded captured streams, finite cleanup, and no automatic retry.
- Keep qualified execution and full coordinator-verdict claims false.

## Verification record

The functional README task passed through the actual native runner. The independent evidence below does not establish full native conformance.
The preflight observed Codex `0.167.0` and native status `Logged in using ChatGPT`.
The bundled model catalog includes `gpt-6.1-sol` with low reasoning support. That catalog does not prove account availability.
The planned configuration overrides passed a local bundled-catalog command using a fresh credential-free Codex home, without inference.
The public CLI at the base exposed only `init`, `show`, and `validate`; a proposed `run` invocation returned exit `2`.

Hermes readiness returned exit `0`; its gateway reported `running=false` before source dispatch.
The complete AGENTS, RTK, and four required skill bodies matched the actual saved session evidence.
The worker's own graph coverage used generation `2026-12-03T00:27:28Z`, with matching metadata for six selected source paths.
Its own synthetic Jev call reported probability 0.93, confidence 0.86, cost USD 0, and latency 219 milliseconds.
Actual billing remains unknown. Coverage remains best effort.

The supervisor's trusted chat metadata identified `gpt-6.1-sol`.
The local worker used `unsloth/Inkling-2-Mini-GGUF` through the existing authenticated loopback route.
Observed server arguments selected the matching `UD-Q8_K_XL` GGUF, four slots, and total context 358912.
The actual gateway context was 65536. The profile retained denied unattended approvals, denied worker publication, and no configured fallback.
Codex requested no server reload or profile change. Full server/profile immutability was not independently attested.
The model weight digest and complete hard worker-resource enforcement remain unknown.
The source route permits one implementation attempt and at most two targeted corrections. M2's consumed attempts remain unchanged.
An initial supervisor export request used unsupported `jsonl` format and failed. The supported JSON export succeeded.
The worker's first branch command used unsupported `git branch --show-current` in its tool environment. That command failed and remains recorded.
Codex stopped implementation attempt 1 after repeated inspection produced no source change. The client returned `130`; gateway closure was verified.
Correction 1 initially failed before execution because its resume command changed the turn limit. That request returned `2` with zero reported tokens.
Codex resubmitted the same pending correction with the session's existing policy. This launch repair did not reset the source-attempt ledger.

Correction 1 produced a partial module. Codex stopped it near its budget boundary; the client returned `130`, and gateway closure was verified.
Independent review found incorrect pipe reads, delayed or missing failure cleanup, refusal-side writes, and absent validation isolation.
Correction 2 generated a replacement draft. Hermes refused its full-file overwrite because the session lacked a complete current file view.
Codex stopped that turn at its budget boundary; the client returned `130`, and gateway closure was verified.
Codex preserved both drafts, read the complete current file, compared its bytes, and integrated the proposal with targeted review repairs.
Codex completed the separate CLI and independent tests. No further source worker was dispatched; both corrections remain consumed.

## Independent source and package checks

| Check | Observed result |
| --- | --- |
| Runner tests | 16 methods passed with real local fixture children and no model requests. |
| Qualification compatibility | All 27 unchanged native-contract tests passed. |
| Combined source command | 43 tests passed under network denial in 3.884 seconds; exit `0`, without skips or expected failures. |
| Existing saved offline guide | All 216 occurrences passed in 17.946 seconds, with all five success lines and unchanged Git state. |
| Ruff | Runner, CLI, package version file, and new tests passed; exit `0`. |
| mypy | All 49 production Python files passed; exit `0`. |
| Current editable installation | Network-denied offline installation updated the checkout environment from metadata version `0.27.1` to `0.29.0`; exit `0`. |
| Final wheel and fresh installation | Network-denied offline build and package-manager installation passed; all 50 packaged source files and README metadata matched byte for byte. |
| Installed package checks | Version and import paths matched the fresh target. All 43 tests passed in 3.984 seconds without model requests; exit `0`. |

The first integrated Ruff check found one unused local variable. Codex removed it; subsequent Ruff checks passed.
The package manager fell back from hard links to copies across filesystems. It reported successful installation; no dependency requirement changed.
The original build dependency pin remains `setuptools==80.9.0`; the previously verified local wheel supplied it without another download.
Final wheel SHA-256: `27b4747002268781d18d9967f8b1b83b12a1cd23f72419e9b8858feba84b9ca3`.
Bound README SHA-256: `d1cc813ba2b0835a7ad8d1a80d53d6807e8be4f93798dd345fcb0b7b45630caa`.
The build used CPython 3.12.16 on macOS 27.3 arm64. Packaging the existing C helper executed no compilation or Linux operation.
The source milestone adds only the supervised runner and CLI path. Qualified runtime and qualification implementations remain byte-identical to the base.

Reviewed and executed source identities:

- `src/crewshal/supervised.py`: `888f134f958a8999134bdb8c174d0291d2ee34b3962cc22cb57f2fd40a331aeb`.
- `src/crewshal/cli.py`: `f58cc0d566e10b399b94b145eaf57f305287c4160e9de2ab7edb891994220e1f`.
- `tests/acceptance/test_supervised.py`: `1f2bd95ae13f2fda672280c6be17dec296792d2162c7622cc34245a897b00285`.
- Preserved first worker draft: `a2b0c4296844f8ae88b7b0e4dc2cc03a01b338724ec79fc817e88d4a16dcacf5`.
- Preserved replacement proposal: `06b0dcbe24cade2a6490945ef18452094f846375215ab67c3ed3681b5285d4bf`.

## Native startup failure and configuration repair

Two native wrapper invocations occurred. The first stopped during configuration loading, before any native agent-turn event appeared.
It returned `1` after 0.016 native seconds, with zero stdout bytes and 217 stderr bytes. The disposable candidate retained its initial bytes.
The diagnostic included: ``model_providers contains reserved built-in provider IDs: `openai`.``
The retained raw capture preserves the complete diagnostic.
The report remains `supervised_pilot_failed`; no result or attempt was overwritten, and the runner performed no automatic retry.
Billing remains unknown. No empty stream or startup refusal becomes a successful live test.

The initial bundled-catalog command did not exercise the native configuration loader. Its earlier exit `0` was insufficient startup evidence.
Codex reproduced the rejection through `codex debug prompt-input`, with fresh credential-free homes and network denied.
The invalid configuration returned `1`. The repaired actual configuration returned `0` and rendered context without inference.
The repaired profile uses the nonreserved ID `crewshal_openai`, native OpenAI authentication, forced ChatGPT login, and zero retry settings.
It exports no credential, sets no custom endpoint, and supplies no new provider adapter or gateway.
The [official configuration reference](https://learn.chatgpt.com/docs/config-file/config-reference) describes reserved provider IDs, native authentication, and retry settings.

Reproduce the repaired loader check without inference:

```bash
rtk proxy .venv/bin/python -B - <<'PY'
import os
from pathlib import Path
import subprocess
import tempfile
from crewshal.supervised import CONFIG_OVERRIDES
with tempfile.TemporaryDirectory(prefix="crewshal-loader-") as name:
    home = Path(name).resolve()
    argv = ["rtk", "proxy", "/usr/bin/sandbox-exec", "-p",
            "(version 1)(allow default)(deny network*)", "codex", "debug", "prompt-input"]
    for value in CONFIG_OVERRIDES:
        argv.extend(["-c", value])
    result = subprocess.run(argv, cwd=home, env={"PATH": os.environ["PATH"],
                            "HOME": str(home), "CODEX_HOME": str(home)},
                            capture_output=True, timeout=15, check=True)
    assert result.stdout and not result.stderr
    print("PASS: native configuration loads without credentials or network access.")
PY
```

## Actual admitted agent task

After the configuration repair, the supervisor continued the same admitted single-task pilot in a new private directory.
The record distinguishes both wrapper invocations from the one observed native agent turn. It does not reset or discard the startup failure.
The actual turn ran on December 3, 2026, from 02:18:26 to 02:18:36 in Europe/Vienna.
Codex `0.167.0` exited `0` after 10.098 native seconds; the complete wrapper finished in 10.326 seconds.
The actual stream contained one `thread.started`, one `turn.started`, and one final `turn.completed`.
The trusted baseline check returned `1` with the expected mismatch. Final credential-free, network-denied validation returned `0`.
Independent readback verified all three final copies, their exact README bytes and inventories, the original markers, private modes, and capture hashes.
It also verified bound argv, unchanged public checkout bytes, and absence of the observed native PID after collection.
No additional live agent task followed. Raw evidence remains private outside Git.

| Evidence | SHA-256 |
| --- | --- |
| Launch intent | `f20bc9cd0564183aad1321ffd5f87cbf1fb5542410b59790a889e140b128316c` |
| Terminal report | `2e97b2ea4e0edf0c3a69bb427dd60c788864f5e4191e41a19a6973fd385312d3` |
| Native stdout, 2188 bytes | `632296a980dcc91118682cd07ee315aaa5a17c8bea13d4f67a03e83b532dbf27` |
| Native stderr, 29 bytes | `3e75d28a6681c31400a3f0fcb564c7613fd42796fb83294e4d53fea86bcbd401` |
| Final candidate manifest | `3a370ac1d0deeba86dbb9eebc32460642cf5b9ae4c79fff6567d9214cd87c055` |

Native-reported usage was 57871 input tokens, including 38272 cached input tokens, and 170 output tokens.
These are native reports. Actual billing, subscription quota accounting, resolved provider/model identity, and complete descendant ownership remain unknown.
The frozen content digest remains `4bd188deb0089a79d018ed13b2fd2467927a53efc4d3d4e323f8cf43bdc892c0`.

## Observed instruction limitations

The native stream showed a read of the host RTK instructions through an unprefixed `cat` command.
The following README edit used `rtk proxy python3` and returned `0`. The coordinator independently checked its result.
The commands used a login shell. Global instruction effects remained visible despite the requested configuration overrides.
Native RTK shell conformance therefore did not pass. Complete instruction isolation was not established.
These observations do not invalidate the measured README bytes, but they prevent broader conformance claims.
Keep the twenty-case qualification, qualified execution path, and full coordinator-verdict gates closed.

## Publication review

Codex reviewed the complete thirteen-file candidate and reported `NO FINDINGS` within the admitted functional pilot scope.
That verdict does not convert the recorded native RTK failure or unknown isolation controls into passing evidence.
Publication checks passed exact scope, a synchronized minor version step, preserved dated history, unchanged qualified source, and nine local links.
The saved credential-free loader block also passed syntax inspection and actual execution without inference.
Its SHA-256 is `9ab6776f19eea397036461bfbe721d7415c21241d6ec318737f9d26bab5920f5`.
Final graph coverage checked 63 evidence paths at generation `2026-12-03T01:08:37Z`.
Source metadata matched. Two changed documentary paths required direct readback, which Codex completed.
The existing C parser gaps at lines 75, 77, and 89 received targeted source readback.
Package verification used unchanged C bytes only. No C compilation or Linux behavior claim follows.
Coverage remains best effort. The feature freeze continues after this checkpoint's publication.

## Continuation under feature freeze

Use this prompt after publication:

> Use `$crewshal` with verified Sol 6.1 in `/Volumes/X10Pro/Crewshal`.
> Keep product features frozen. Read the current handoff and this supervised pilot record first.
> Inspect the recorded live result before proposing another submission. Do not infer success from a model statement.
> Repair only a demonstrated runner defect. Preserve failed attempts, raw evidence, unknown usage, and the qualified execution gates.
> Obtain a new operational decision before another automated live submission. Do not reopen Linux or comparative evaluation.

Supply these exact files:

- `AGENTS.md`, `docs/HANDOFF.md`, `docs/DEVELOPMENT-PLAN.md`, and `docs/ARCHITECTURE.md`.
- This record and `docs/decisions/0012-supervised-native-pilot.md`.
- `docs/MACOS-M2-VERIFICATION-2026-12-01.md` and `docs/MACOS-LIVE-TEST.md`.
- `src/crewshal/supervised.py`, `src/crewshal/cli.py`, `src/crewshal/candidate.py`, and `src/crewshal/runtime_batch.py`.
- `tests/acceptance/test_supervised.py`.
- `/Users/hamedprooshani/.codex/skills/crewshal/SKILL.md` and `/Users/hamedprooshani/.agents/skills/codebase-memory/SKILL.md`.
- `/Users/hamedprooshani/.codex/skills/caveman/SKILL.md`, `/Users/hamedprooshani/.codex/skills/jev/SKILL.md`, and `/Users/hamedprooshani/.codex/RTK.md`.

Linux tests remain deferred. All 23 frozen artifacts, 192 planned development rows, 576 unexposed sealed rows, charges, and unknown outcomes remain unchanged.
