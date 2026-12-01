# 0011 — Native macOS execution support

Date: 2026-12-01. Status: accepted platform direction through the owner's explicit selection, "native macOS support".

## Decision and precedence

Add native macOS arm64 execution support to the existing Crewshal product.
Keep one Python coordinator, SQLite, existing evidence contracts, and the Codex and Claude Code adapters.
This decision supersedes ADR 0010's prohibition on a native macOS executor for this bounded product extension.
It also supersedes the portable continuation's restriction against preparing this native platform extension.
It does not reopen Linux. Linux remains in final product scope with its deferred implementation and qualification requirements.
Do not use a Linux guest, Docker replacement, paid host, new model/tool loop, or custom credential gateway for this extension.
Apple contract research, Hermes readiness, native model-server builds, and the private translator remain parked.
The source-worker rule still applies when a later bounded implementation task needs a worker.
Do not infer worker readiness or reopen a parked tooling chain from this platform selection.

The owner's selection admits platform design and bounded implementation preparation.
Actual qualification, agent writes, inference, spending, subscription consumption, evaluation, and release retain their separate gates.
These gates concern product execution. Source workers retain their separate development governance and readiness requirements.
No additional platform-selection approval is required for this native macOS direction.

## Initial scope

Target the observed macOS arm64 host first. Other macOS architectures remain unqualified.
Reuse passive model confirmation, durable launch intent, immutable candidates, captured checks, and existing completion rules.
Keep coordinator state and original repositories outside worker authority.
Separate the worker, provider credential handling, validator, and required reviewer.
Qualify the entire runtime and its descendants. Native tool permissions alone cannot establish that boundary.
Retain independent deadlines, cancellation, terminal closure, resource controls, and no-replay recovery.
Use existing native mechanisms where their actual behavior satisfies these requirements.
Seatbelt and Codex's sandbox command are candidate mechanisms. Neither is accepted as a complete execution environment here.
Do not choose a replacement supervision framework merely because one required capability remains unavailable.

Start eventual live admission with the existing Codex README-only pilot.
Keep its literal requirement, one implementation submission, one trusted check, and no automatic retry.
Do not broaden that pilot into a two-runtime evaluation or alter frozen comparison records.
Claude Code and both role assignments remain later qualification requirements for full product support.

## Native host identity

The existing `QualificationIdentity` already has OS, kernel, architecture, substrate, toolchain, configuration, grant, harness, and manifest bindings.
The current `assess_qualification` also requires a non-null `image` digest.
A native host has no assumed guest image. Never supply a dummy digest or relabel an unrelated file as its image.

Use the existing record fields for this extension. Add no competing qualification schema.
The intended native identity uses `host_os="macos"`, `architecture="arm64"`, and `substrate="macos-seatbelt"`.
For that exact native identity, `image=None` means that no guest image applies.
The existing `manifest` must bind actual host, executable, effective policy, toolchain, harness, and control evidence.
An image exception must not remove any other required identity, case, or evidence requirement.
Preserve current image requirements for Linux, other substrates, and unknown platform combinations.
This is the bounded qualification-contract implementation requirement. The current source still refuses that native identity.
The intended rule does not establish that Seatbelt alone satisfies the manifest's control requirements.

## Mandatory acceptance

Preserve the exact twenty `MANDATORY_CASES` in `src/crewshal/qualification.py`.
Require complete actual conformance for the exact native configuration before dependent agent writes.
Retain two reproducible matching qualification runs before declaring platform qualification.
Keep failed, missing, stale, unsupported, and unavailable evidence distinct. No waiver changes an observation to passed.
Qualify native file tools, not only shell commands. Qualify validators without provider credentials and with network denied.
Changing binaries, policy, host configuration, or material tools invalidates affected qualification.
Keep selected models separate from actual resolved provider and model identities.

Current CLI version observations are Codex `0.167.0` and Claude Code `2.1.322`.
These observations do not replace the frozen evaluation selections or qualify either CLI.
Any evaluation change requires its prospective protocol amendment before dependent execution or sealed exposure.

## Limits and completion

Keep zero evaluation spending, zero subscription quota allowance, and zero paid-host allowance.
The first live submission needs a concrete admitted resource and quota envelope after its executable path exists.
Do not ask for approval of an unbound launcher or promise an unenforced financial ceiling.
Keep 192 development rows planned and 576 sealed rows unexposed, with frozen bytes, order, roles, and thresholds unchanged.
Preserve all failures, charges, unknowns, custody, and scoring interpretation gaps.
Calibration, Phase 3C, merge, deployment, and release remain closed.

The current milestone completes the platform decision, integration contract, and [test specification](../MACOS-LIVE-TEST.md).
It does not deliver or qualify a native macOS launcher.
The next bounded task implements the native qualification identity rule with meaningful refusal and compatibility checks.
Later work must bind and qualify actual process, filesystem, network, credential, and resource controls before a live test.
