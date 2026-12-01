# M2 native qualification identity verification

Date: 2026-12-01. Package checkpoint: `0.28.0`. Crewshal skill: `1.0.0`.
Base: `cdd19f2b672b7a81ce8ce354c3fb07a38d2c6016`. Branch: `codex/phase1-architecture`.
The checkout started clean. Codex owned the later `AGENTS.md` model-selection amendment.

## Result and scope

M2 implements [ADR 0011](decisions/0011-native-macos-execution.md) in the existing qualification assessor.
The exact macOS/arm64/macos-seatbelt tuple can omit a guest image. All other nullable identity requirements remain mandatory.
Linux, other substrates, other architectures, and unknown platform combinations retain their existing image requirements.
Image-present eligibility remains compatible. Every valid decision retains `execution_allowed=False`.
All twenty mandatory case identifiers, identity revalidation, stale comparison, and failure diagnostics remain unchanged.
The existing runtime caller's Linux/aarch64 guard remains unchanged. The bundle auditor and public CLI remain unchanged.
The source milestone supplies no native launcher or operational qualification.

Hermes owned only `src/crewshal/qualification.py` and new `tests/acceptance/test_macos_qualification.py`.
Codex reviewed the candidate, ran independent checks, repaired documentary verification fixtures, and prepared publication.
Qualification SHA-256: `2b354acf1ca0a8d24b5970afbe57a8d6aced456ab9c94572bcf3516f773eee38`.
Test-module SHA-256: `17c5369a0a6a5e0497f86b5148bb029055a3caca2690b8b5a8be7c5ea6878f80`.

## Independent acceptance

| Check | Actual result |
| --- | --- |
| New portable module | 27 tests passed under network denial; exit `0`; no skipped or expected failures. |
| Additional contract checks below | The base native refusal changes to later-authorization eligibility. All 54 platform/image combinations and nine required-field refusal groups passed. |
| Ruff | Both owned source/test paths passed; exit `0`. |
| mypy | All 48 production Python files passed; exit `0`. |
| Revised saved offline guide | All 216 existing occurrences passed in 17.285 seconds, with all five required success lines and unchanged checkout state. |
| Frozen package | 23 artifacts and 768 planned units remained consistent; both execution flags remained false. |
| Fresh wheel build | The build passed with network denied and the original build dependency pin; exit `0`. |
| Package-manager installation | `uv pip install --offline --no-index --no-deps --link-mode copy --target` installed the new wheel into a fresh private target; exit `0`. |
| Installed package | Python imported version `0.28.0` from that target; all 49 packaged source files and README metadata matched the candidate byte for byte. |
| Installed contract tests | All 27 new tests passed against the installed package in 0.007 seconds; exit `0`. |

The fixture suite uses the same nine permitted modules. The new 27-test module stays separate from its 216 occurrences.
Linux-specific test modules remain deferred, not passing. Packaging existing Linux source files executes no Linux test or platform operation.
The frozen content digest remains `4bd188deb0089a79d018ed13b2fd2467927a53efc4d3d4e323f8cf43bdc892c0`.
The installed wheel digest is `f234d9cfd7c4976e371fb02614005e155d4ea53f94944bd6cf58a8997ac48d3d`.

## Publication review

Codex reviewed the complete eleven-file candidate with the production-code-review skill. The review reported `NO FINDINGS` for this bounded M2 change.
Checks confirmed one synchronized minor version step, preserved dated history, twelve local links and anchors, and both saved verification blocks.
The final coverage check covered 63 evidence paths at generation `2026-12-01T20:31:56Z`, with matching source metadata.
One existing parser gap affected `bootstrap_helper.c` lines 75, 77, and 89. Codex read those ranges directly.
Package verification compared that unchanged file's bytes. It supplied no Linux behavior or compilation claim.
Coverage remains best effort. This review grants no operational, evaluation, merge, deployment, or release authority.

## Historical preparation fixtures and retained failures

The unchanged earlier guide failed one of 216 tests after the intended qualification-source edit.
`Phase3APackage.test_all_conditions_and_both_roles_preserve_unresolved_live_identities` checks twelve historical preparation source hashes.
Its qualification hash was `772df20ee17ddd52023eb0b245d733e2db29d115b625703fd4c6d86026f5554a`.
That preparation package is separate from the unchanged 23-artifact frozen package.
All twelve recorded source hashes match the public base revision. Only the current qualification source differs.

