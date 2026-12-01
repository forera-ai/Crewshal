# M2 native qualification identity: blocked source handoff

Date: 2026-12-01. Package checkpoint: `0.27.38`. Crewshal skill: `1.0.0`.
Status: source dispatch blocked; M2 remains unimplemented.
Base revision: `c51ddc1df875e3a1f44b36a679bed686284fab18`.
Branch: `codex/phase1-architecture`. Initial dirty files: none.

## Decision and smallest gap

The requested milestone is M2 from [ADR 0011](decisions/0011-native-macos-execution.md).
Its source scope remains `src/crewshal/qualification.py` and new `tests/acceptance/test_macos_qualification.py` only.
The current records supply no accepted worker readiness evidence for this task.
This is an evidence gap, not a fresh finding that a local model or Hermes service failed.
No Hermes connection, configuration, model, or readiness probe ran during this session.

The [Crewshal skill](../skills/crewshal/SKILL.md) requires Hermes implementation and a reviewed read-only readiness task before source dispatch.
[ADR 0011](decisions/0011-native-macos-execution.md#decision-and-precedence) explicitly keeps Hermes readiness parked and retains the source-worker rule.
The pasted request also requires stopping dependent dispatch when worker readiness is unavailable.
Codex therefore prepared this bounded packet without restarting parked tooling or substituting another source worker.
This packet adds a reproducible current-gap check, a refusal matrix, and a caller boundary to the previous specification.

Resume requires accepted readiness evidence under applicable authority, or an explicit owner amendment to the implementation-worker rule.
Any readiness work must first have authority to leave the parked state.
Keep its scope limited to this two-file task. Do not restart the historical tooling continuation chain.
Do not ask again for the native macOS platform selection or routine M2 source permission.

## Source evidence and caller boundary

Graph project: `Volumes-X10Pro-Crewshal`. Evidence tier: Verify.
Coverage generation: `2026-12-01T19:13:18Z`, with matching generation metadata.
Selected existing paths had matching filesystem metadata and no recorded coverage gaps.
This signal remains best effort and does not prove complete coverage.
The new packet and proposed test module were absent during initial coverage inspection.
The packet receives direct review before publication. The test module remains absent and unimplemented.

Searches selected `QualificationIdentity`, `assess_qualification`, and `MANDATORY_CASES` in `src/crewshal/qualification.py`.
All three results fit one page. Exact snippets and a direct source read confirmed the current image requirement.
The identity already permits `image=None`; the assessor currently refuses it for every platform combination.
No field or schema change is necessary for the admitted rule.

`trace_path(function_name="assess_qualification", direction="both", depth=1, include_tests=true, limit=60)` returned one complete page.
It reported 24 callers and three callees. That result does not establish an exhaustive impact analysis.
Exact caller snippets establish these boundaries:

- `runtime.prepare_codex_request` retains a separate Linux/aarch64 platform restriction after assessment. M2 must not change that caller.
- `qualification_bundle.audit_bundle` assesses two distinct records independently and checks their bound artifacts. M2 must not change that auditor.
- Existing `test_phase_3a` coverage remains available through the selected portable suite.
- All `test_phase_2c*` modules remain excluded from execution under the current offline guide.

Relevant existing paths are `src/crewshal/qualification.py`, `src/crewshal/runtime.py`, `src/crewshal/qualification_bundle.py`, and `src/crewshal/contracts.py`.
Refresh graph evidence and coverage before any future source dispatch. Pass the refreshed evidence explicitly to the worker.

## Required portable acceptance matrix

Construct fresh synthetic fixtures within the new portable module. Never import Linux test modules or run platform probes.
Synthetic digests identify fixture data only. They must never appear as actual host or operational qualification evidence.

| Input or change | Required M2 outcome |
| --- | --- |
| Exact `host_os="macos"`, `architecture="arm64"`, `substrate="macos-seatbelt"`, and `image=None` | Return `qualified_for_later_authorization` only with every other required identity resolved and every mandatory case passed. |
| Same native tuple with a valid image digest | Preserve existing eligibility with complete matching inputs. Do not require a fabricated image. |
| Change each native tuple component separately, with `image=None` | Deny each near match, including another OS, architecture, substrate, and case variant. |
| Linux or unknown platform with `image=None` | Preserve denial. Do not add a general image exemption. |
| Complete matching Linux or unknown-platform fixture with an image | Preserve existing eligibility semantics. Do not add a platform allowlist. |
| Native identity with unresolved `substrate_version`, `runtime`, or `credential_design` | Deny each missing binding independently. |
| Missing or malformed required host, toolchain, configuration, grant, harness, or manifest binding | Preserve contract validation failures. Revalidate forged `model_construct` or `model_copy` inputs. |
| Missing qualification record | Preserve denial. |
| Change each identity field after recording qualification | Deny stale bindings, including changes between `image=None` and a digest. |
| Remove each mandatory case, duplicate a result, or add an extra case | Deny every incomplete or changed case set. Retain the exact twenty identifiers. |
| Mark each mandatory case `failed` or `unavailable` | Deny each nonpassing result. Invalid status values remain contract errors. |
| Forge `execution_allowed=True` | Preserve rejection. Every valid record and decision retains `execution_allowed=False`. |
| Reuse valid input records after assessment | Preserve their identity and content. Assessment must not mutate supplied records. |

Eligibility means eligibility for later authorization only. Neither synthetic fixture success nor a manifest digest establishes containment or evidence authenticity.
M2 adds no launcher, CLI command, schema, success record, host inventory, model request, or operational permission.
Stop before M3 even when all M2 checks pass.

## Current-gap reproduction

Run the following saved block from `/Volumes/X10Pro/Crewshal` before implementation.
It checks current behavior, including the native refusal that M2 must change.
Its successful exit is not M2 acceptance. After M2, its native-without-image expectation must fail.
It performs no Linux operation and starts no coding runtime.

```bash
rtk proxy env -u PYTHONPATH -u PYTHONHOME PYTHONDONTWRITEBYTECODE=1 /usr/bin/sandbox-exec -p '(version 1)(allow default)(deny network*)' .venv/bin/python -B - <<'PY'
from crewshal.qualification import (
    MANDATORY_CASES, ProbeResult, Qualification, QualificationIdentity, assess_qualification,
)
base = dict(
    host_os='macos', host_kernel='synthetic-kernel', architecture='arm64',
    substrate='macos-seatbelt', substrate_version='synthetic-version', image=None,
    runtime='synthetic-runtime', toolchain='1'*64, configuration='2'*64,
    grant='3'*64, harness='4'*64, manifest='5'*64, credential_design='6'*64,
)
results = [ProbeResult(case=c, status='passed', observation='synthetic fixture only')
           for c in MANDATORY_CASES]
for label, changes, expected in (
    ('native-without-image', {}, 'denied'),
    ('native-with-image', {'image':'7'*64}, 'qualified_for_later_authorization'),
    ('linux-without-image', {'host_os':'linux', 'architecture':'aarch64', 'substrate':'synthetic-container'}, 'denied'),
    ('linux-with-image', {'host_os':'linux', 'architecture':'aarch64', 'substrate':'synthetic-container', 'image':'7'*64}, 'qualified_for_later_authorization'),
    ('unknown-without-image', {'host_os':'synthetic-unknown'}, 'denied'),
):
    identity = QualificationIdentity(**(base | changes))
    record = Qualification(id='synthetic-m2-gap', identity=identity, results=results)
    decision = assess_qualification(record, identity)
    assert decision.status == expected, (label, decision)
    assert record.execution_allowed is False and decision.execution_allowed is False
    print(label + ': ' + decision.status + '; execution_allowed=false')
print('PASS: five current-behavior fixtures; M2 remains unimplemented.')
PY
```

The block exited `0` on the unmodified base source with this exact output:

```text
native-without-image: denied; execution_allowed=false
native-with-image: qualified_for_later_authorization; execution_allowed=false
linux-without-image: denied; execution_allowed=false
linux-with-image: qualified_for_later_authorization; execution_allowed=false
unknown-without-image: denied; execution_allowed=false
PASS: five current-behavior fixtures; M2 remains unimplemented.
```

Environment: Darwin 27.3.0 arm64, CPython 3.12.16, and RTK 1.2.0.
Current local `turn_context` metadata identified `gpt-6.1-sol` for this checkout.
The required global Crewshal skill, companion skills, and applicable references were read.
Companion paths were `~/.agents/skills/codebase-memory/SKILL.md`, `~/.codex/skills/caveman/SKILL.md`, and `~/.codex/skills/jev/SKILL.md`.
The first synthetic Jev response was obscured by a truncated combined display. A second small check supplied a readable result.
The second check reported probability 0.03, confidence 0.94, cost USD 0, and latency 198 milliseconds.
Actual billing remains unknown. These coordinator checks establish no worker readiness.

## Publication verification

The saved reproduction block passed Bash syntax inspection and reproduced the documented output with exit `0`.
Its SHA-256 is `6a0da3492066677c8fb583a4047f20bc900dce58cecfeb3d908bfbbd32acd8d4`.
The frozen checker exited `0` under network denial and preserved 23 artifacts, 768 planned units, and both false execution flags.
Its content digest remained `4bd188deb0089a79d018ed13b2fd2467927a53efc4d3d4e323f8cf43bdc892c0`.
Focused checks passed the exact six-file scope, synchronized single patch bump, imported checkout identity, and preservation of dated records.
All seven local links and anchors in the new packet and current status additions resolved.
Whitespace inspection exited `0`. The complete documentary candidate received Codex review with `production-code-review`: `NO FINDINGS`.
Updated-document coverage used generation `2026-12-01T19:26:59Z`, with matching metadata and no recorded gap for all six publication paths.
Coverage remains best effort. Direct source review covered the new packet.
The 216-test suite, Ruff, mypy, build, and fresh installation were not rerun for this documentary boundary.
M2 source acceptance remains pending. The delivery commit binds this packet and the publication changes.

## Future verification and review

Run the new portable module directly after an admitted source candidate exists:

```bash
rtk proxy env -u PYTHONPATH -u PYTHONHOME PYTHONDONTWRITEBYTECODE=1 /usr/bin/sandbox-exec -p '(version 1)(allow default)(deny network*)' .venv/bin/python -B -m unittest tests.acceptance.test_macos_qualification
rtk proxy .venv/bin/ruff check src/crewshal/qualification.py tests/acceptance/test_macos_qualification.py
rtk proxy .venv/bin/mypy
rtk proxy env -u PYTHONPATH -u PYTHONHOME PYTHONDONTWRITEBYTECODE=1 .venv/bin/python -B scripts/check_phase_3a_freeze.py
```

These commands were not run as M2 acceptance. The new module does not exist at this checkpoint.
Also run the unchanged nine-module block in [MACOS-OFFLINE-TEST.md](MACOS-OFFLINE-TEST.md).
Keep its 216 occurrences separate from the new M2 tests. Do not alter the historical count to include new tests.
Verify a fresh locally built and installed wheel without network access or dependency downloads before source acceptance.
Stop on missing prerequisites. Record commands, revision, full diff, new-file hashes, environment, exits, and all limitations.
Stop the worker before Codex reviews the complete candidate and callers.
Permit one implementation attempt and at most two targeted corrections. No source attempt was consumed during this blocked session.
Hermes must preserve other work and must not commit, push, change profiles, or delegate further.
Codex owns the publication ceremony after independent acceptance.

## Next-session prompt and exact inputs

> Use `$crewshal` with verified Sol 6.1 in `/Volumes/X10Pro/Crewshal`.
> Resume M2 using this packet and ADR 0011. M2 remains unimplemented.
> First resolve the recorded worker-readiness dependency under applicable authority.
> Do not reopen parked Hermes tooling or replace the required source worker without an explicit owner amendment.
> When the readiness gate passes, assign only `src/crewshal/qualification.py` and new `tests/acceptance/test_macos_qualification.py`.
> Implement the exact native image exception and verify every matrix row.
> Preserve Linux and unknown-platform behavior, the twenty-case set, schemas, caller restrictions, and false execution flags.
> Add no launcher, live command, qualification success record, or operational permission.
> Preserve original dirty files. Finish M2 verification and its publication ceremony, then stop before M3.
> If the gate remains closed, report the exact missing evidence without publishing another unchanged blocked checkpoint.

Supply these exact project files:

- `AGENTS.md`, `docs/HANDOFF.md`, `docs/DEVELOPMENT-PLAN.md`, and `docs/ARCHITECTURE.md`.
- `docs/decisions/0009-local-development-before-consolidated-linux-testing.md`.
- `docs/decisions/0010-product-first-completion.md` and `docs/decisions/0011-native-macos-execution.md`.
- `docs/MACOS-LIVE-TEST.md`, `docs/MACOS-OFFLINE-TEST.md`, and this packet.
- `src/crewshal/qualification.py`, `src/crewshal/runtime.py`, `src/crewshal/qualification_bundle.py`, and `src/crewshal/contracts.py`.
- `tests/acceptance/test_phase_3a.py` and the existing offline guide's selected portable modules.
- The global Crewshal skill, its three companion skills, applicable references, and `/Users/hamedprooshani/.codex/RTK.md`.

Refresh current source bindings before dispatch. Load only relevant public contracts and never sealed custody.
Linux operations, product inference, quota, evaluation, calibration, custody, merge, deployment, and release remain closed.
Preserve zero evaluation spending, zero subscription quota allowance, and zero paid-host allowance.
Preserve frozen bytes, 192 planned development rows, 576 unexposed sealed rows, all failures, charges, and unknowns.
