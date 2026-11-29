# Next session: prepare the product qualification batch

Use this prompt with verified Codex Sol 6.1.
This prompt supersedes the November 27 controller continuation as the active next task.
The owner requested this product-focused route on 2026-11-29.

```text
Use $crewshal in /Volumes/X10Pro/Crewshal.
Complete one milestone: prepare one concrete consolidated qualification packet for the existing Crewshal product.
Follow ADR 0010 and preserve the final product and evaluation goals.

Crewshal uses a local Python coordinator, versioned records, SQLite, and Codex/Claude Code CLI adapters.
It tests whether confirmed repository models reduce setup and correction effort while preserving trustworthy evidence.
Python and TypeScript form the initial software slice. Swift and .NET retain explicit unsupported cases.
The product is not complete until comparative evaluation supports the owner's GO, MODIFY, or ABANDON decision.

START
Read AGENTS.md, RTK, current HANDOFF, the active DEVELOPMENT-PLAN boundary, ARCHITECTURE, and ADR 0010.
Apply the Crewshal skill and required companion skills.
Verify model metadata, Git identity, HEAD, dirty files, synchronized versions, RTK, graph access, and Jev access.
Reuse fresh evidence when the skill permits it. Do not dispatch a source worker for this governance task.
Read the exact inputs below. Do not recursively load the parked developer-tool continuation chain.
Use graph Verify for structural questions and exact-source fallback for reported coverage gaps.

REUSE THE COMPLETED SOURCE
The November 29 audit passed 216 local deterministic tests at base 3be8a7009c4643035a144571a5921ed26c8666fa.
The public production-source comparison from the October 18 source-ready entry changed only the package version.
The frozen checker passed 23 artifacts and 768 planned units with execution disabled.
Confirm the delivery diff before reusing these results.
Do not rerun broad tests solely to announce the same source-ready state.
Repeat only checks invalidated by relevant changes or required for the current publication.
Do not add features, refactor production code, build an executor, or reopen a completed source phase.
If a reproduced product defect blocks the packet, record its exact trigger and smallest affected contract.
Do not repair it through an exhausted private source budget or start another milestone silently.

PARK THE OPTIONAL DEVELOPMENT ROUTE
Do not contact Apple, investigate EndpointSecurity, or require local Hermes readiness.
Do not build or activate Studio/native server patches or implement the private translator.
Do not require the missing historical private development root for product preparation.
Preserve its unavailable evidence, consumed source attempts, unused translator budget, and all historical failures.
Do not reset attempts or infer that a parked capability passed.
The existing Hermes source-worker rule still applies if a later, separately bounded task needs implementation.

PREPARE ONE PRODUCT PACKET
Use docs/PHASE-3B-PRODUCT-QUALIFICATION-BATCH.md as the single resulting packet.
Start from the existing consolidated Linux campaign plan and accepted product qualification contracts.
Use the existing Linux aarch64 direction. Do not design a new macOS execution substrate.
Separate the following stages inside one packet:
1. A later authorized admission inventory verifies the actual environment and required source/runtime/tool identities.
2. Existing provider-free fixtures qualify the exact platform, credential separation, native tool channels, and validator.
3. Separately admitted live conformance qualifies the accepted native adapters and enabled baseline channels.
4. Admitted calibration uses the frozen development schedule, complete accounting, and preserved failures.

Specify exact argv, working directories, source definitions, input bindings, outputs, refusals, and cleanup for each proposed action.
Bind each later stage to verified earlier results. A successful fixture must never imply live execution authority.
Separate locally known facts from observations that only the future authorized admission step can produce.
Do not invent current guest facts, future executable digests, loaded providers, qualification receipts, or custody evidence.
Use executable staged commands with explicit identity checks, rather than a placeholder runner or a fictional completed inventory.
If a binding cannot be made concrete locally, name the exact missing observation and its authorized collection step.

Use the smallest prerequisite set required for coordinator and native-adapter qualification.
Defer corpus-specific Swift, .NET, Bun, and other toolchains until their dependent stage requires them.
Do not remove any frozen stack, task, condition, role assignment, or planned denominator.
Retain B0, B1, B2, P and both implementation/review assignments.
Use the existing B1 manual comparison contract. Do not invent another general executor to supply it.
Bind actual baseline conformance before enabling a comparison channel.
Retain unavailable or failed baseline evidence. Do not silently replace B2 or count unperformed work as a saving.

CALCULATE THE BATCH
List every prerequisite, proposed operation, dependency, and owner decision once.
Calculate proposed native submissions, reviews, qualification attempts, possible managed recovery, and task-check counts.
Distinguish planned bounds, effective enforcement, historical charges, subscription quota, estimated cost, and actual billing.
Carry the original scope-specific CPU, RAM, storage, process, timing, cleanup, and retention limits exactly.
Report an incompatibility before proposing an explicit amendment. Do not increase limits to make a command appear ready.
The old transfer allowance has no conservative remaining balance. Do not reset it or retrieve artifacts.
Unknown quota or billing remains unknown. A token estimate is not a hard financial or quota cap.
Keep all evaluation spending at its current closed allowance until a concrete new batch receives explicit authority.
The parked 1800-second native-build and 630-second Hermes controls do not govern this different product batch.
Preserve them as historical limits if their route is later reconsidered.

PRESERVE THE REAL GATES
Do not boot, inspect, reconnect, modify, or test a guest during this preparation session.
Do not run Linux tests, compiler probes, native builds, images, service actions, credential access, or inference.
Do not install tools or dependencies, retrieve archives, purchase infrastructure, or expose sealed custody.
Do not apply private candidates, dispatch Hermes, merge, deploy, or release.
No historical qualification or earlier batch approval authorizes a changed current profile.
Keep all 192 development rows planned and all 576 sealed rows unexposed.
Preserve frozen bytes, schedule order, thresholds, quality graders, failure accounting, and the final owner decision.
Any campaign reduction requires a prospective amendment before execution and sealed exposure.

ACCEPTANCE AND STOP
Finish one packet that a reviewer can assess without reconstructing the developer-tooling history.
It must show exact staged actions, source bindings, limits, evidence, failures, cleanup, and the minimal required decisions.
Audit every action against the accepted architecture, current authority, frozen contracts, and actual input availability.
Request required operational/resource approval only after the complete actionable scope is reviewable.
Do not ask serial speculative questions or repeat resolved routine choices.
If the packet remains impossible, report one smallest specific missing capability and stop that route.
Do not publish another unchanged blocked checkpoint or restart Apple/Hermes research.
Publish only completed preparation or a materially changed boundary under the standing publication rules.
Update README, CHANGELOG, HANDOFF, synchronized versions, evidence, and the next prompt before committing.
Push the current branch after each commit. Stop at that milestone boundary.
```

