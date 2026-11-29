# Product goal reconciliation and next-prompt audit

Date: 2026-11-29. Base: `3be8a7009c4643035a144571a5921ed26c8666fa`.
Branch: `codex/phase1-architecture`. Initial worktree: clean. Delivery package: `0.27.31`.
Milestone: reconcile goals, revise the active dependency plan, and verify the next-session prompt.
The current owner's instruction supplies authority for this planning correction.

## Goals and evidence

| Final requirement | Binding project evidence | Current state |
| --- | --- | --- |
| Reduce confirmed repository setup and correction effort | Initial evaluation plan; ADR 0002; frozen protocol | Hypothesis remains untested by comparative execution. |
| Reuse one confirmed model across two runtimes | Architecture; production runtime contracts; Phase 2E tests | Deterministic software paths exist for Codex and Claude Code. |
| Preserve authority, candidate, evidence, and recovery rules | Architecture; workflow gates; accepted ADRs | Source fixtures pass. Current platform qualification remains separate. |
| Compare B0, B1, B2, and P with honest cost and quality accounting | ADR 0008; frozen conditions and protocol | All 192 development and 576 sealed rows remain planned. |
| Reach an evidence-based product and release decision | Frozen protocol; development plan | Calibration, sealed evaluation, owner decision, and release gates remain incomplete. |

The initial evaluation plan is historical proposed methodology where ADR 0008 and the frozen package supersede it.
The annotation amendment did not remove the frozen requirement for two human quality graders before Phase 3C.
No local fixture or planning correction establishes product value, provider independence, platform containment, or release readiness.

The frozen protocol retains these numerical decision bars:

| Measure | Retained threshold |
| --- | --- |
| Median active setup reduction against B1 | At least 30%. |
| Median active setup reduction against B2 | At least 20%, with the quality and overhead gates retained. |
| Repeated median model-cost increase against B1 | At most 20%, using the frozen API-equivalent estimate rules. |
| Repeated median machine-time increase against B1 | At most 25%. |
| False success and critical regressions | Zero observed cases. |
| Stack precision, recall, and command correctness | At least 95%, 90%, and 95%, respectively. |
| Actionable provenance and critical-risk detection | 100% each. |
| Unnecessary low-risk escalation | At most 20%. |
| Held-out acceptance quality | At least B1 aggregate acceptance, with the frozen ten-percentage-point per-stack comparison rule. |

The four held-out clusters support exploratory comparisons. These thresholds do not establish statistical non-inferiority.
Missing values remain unknown. Failed work and zero denominators cannot establish savings.

## Verified dependency error

The global Crewshal skill expressly places Hermes outside the product runtime.
The frozen runtime selections identify Codex and Claude Code, with requested OpenAI and Anthropic identities.
They do not select the local Hermes/Studio/native model-server route as an evaluation condition.
Actual resolved identities remain unknown until their admitted observation.

Graph Verify found `prepare_runtime_contract` in `src/crewshal/claude.py`, lines 297–307.
It selects the existing Codex or Claude contract.
Its inbound trace reaches runtime-attempt preparation and review preparation.
The complete depth-one trace has two callers and two callees, with no remaining page.
The exact Phase 2E role-assignment test exercises both runtimes with the same confirmed project model.
The exact `workflow_gates` source preserves planning, stale-evidence, provider-independence, and review-conflict gates.
These are bounded source observations. They do not establish exhaustive absence of every possible external dependency.

The optional development-tool chain became the active blocker:

`Hermes control → Studio association → native server build → macOS controller contract → Apple clarification → translator`.

The product's retained sequence is:

`existing source → exact platform/native qualification → baseline conformance → calibration → sealed comparison → owner decision`.

The correction removes the optional development prerequisite. It does not waive product execution controls.
The user replaced the pending Apple submission task with this reconciliation. No Apple question was sent during that task.
No browser action followed that replacement, and this reconciliation does not require Apple sign-in.

## Calculations and current checks

The comparison revision is the October 18 source-ready entry revision, `e314651a4f5590f7aea19f678b5e8ad705c83521`.
Git reports 81 commits between that revision and the audit base.
Within `src/crewshal`, the full comparison diff contains only the `__version__` change from `0.15.11` to `0.27.30`.
This calculation concerns public production source. It does not inspect or reconstruct missing private candidates.

