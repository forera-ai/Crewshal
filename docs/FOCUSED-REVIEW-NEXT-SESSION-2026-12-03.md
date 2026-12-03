# Next session: R2 review of an existing project change

Date: 2026-12-03. Planning checkpoint: `0.29.1`. Source baseline: `f187f95a85363cb31d93ff1da68624af14e2fa82`.
Use the commit containing this prompt as the next session's starting checkpoint. Confirm its actual revision and dirty files.
The [focused route](DEVELOPMENT-PLAN.md#focused-route-to-practical-use--2026-12-03) defines scope and acceptance.
This prompt supplies no live submission, subscription, qualification, evaluation, merge, or release authority.

## Copy-ready instruction

Continue Crewshal with R2: review an existing project change through the current coordinator and installed CLI.
Start implementation after the mandatory skill and source-worker readiness checks. Do not replace implementation with another general planning audit.
Keep the feature freeze on unrelated work. Do not start R3 or repeat R1 as acceptance for R2.

Load the global Crewshal skill and apply the current AGENTS.md instructions.
Use verified Sol 6.1 for supervision and the owner's selected Inkling UD-Q8_K_XL for bounded Hermes implementation.
Verify actual local model identity, context, tools, approvals, and worker readiness before dispatch.
Do not reload a server, change a model, or use a paid implementation fallback automatically.
Preserve the consumed M2 and R1 attempts. Record new R2 task boundaries and attempt limits before dispatch.
Use one sequential worker with explicit file ownership. Tell the worker to preserve other changes.
Use one implementation attempt and at most two targeted corrections for each genuinely distinct, predefined source packet.
Do not reset failed packet limits by renaming the packet or starting another session.
Codex owns integration, independent acceptance checks, review, and publication.

Read the exact inputs below. Reuse accepted architecture and tested contracts.
Confirm graph project, generation, coverage, and current callers before source dispatch.
Implement the first bounded packet: honest review-only intake for an existing diff.
Keep repository identity, explicit base/head or dirty inclusion, scope, confirmed-model binding, and candidate provenance visible.
Use the existing state store. Add only the smallest compatible records needed for external-change provenance.
Keep original repository bytes intact. Refuse ambiguous, stale, changed, or out-of-scope inputs before dependent dispatch.

The current `review.prepare_review` requires a frozen implementation collection.
Its `_collection` helper verifies the run, attempt, captures, binding, and current candidate.
Do not synthesize those records to make a human-authored diff look like an agent implementation.
Do not invent terminal success, check results, approval, or `tree_stopped=True`.
Preserve the existing implementation-review contract and its regression cases.
Read schemas and consumers before selecting an external-change record extension.
If that extension requires a material architecture change, prepare the smallest concrete decision and preserve safe independent work.

After intake passes, connect one CLI review path to the same coordinator, role contracts, captures, and findings.
Give the reviewer a read-only candidate. Keep report writing under coordinator authority outside the source repository.
Do not apply fixes from the review command.
Split source ownership into small sequential packets when needed. Do not build a parallel review database or runtime loop.
Keep test fixtures at the external runtime boundary. Exercise actual coordination and storage rather than handcrafted success state.
Distinguish a review report from successful implementation validation. Missing tests remain not run or unavailable.
Bind findings to the exact candidate and actual reviewer identity. Preserve model judgment as judgment.

Finish all source checks before proposing a live action.
Prepare an exact one-review command against a public Crewshal diff, unless the owner supplies another target.
Propose the fixed range `f187f95a85363cb31d93ff1da68624af14e2fa82^..f187f95a85363cb31d93ff1da68624af14e2fa82` as the first target.
Keep the target independent of new uncommitted changes. This source diff is not a sealed evaluation task.
Bind required native controls and current profile evidence. Do not reuse R1's README allowance for this review.
Where admission is missing, present the concrete commands, scope, bounds, evidence, cleanup, and unknown subscription exposure.
Do not claim platform qualification or execute a model task without the required authority.
If live acceptance remains blocked, record R2 as pending and provide its exact continuation. Do not start R3.

## Acceptance checks

| Case | Required observation |
|---|---|
| Existing change intake | A fresh confirmed project and explicit diff produce an immutable, externally sourced review candidate through production code. No implementation collection is fabricated. |
| Input boundaries | Ambiguous revision, implicit dirty changes, symlink escape, excluded paths, and changed source produce explicit refusal or invalidation. Original dirty bytes survive. Reviewer writes are denied. |
| Binding integrity | Changed model, task, scope, base/head, candidate, reviewer configuration, or required authority cannot reuse stale approval or evidence. |
| Review collection | A deterministic external reviewer produces captured findings bound to the exact candidate. Forged, malformed, missing, or partial output cannot become a completed review. |
| Operational failures | Launch failure, timeout, cancellation, overflow, interrupted collection, and restart retain explicit outcomes without automatic replay. |
| Honest result | Findings, checks, limitations, identity, and unknown usage remain separate. A completed review does not certify unexecuted tests. |
| Regression and installation | Relevant portable coordinator, review, candidate, CLI, and qualification tests pass. Ruff, mypy, frozen-package checks, and fresh installed-package checks pass. Linux tests stay deferred. |
| Live and manual acceptance | One separately admitted native review captures actual identity and output. The owner can run the exact installed command and inspect its source-bound report. |

Select relevant existing portable modules after reading their platform requirements.
Use fresh temporary fixtures, network denial, and no provider credentials for deterministic acceptance.
Do not run broad test discovery or the Linux-specific modules.
Record exact commands, exit codes, environment, source revision, artifact digests, and limitations.
Do not mark R2 operationally complete from fixture success or a worker's report.

## Required inputs

Read these current sections first:

1. [AGENTS.md](../AGENTS.md) and `/Users/hamedprooshani/.codex/RTK.md`.
2. [HANDOFF.md](HANDOFF.md), current state through the R1 entry.
3. [DEVELOPMENT-PLAN.md](DEVELOPMENT-PLAN.md), focused route and original Phase 2D/2E acceptance sections.
4. [ARCHITECTURE.md](ARCHITECTURE.md) and [ADR 0002](decisions/0002-minimal-architecture.md).
5. [ADR 0007](decisions/0007-core-development-before-platform-qualification.md), [ADR 0009](decisions/0009-local-development-before-consolidated-linux-testing.md), and [ADR 0010](decisions/0010-product-first-completion.md).
6. [ADR 0011](decisions/0011-native-macos-execution.md), [ADR 0012](decisions/0012-supervised-native-pilot.md), and [MACOS-LIVE-TEST.md](MACOS-LIVE-TEST.md).
7. [SUPERVISED-PILOT-2026-12-03.md](SUPERVISED-PILOT-2026-12-03.md), its authority limits, failures, and consumed attempts.
8. [CREWSHAL-PRODUCT-GOAL-AUDIT-2026-11-29.md](CREWSHAL-PRODUCT-GOAL-AUDIT-2026-11-29.md), its original goals and unmeasured outcomes.

Inspect these source and test entry points through the graph, then read affected schemas and consumers:

- [review.py](../src/crewshal/review.py): `_collection`, `prepare_review`, `collect_review`, `resolve_review`, and `workflow_gates`.
- [integration.py](../src/crewshal/integration.py): `_prepare_runtime_attempt` and its public coordination callers.
- [runtime.py](../src/crewshal/runtime.py) and [claude.py](../src/crewshal/claude.py): role preparation and outcome normalization.
- [candidate.py](../src/crewshal/candidate.py): candidate preparation, freezing, and source preservation.
- [cli.py](../src/crewshal/cli.py): installed user entry points.
- [test_phase_2d_core.py](../tests/acceptance/test_phase_2d_core.py) and [test_phase_2e.py](../tests/acceptance/test_phase_2e.py): existing production integration fixtures.

## Evidence carried into the session

The planning audit used Verify evidence for graph project `Volumes-X10Pro-Crewshal`.
Generation: `2026-12-03T01:08:37Z`. Coverage metadata recorded at `2026-12-03T01:31:57Z`.
Selected source paths matched coverage metadata without recorded gaps. This signal does not prove complete coverage.
The review-function query returned all twelve results with no further page. Exact snippets confirmed `_collection` and `prepare_review` requirements.
The existing runtime-contract trace identified integration and review callers. Contract preparation returns data; it does not launch a process.
The native R1 runner remains a separate diagnostic path. Do not treat it as the missing full coordinator bridge.
The existing Linux request guard and strict normalization limits belong to their current profile. Preserve them during native adaptation.
Recheck source freshness and relevant call directions next session. Pass explicit findings and coverage to the worker.
Use direct source fallback for stale, partial, missing, or excluded graph evidence.

## Closure

Stop workers before independent review. Resolve blocking findings and rerun checks affected by changes.
Report source acceptance and live acceptance separately. Keep R2 pending if a required operational condition remains unavailable.
Update README, CHANGELOG, HANDOFF, the next prompt, and synchronized package versions for the actual result.
Commit the exact checkpoint and push the current branch under standing authority. Preserve all dated history and frozen evaluation bytes.
Stop after publication. Do not begin bug-fix or feature implementation in this session.