## Exact initial inputs

Read these current records first:

- `AGENTS.md`, `/Users/hamedprooshani/.codex/RTK.md`, and the Crewshal skill with its required companions and references.
- `docs/HANDOFF.md`, the active current-state entry only; follow older entries only for a material claim.
- `docs/DEVELOPMENT-PLAN.md`, the active boundary and milestone map.
- `docs/ARCHITECTURE.md`.
- `docs/decisions/0010-product-first-completion.md`.
- `docs/CREWSHAL-PRODUCT-GOAL-AUDIT-2026-11-29.md` and this prompt.
- `docs/PHASE-3B-SOURCE-READY-2026-10-18.md` for historical software acceptance.
- `docs/PHASE-3B-CONSOLIDATED-LINUX-CAMPAIGN-2026-10-18.md` for the existing campaign stages.
- `docs/decisions/0002-minimal-architecture.md`.
- `docs/decisions/0007-core-development-before-platform-qualification.md`.
- `docs/decisions/0008-agent-annotation-and-phase-3a-freeze.md`.
- `docs/decisions/0009-local-development-before-consolidated-linux-testing.md`.

Read task-relevant public contracts next:

- `docs/evaluation/phase-3a-frozen/README.md` and `execution-admission.json`.
- `runtime-selections.json`, `conditions.json`, `baseline-conformance.json`, and `protocol.json` in that frozen directory.
- `schedule.json` for counts and ordering; read no sealed task contents.
- `docs/PHASE-3B-ADMISSION-PROPOSAL-2026-10-18.md` for the existing exact batch proposal and applicable limits.
- `docs/qualification/phase-2c-v1.json` and existing qualification source when binding its cases.
- ADRs 0003–0006 only where their exact scope governs a proposed operation.

Discover exact production and fixture symbols through the graph before reading source.
Do not claim that this list supplies current guest, provider, executable, or custody observations.
No Apple login, local model service, missing private development file, or translator is an initial input.
