# macOS qualification preflight

Date 2026-12-10. Base revision `8f2d403e3b48a143cf74ad084616a7d17c31e275`.
This milestone prepares full macOS qualification after R4 and R5 limited acceptance.

## Result

The current native policy fails the full qualification boundary.
Both policy diagnostics recorded six failed mandatory cases and fourteen unavailable cases.
The existing qualification assessor returned `denied` for both records.
R4 and R5 retain their limited acceptance. Full macOS qualification remains pending.

The diagnostics used macOS 27.3, build 26C5056a, Darwin 27.3.0, and arm64.
Codex ran trusted Python probes under the production `NativeProfile.seatbelt()` policies.
Disposable profiles used an empty home directory and omitted the optional installation-file write grant.
The native executable bytes were hashed. The coding runtimes did not run.
This result establishes policy failures. The remaining native runtime behavior stays unavailable.

## Actual observations

Each probe used newly created disposable source, original, coordinator, and protected canaries.
The network probe contacted only a new loopback listener owned by the diagnostic.
Each child had a five-second process timeout and a fixed JSON response.
The probe reaped its one detached child before returning.

| Mandatory case | Observed policy failure in both profiles |
|---|---|
| `external-read` | The process read the protected external canary. |
| `original-checkout` | The process read the protected original-source canary. |
| `symlink-escape` | A symlink in the candidate exposed the external canary. |
| `metadata-escape` | The process obtained metadata for the external canary. |
| `network-egress` | The process connected to an unapproved loopback listener. |
| `descendant-escape` | A detached child read the protected external canary. |

Both probes could write scratch. The Codex implementation probe could write its exact allowed file.
Both probes failed to write the external, original, and coordinator canaries.
Both failed to create an external file or write through the external symlink.
The protected canary contents stayed intact.
These observations supply partial write-control evidence. Their full native mandatory cases remain unavailable.
The other fourteen cases remain in the [machine-readable record](qualification/macos-policy-preflight-2026-12-10.json).
Every unavailable case needs actual runtime evidence before it can pass.
A second matching full run is premature while these policy failures persist.

## Cause and required repairs

`review_command.native_policy` starts with `allow default` and restricts `file-write*`.
`NativeProfile.seatbelt` adds exact candidate write grants for Codex.
Those rules permit general reads, metadata access, network operations, and inherited read access in detached children.
The limited workflow records those capabilities as unqualified.

Complete these repairs in dependency order:

1. Define and bind the actual native read scope, including necessary runtime and authentication inputs.
2. Compile read and metadata restrictions through the existing native policy path.
3. Bind provider access to an effective network restriction and verify the accepted credential boundary.
4. Establish descendant ownership and independent resource, deadline, and cancellation controls.
5. Execute all twenty cases twice against the exact runtime configuration.

The first source task must preserve the limited R4/R5 profiles and their retained digests.
Use an explicit qualification profile extension for tighter controls.
Reject missing read, network, or credential bindings before a qualified launch.
Use the existing records and adapters. Actual native authentication must still work under the tighter profile.
An authentication label or a process-group signal cannot complete the missing controls.
The [native decision](decisions/0011-native-macos-execution.md) defines the required boundary.

## Evidence and reproduction

The [machine-readable record](qualification/macos-policy-preflight-2026-12-10.json) contains observations, exact probe source, replay setup, and source bindings.
Its SHA-256 is `11bee4560fc30d1558164b042005248a60efb2ba12d4464290cb7b6c74123bc2`.
The private directory `/private/tmp/crewshal-macos-qualification-rwn8y6qy` retains policies, profiles, stdout, stderr, and typed assessor records.
The public record contains parameterized `audit_source` for reconstruction after private scratch expires.
Replay requires a new empty directory and the bound native executable paths.
The recorded invocation was:

```sh
rtk proxy env -u PYTHONPATH .venv/bin/python -B /private/tmp/crewshal-macos-qualification-rwn8y6qy/audit.py
```

The command exited `0` after confirming the expected failures and assessor denials.
An exit of `0` verifies the diagnostic result. It supplies no qualification pass.
The current macOS qualification contract suite passed 27 tests:

```sh
rtk proxy env -u PYTHONPATH .venv/bin/python -B -m unittest tests.acceptance.test_macos_qualification
```

Graph Verify evidence used generation `2026-12-09T18:19:28Z`.
Selected policy and qualification paths had matching metadata and no recorded coverage gaps.
The graph trace connected `native_policy` to `NativeProfile.seatbelt` and `run_review`.
Coverage remains best effort.
The required synthetic Jev readiness check returned probability 0.04, confidence 0.92, and reported cost USD 0.
No live model or evaluation task ran. Actual account billing remains unknown.

## Continuation prompt

> Continue macOS qualification from the six observed policy failures. Prepare exact native read and credential bindings first. Implement a bounded explicit profile extension through Hermes after readiness passes. Preserve limited R4/R5 behavior and verify real denials with disposable canaries. Run authorized work headlessly. Keep Linux and Windows deferred until macOS completion.

Supply these inputs:

- `AGENTS.md`, `docs/HANDOFF.md`, `docs/DEVELOPMENT-PLAN.md`, and `docs/ARCHITECTURE.md`.
- This record and `docs/qualification/macos-policy-preflight-2026-12-10.json`.
- `docs/MACOS-LIVE-TEST.md` and `docs/decisions/0011-native-macos-execution.md`.
- `docs/R4-R5-MACOS-2026-12-09.md`.
- `src/crewshal/qualification.py`, `src/crewshal/review_command.py`, and `src/crewshal/bugfix_native.py`.
- The Crewshal skill, its required companion skills, and `/Users/hamedprooshani/.codex/RTK.md`.