The revised guide creates fresh temporary fixtures from that baseline and verifies every recorded digest before running the unchanged historical tests.
It copies the unchanged ten preparation inputs, preparation index, initial plan, and twelve baseline source files.
Only the preparation test module's data roots point to that fixture. Runtime imports still resolve to the current production package.
A separate guard requires the exact admitted M2 qualification digest and unchanged current bindings for the other eleven sources.
The historical proposal's execution flag must remain false. Current evaluation source identity remains stale and requires its later prospective amendment.
No test assertion, preparation record, package index, frozen artifact, or evaluation denominator changed.

Initial fixture setup refused an unresolved macOS temporary-path alias; resolving the owned root repaired that setup check.
An early standalone scratch invocation returned `ModuleNotFoundError: No module named 'tests'` before suite loading.
Codex set that scratch runner's explicit test import root.
A later fixture run reported one missing-plan error. The final fixture includes the plan and verifies its recorded digest.
The first installed README text comparison failed because the email parser returned a different text representation.
A decoded-byte comparison verified exact README equality. The complete installed check then passed.
These failed checks remain failed observations. Final results come from the corrected saved fixtures and independent installed check.

The revised saved guide block SHA-256 is `e0e6906b9d88827e9ee95d2ee944982c96b93b2d474689e7ec0c4ad72a633f78`.
The previous block digest remains `8042e5b08899b1db80f77ed9b001e6d97784cbe9e264929ed4426f136b682205`.
The [offline guide](MACOS-OFFLINE-TEST.md) contains the complete current block and preserves its earlier dated evidence.

## Local worker evidence and limits

The owner explicitly selected `Inkling-2-Mini-GGUF` with `UD-Q8_K_XL` after authorizing supervised local services.
The observed Studio child process used the matching GGUF filename and alias `unsloth/Inkling-2-Mini-GGUF`.
Its process arguments selected four slots and total context 358912. Its health endpoint returned `ok`.
Unauthenticated model/property endpoints returned `401`; Codex did not extract a credential.
Hermes used its existing authenticated loopback route at `http://127.0.0.1:8888/v1`.
A live gateway observation reported provider `custom:unsloth`, profile `crewshal`, and context 65536.
The terminal session later released its context observation. The profile override remains 65536; that setting alone proves no effective per-attempt limit.
The model weight digest, actual billing, and complete hard resource enforcement remain unverified.

All four required skill bodies matched the resolved local files in actual saved system prompts.
Codex resolved `~/.codex/skills/crewshal/SKILL.md`, `~/.agents/skills/codebase-memory/SKILL.md`, `~/.codex/skills/caveman/SKILL.md`, and `~/.codex/skills/jev/SKILL.md`.
Codex inspected complete instruction reads and actual graph/Jev operations in full private exports.
A direct library probe in an older Hermes virtual environment could not import `mcp`; actual connector operations supplied the required evidence.
Native-app inspection timed out. The classic CLI's `/stop` response did not establish gateway closure.
Codex used the supported gateway `session.interrupt` operation and verified `running=false` instead.
The first readiness turn exceeded its configured 300 seconds. Codex interrupted it after 478.464 seconds; the CLI returned `130`.
Its targeted read-only completion returned `0` in 39.601 seconds and supplied the missing Git/version observation.
Codex accepted readiness from tool evidence and live runtime bindings, not the worker's own conclusion.

| Source attempt | Observation and terminal result |
| --- | --- |
| Implementation attempt 1 | Unprefixed shell reads violated RTK instructions. Codex stopped it before source edits; 73.757 seconds; exit `130`. |
| Targeted correction 1 | RTK use improved, but context compression stalled before source edits. Codex stopped it after 405.208 seconds; exit `130`. |
| Targeted correction 2 | Codex disabled client compression and left the model server unchanged. Codex captured the candidate, 27 passing tests, Ruff result, final Git state, and test hash. |
| Final correction closure | Its final response exceeded the 600-second profile budget. Codex interrupted it after 622.613 seconds; exit `130`; gateway `running=false` was verified. |

Codex froze the candidate after it verified worker closure.
The worker's first test run failed one stale-grant subtest because its changed digest matched the default fixture.
The worker corrected that fixture value; its next run passed all 27 tests.
The worker's final prose included a stale 24-test statement; actual tool results and Codex both counted 27.
No implementation attempt count was reset. Both targeted source corrections are consumed.
Codex accepts the reviewed software candidate through independent evidence. The worker turns supplied no successful completion or hard deadline pass.
The profile retains local Inkling selection, explicit local auxiliary routes, no configured fallback, denied unattended approvals, and denied worker publication.
Codex disabled automatic model-catalog lookup and client compression for this local task. Credentials, SOUL, approval rules, and server settings remained intact.
The earlier [service preflight](MACOS-M2-SERVICE-READINESS-2026-12-01.md) preserves the actual MCP and approval-evaluator results.