The frozen schedule still calculates 4 × 3 × 2 × 4 × 2 = 192 development units.
Its sealed shape calculates 4 × 6 × 3 × 4 × 2 = 576 units.
Their total is 768 planned units. This audit does not execute any unit or reduce those denominators.

| Fresh command at the audit base | Observed result |
| --- | --- |
| `rtk proxy env -u PYTHONPATH PYTHONDONTWRITEBYTECODE=1 .venv/bin/python -m unittest tests.acceptance.test_phase_2a tests.acceptance.test_phase_2b tests.acceptance.test_phase_2d tests.acceptance.test_phase_2d_core tests.acceptance.test_phase_2d_dispatch tests.acceptance.test_phase_2e tests.acceptance.test_phase_3a tests.acceptance.test_phase_3a_freeze tests.acceptance.test_phase3b_development_ledger` | Exit 0; 216 tests passed in 18.843 seconds. |
| `rtk proxy env -u PYTHONPATH PYTHONDONTWRITEBYTECODE=1 .venv/bin/python scripts/check_phase_3a_freeze.py` | Exit 0; 23 artifacts, 768 units, both execution flags false. |
| `rtk proxy git diff e314651a4f5590f7aea19f678b5e8ad705c83521..HEAD -- src/crewshal` | Exit 0; version declaration only. |

The frozen content digest remains `4bd188deb0089a79d018ed13b2fd2467927a53efc4d3d4e323f8cf43bdc892c0`.
The current baseline binds 1,391 tracked regular files.
The selected test list excludes Linux-specific modules. Linux qualification remains deferred, not passing.
These tests used the existing local project environment. No inference, guest, helper build, image, or provider request ran.
The documentary candidate passed whitespace, synchronized version/import, 23 local links, exact ten-file scope, and the frozen checker.
Scope verification preserves 1,384 tracked regular files outside the publication paths and all earlier handoff history.
Publication adds documentation and changes version metadata only. It does not claim a fresh installed-package or Linux qualification pass.

The environment reports RTK 1.2.0. Current local `turn_context` metadata identifies `gpt-6.1-sol`.
Required skills and MCP access were verified earlier in this unchanged session and reused.
The latest synthetic Jev preflight returned probability 0.97, confidence 0.94, reported cost 0, and latency 236 milliseconds.
Actual total billing remains unknown. Jev did not approve this plan or decide a test result.
Graph coverage generation is `2026-11-27T19:55:25Z`; selected evidence paths report matching metadata and no recorded issue.
Coverage is a best-effort signal. Exact snippets, document reads, and Git comparisons supply the material evidence.
One guessed ADR 0008 filename failed. The actual accepted ADR was then located and read completely.
One broad text-search output was truncated. Bounded exact records supplied the claims used here.

## Prompt audit

| Audit condition | Result in the next-session prompt |
| --- | --- |
| Product goal and exact runtime pair | Preserved. No third product adapter or model server enters the task. |
| Concrete next deliverable | One consolidated product qualification packet. No new readiness milestone. |
| Historical input burden | Current records and task-relevant source replace recursive developer-tool continuation reads. |
| Existing source and tests | Reused. New source work requires a reproduced product gap. |
| Operational limits | Existing scope-specific limits remain binding. No inferred Linux or quota approval. |
| Frozen evaluation | No byte changes, row selection, reordered results, or sealed exposure. |
| Unknown observations | Explicit admission requirements, never fabricated current identities. |
| Source-worker governance | No worker is needed for this preparation. Later worker rules remain intact. |
| Stop boundary | One reviewable packet or one specific missing capability. No return to parked research. |
| Completion claims | No promise of a finish date, savings, full containment, or product acceptance without evidence. |

The audit supports [ADR 0010](decisions/0010-product-first-completion.md) and the [next-session prompt](CREWSHAL-PRODUCT-FIRST-NEXT-SESSION-2026-11-29.md).
It is a Codex review of recorded requirements and fresh checks. It is not an independent provider review.
Private command, scope, and publication evidence resides in the session's separately owned reconciliation directory.