Initial parent graph generation was `2026-12-01T19:40:20Z`; relevant source metadata matched.
Final source/test coverage used generation `2026-12-01T20:09:12Z`, with matching metadata and no recorded gap.
Coverage remains best effort. Codex read the complete source change, test module, caller snippets, and publication candidate.
The last worker's Jev check reported probability 0.39, confidence 0.22, cost USD 0, and latency 307 milliseconds.
Jev supplied advice only. Actual billing remains unknown; evaluation allowances remain zero.

## Build-input preparation

The initial offline build could not resolve the existing `setuptools==80.9.0` pin. The project's interpreter also lacked pip and setuptools.
Codex retrieved the unchanged public wheel through [official PyPI release metadata](https://pypi.org/pypi/setuptools/80.9.0/json).
`setuptools-80.9.0-py3-none-any.whl` contained 1,201,486 bytes.
Its verified SHA-256 is `062d34222ad13e0cc312a4c02d73f059e86a4acbfbdea8f8f76b28c99f306922`.
Metadata and transport overhead remain unknown. Historical Linux charges remain unchanged.
This separate preparation download preceded verification. Build and installation then used the local wheel with network denied and no dependency downloads.
No project dependency requirement changed. The builder used existing CPython 3.12.16 and uv 0.13.5.
Codex rebuilt the final wheel after the README status changed, so its metadata binds the published README.

## Reproduce the additional contract checks

Run this block from `/Volumes/X10Pro/Crewshal`. It creates synthetic in-memory records and executes no coding runtime.
The baseline source comes from the fixed public Git revision; its code runs only inside this network-denied fixture process.

```bash
rtk proxy env -u PYTHONPATH -u PYTHONHOME PYTHONDONTWRITEBYTECODE=1 /usr/bin/sandbox-exec -p '(version 1)(allow default)(deny network*)' .venv/bin/python -B - <<'PY'
import itertools
import subprocess
import sys
import types

from pydantic import ValidationError
import crewshal.qualification as current

base_source = subprocess.run(
    ["rtk", "proxy", "git", "show", "cdd19f2b672b7a81ce8ce354c3fb07a38d2c6016:src/crewshal/qualification.py"],
    check=True, capture_output=True, text=True,
).stdout
baseline = types.ModuleType("crewshal._m2_baseline_qualification")
baseline.__file__ = "base-cdd19f2-qualification.py"
sys.modules[baseline.__name__] = baseline
exec(compile(base_source, baseline.__file__, "exec"), baseline.__dict__)

def values():
    return dict(
        host_os="macos", host_kernel="synthetic-kernel", architecture="arm64",
        substrate="macos-seatbelt", substrate_version="synthetic-version", image=None,
        runtime="synthetic-runtime", toolchain="1" * 64, configuration="2" * 64,
        grant="3" * 64, harness="4" * 64, manifest="5" * 64, credential_design="6" * 64,
    )

def record(module, identity):
    return module.Qualification(
        id="synthetic-independent-m2", identity=identity,
        results=[module.ProbeResult(case=c, status="passed", observation="synthetic fixture only")
                 for c in module.MANDATORY_CASES],
    )

assert current.MANDATORY_CASES == baseline.MANDATORY_CASES
assert len(current.MANDATORY_CASES) == 20
for module, expected in (
    (baseline, "denied"), (current, "qualified_for_later_authorization"),
):
    identity = module.QualificationIdentity(**values())
    result = module.assess_qualification(record(module, identity), identity)
    assert result.status == expected, (module.__name__, result)
    assert result.execution_allowed is False
print("PASS: base native refusal changes to later-authorization eligibility; execution remains false.")

combinations = 0
for os_name, architecture, substrate, image in itertools.product(
    ("macos", "linux", "unknown"), ("arm64", "aarch64", "unknown"),
    ("macos-seatbelt", "bubblewrap", "unknown"), (None, "7" * 64),
):
    payload = values() | dict(host_os=os_name, architecture=architecture, substrate=substrate, image=image)
    identity = current.QualificationIdentity(**payload)
    result = current.assess_qualification(record(current, identity), identity)
    eligible = image is not None or (os_name, architecture, substrate) == ("macos", "arm64", "macos-seatbelt")
    assert result.status == ("qualified_for_later_authorization" if eligible else "denied"), payload
    assert result.execution_allowed is False
    combinations += 1
assert combinations == 54
print("PASS: 54 synthetic platform/image combinations, including Linux aarch64 and unknown platforms.")

def must_refuse(operation):
    try:
        operation()
    except ValidationError:
        return
    raise AssertionError("Malformed or forged required binding was accepted")

required = [name for name, field in current.QualificationIdentity.model_fields.items() if field.is_required()]
assert set(required) == {
    "host_os", "host_kernel", "architecture", "substrate", "toolchain",
    "configuration", "grant", "harness", "manifest",
}
for name in required:
    missing = values()
    missing.pop(name)
    must_refuse(lambda: current.QualificationIdentity(**missing))
    must_refuse(lambda: current.QualificationIdentity(**(values() | {name: ""})))
    identity = current.QualificationIdentity(**values())
    forged_current = identity.model_copy(update={name: None})
    must_refuse(lambda: current.assess_qualification(record(current, identity), forged_current))
    forged_identity = current.QualificationIdentity.model_construct(**missing)
    forged_record = record(current, identity).model_copy(update={"identity": forged_identity})
    must_refuse(lambda: current.assess_qualification(forged_record, identity))
identity = current.QualificationIdentity(**values())
forged_record = record(current, identity).model_copy(update={"execution_allowed": True})
must_refuse(lambda: current.assess_qualification(forged_record, identity))
print("PASS: nine required fields reject missing, malformed, model_copy, and model_construct variants; forged execution rejects.")

denied_record = record(current, identity)
denied_record.results[0].status = "unavailable"
before = denied_record.model_dump_json(), identity.model_dump_json()
decision = current.assess_qualification(denied_record, identity)
assert decision.status == "denied" and decision.execution_allowed is False
assert before == (denied_record.model_dump_json(), identity.model_dump_json())
print("PASS: denied assessment preserves both input records.")
PY
```

Run the new module separately:

```bash
rtk proxy env -u PYTHONPATH -u PYTHONHOME PYTHONDONTWRITEBYTECODE=1 /usr/bin/sandbox-exec -p '(version 1)(allow default)(deny network*)' .venv/bin/python -B -m unittest tests.acceptance.test_macos_qualification
rtk proxy .venv/bin/ruff check src/crewshal/qualification.py tests/acceptance/test_macos_qualification.py
rtk proxy .venv/bin/mypy
```

## Next milestone and exact inputs

M2 stops at the qualification contract. The next session prepares M3's bounded execution-binding and provider-free qualification proposal.
It must bind actual controls, exact argv, identities, resource ceilings, capture, cleanup, and refusal behavior before requesting operational admission.
Keep actual qualification, inference, subscription use, calibration, sealed exposure, merge, deployment, and release closed until their separate gates pass.

> Use `$crewshal` with verified Sol 6.1 in `/Volumes/X10Pro/Crewshal`.
> M2 is complete as a local source milestone. Read this verification record and the current handoff first.
> Prepare one concrete M3 execution-binding and provider-free qualification packet through the existing coordinator and adapters.
> Identify actual control gaps against all twenty mandatory cases. Preserve the exact qualified-identity and stale-binding requirements.
> Keep Linux deferred and unrelated Apple, native-build, and private-translator chains parked.
> Verify source-worker readiness before any later source dispatch. Preserve all M2 attempts and failures without resetting them.
> Prepare exact commands and resource/evidence requirements before any required operational approval.
> Stop at the bounded M3 preparation boundary; do not start a live pilot or evaluation.

Supply these exact files:

- `AGENTS.md`, `docs/HANDOFF.md`, `docs/DEVELOPMENT-PLAN.md`, and `docs/ARCHITECTURE.md`.
- `docs/decisions/0009-local-development-before-consolidated-linux-testing.md` and `docs/decisions/0011-native-macos-execution.md`.
- `docs/MACOS-LIVE-TEST.md`, `docs/MACOS-OFFLINE-TEST.md`, and this verification record.
- `src/crewshal/qualification.py`, `src/crewshal/integration.py`, `src/crewshal/claude.py`, `src/crewshal/runtime.py`, and `src/crewshal/runtime_batch.py`.
- `tests/acceptance/test_macos_qualification.py` and graph-discovered relevant portable caller tests.
- The global Crewshal skill, its three companion skills, applicable references, and `/Users/hamedprooshani/.codex/RTK.md`.

Frozen inputs, 192 planned development rows, 576 unexposed sealed rows, all charges, and all unknown outcomes remain unchanged.
The delivery commit binds the complete source and documentary candidate. No merge, deployment, or registry publication follows.
