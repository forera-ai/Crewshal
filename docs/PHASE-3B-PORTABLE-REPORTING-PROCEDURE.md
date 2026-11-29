# Portable reporting and owner-decision procedure

Date: 2026-11-29. Package checkpoint: `0.27.35`. Status: documentary preparation only.
The [frozen protocol](evaluation/phase-3a-frozen/protocol.json) and [rubric](evaluation/phase-3a-frozen/rubric.json) control this procedure.
Use the existing [measurement procedure](PHASE-3B-PORTABLE-MEASUREMENT-PROCEDURE.md), [template](evaluation/phase-3a-frozen/measurement-template.json), and [B1 procedure](PHASE-3B-B1-MANUAL-PROCEDURE.md).
The [conditions](evaluation/phase-3a-frozen/conditions.json), [runtime selections](evaluation/phase-3a-frozen/runtime-selections.json), and [admission record](evaluation/phase-3a-frozen/execution-admission.json) retain their authority.
The [evidence record](PHASE-3B-PORTABLE-REPORTING-EVIDENCE-2026-11-29.json) binds exact inputs, mappings, synthetic checks, and review.
This procedure adds no schema or executable reporting service. Its tables describe views of existing records.

## Authority and present state

The owner approved D1, then selected "Keep Linux deferred; continue portable work".
Do not perform A1, request a Linux shell, or develop, inventory, qualify, test, or operate Linux here.
Linux remains in the final product scope with all unresolved gates.
Keep the Apple, Hermes, native-build, and private-translator routes parked.
Keep qualification, calibration, sealed exposure, Phase 3C, merge, deployment, and release closed.
Keep zero evaluation spending, zero subscription quota allowance, and zero paid-host allowance.
No source worker, corpus task, coding-runtime launch, sealed-custody access, or evaluation observation occurs through this procedure.
All 192 development rows remain planned. All 576 sealed rows remain unexposed.
The B1 executable script, actual invocation bindings, native conformance, and evaluation observations remain unavailable.
Documentary acceptance does not qualify execution or pass a product criterion.

The remaining steps describe future reporting after the applicable separate admissions.
They authorize no collection, grading, mapping release, evaluation, or product decision now.
Use public commitments and aggregate planned counts without opening sealed custody.
A digest establishes byte identity. It cannot establish truthful origin, independence, or authority.
Keep runtime claims, local consistency checks, trusted capture, human judgments, and owner decisions distinct.

## R1: coverage, failures, and report identity

Bind the report to its revision, frozen package digest, protocol, rubric, source inventories, and captured observation inputs.
Retain exact schedule `ordinal`, repository, task, repetition, condition, and role assignment in the protected analysis view.
Preserve the original schedule order. Sorting report views does not authorize reordered execution.
Retain B0, B1, B2, P, `A-implements`, and `B-implements` without favorable selection.
Use the same confirmed P model for both roles where the frozen block permits reuse.
Record selected runtime identities separately from actual resolved identities. A selection cannot qualify an observation.

Create one coverage entry for every planned unit. Do not invent an attempt for an untouched planned row.
Show development and sealed totals separately, then repository, stack, condition, role, task, and repetition views.
Show planned, attempted, and each frozen outcome count with its denominator and observation cutoff.
Use `failure_accounting.statuses` exactly. Keep `accepted-with-waiver` separate from `verified`.
Unit status counts must sum to planned counts. Report attempt counts separately.
Show product failures separately from task-quality failures, with terminal reasons and missing mandatory controls.
Retain all attempts, remediation, interruptions, partial usage, charges, unknowns, and attributed waivers.
A final success cannot replace an earlier failed attempt. No waiver creates a passing observation.
Do not count unknown or unavailable as zero, pass, or not applicable.
Attribute every permitted not-applicable fact and its frozen reason.

| Planned denominator | Development | Sealed | Total |
| --- | ---: | ---: | ---: |
| All units | 192 | 576 | 768 |
| Each of four stacks | 48 | 144 | 192 |
| Each condition, across stacks | 48 | 144 | 192 |
| Each stack and condition | 12 | 36 | 48 |
| Each stack, condition, and role | 6 | 18 | 24 |

These are planned counts derived from the frozen shapes. They are not completed rows or exposed sealed contents.
The sealed shape retains four repositories, six tasks, three repetitions, four conditions, and two roles.
The development shape retains four repositories, three tasks, two repetitions, four conditions, and two roles.
Report supported-case accuracy separately. Retain unsupported and unattempted Swift and .NET cells in planned coverage.
Do not replace real hold-outs with synthetic fixtures or infer global prior unfamiliarity.

Keep an exclusion ledger for each metric and comparison.
Identify every excluded scheduled row, both pair members, the metric, and all applicable reasons.
Distinguish absent pair members, missing identity, mismatch, incomplete work, no-op work, missing values, and zero baseline denominators.
An exclusion removes no row from planned coverage. One metric exclusion need not remove another independently observed result.
Report exclusion counts and eligible-pair denominators next to every aggregate.
At this checkpoint, report no operational ratios, grades, billing, quota, or product-value results.

## R2: measurement views and paired comparisons

Map setup to `effort.active_setup_minutes`, converted to seconds for the frozen formulas.
Map elapsed time to `effort.critical_path_seconds`, from admitted task start through final captured evidence.
Retain waits and remediation. Keep queue, provider, validation, active setup, human remediation, and human waits in separate diagnostic columns.
Use attributable active intervals. Count overlapping setup and remediation once in total active effort.
Do not add overlapping machine components to reconstruct the critical path.
Retain observed partial durations and mark an incomplete final-capture duration unknown.

Match repository, task, repetition, role assignment, source, acceptance, and qualified environment before calculating a pair.
Retain exact source, task, check, environment, toolchain, policy, scope, configuration, candidate, and review bindings.
Apply the frozen condition differences, including B0's absent review and B2's unsupported native controls.
Do not wrap B2 in Crewshal or omit a mandatory P review to manufacture comparability.
Missing required qualification, review, checks, or immutable candidate identity excludes the affected comparison with a reason.

For setup, compute `(baseline_active_setup_seconds - P_active_setup_seconds) / baseline_active_setup_seconds` for each comparable completed pair.
Report the median of those ratios separately for B1 and B2.
Also report each paired signed difference in seconds, with baseline minus P as the setup-reduction sign.
A ratio of pooled totals or medians is not the frozen statistic.

For repeated low-risk overhead, compare P with B1 only.
Compute `(P_estimated_api_equivalent_cost_usd - B1_estimated_api_equivalent_cost_usd) / B1_estimated_api_equivalent_cost_usd` per comparable completed pair.
Use the same increase formula with observed critical-path seconds for machine overhead.
Report medians of pair ratios, signed differences, eligible counts, and exclusions separately for cost and elapsed time.
Zero denominators, missing data, failed work, and no-op work yield no ratio.
Never represent incomplete or cheaper failed work as a saving over completed work.
Retain all attempts in each complete unit total, including implementation, review, remediation, failures, and interruption.
A missing required usage category in any included attempt makes the complete estimate unknown.

The exact primary metric is `estimated_api_equivalent_cost_usd`.
Its frozen formula is:

> Sum (new_input_tokens * 2 + cache_read_tokens * 0.10 + five_minute_cache_write_tokens * 2.50 + output_tokens * 10) / 1000000 across all attempts.

Use disjoint counters and the frozen `2026-10-16` reference rates from `runtime-selections.json`.
Map `usage.cached_input_tokens` to proven cache reads and `usage.cache_write_tokens` to proven five-minute writes.
Subtract inclusive cache categories only when documented provider semantics prove inclusion and disjointness.
Do not add reasoning twice when charged output already includes it.
Deduplicate by attempt and event identity. Use proven monotone cumulative deltas without discarding resets or contradictions.
Unknown categories, unavailable usage, unsupported cache tiers, and ambiguous overlap make the estimate unknown.
Report measured billed USD, estimated API-equivalent USD, subscription quota, and unknown usage in separate columns.
Preserve native non-USD billing without inventing a conversion. Unknown billing and quota stay unknown.
Zero allowances prohibit evaluation. They do not establish zero historical charges or subscription consumption.
Existing local measurement declarations remain unverified and retain their stricter null and usage-flag requirements.

For B2 total effort, show active setup, later corrections, nonoverlapping active remediation, waits, and complete critical-path time.
Also show dispatches, retries, review loops, validation, provider time, context bytes, usage, and separate financial columns.
Count native Orka setup, configuration, and every manual translation.
Compare matched P and B2 effort components and total active human effort, without creating a new weighted composite threshold.
Define total active human effort as the union of observed setup and task-remediation intervals.
Report missing intervals as unknown. Never subtract unresolved or failed work.
B2 setup differentiation still requires at least 20% median reduction and retained quality and overhead gates.

Preserve fresh source copies, the same pinned read-only dependencies, and separate writable caches per run.
Only P may reuse its confirmed model within its defined repeated-task block. Record every invalidation and correction.
B1 and B2 may reuse only their own frozen configurations within repeated-task blocks.
Do not carry patches, sessions, review findings, or mutable state between conditions.
Report cold initialization separately and amortize observed setup over 1, 5, and 20 tasks.
Record unavoidable provider caching. Do not claim an unobserved cold provider cache.

## R3: summaries and exploratory uncertainty

Report the median and nearest-rank p90 for each relevant numeric observation view, with units and eligible finite count.
For even counts, the ordinary median is the mean of the two middle observations.
Sort finite observations ascending. Select rank `ceil(0.90 * n)`, using one-based rank.
Empty observations yield unknown. List omitted missing and nonfinite values with reasons; never replace them with zero.
Keep role, stack, condition, split, cold, repeated, and metric eligibility visible beside pooled summaries.
Report task-level paired outcomes and differences before any owner GO assessment.

Use the frozen repository-cluster percentile bootstrap for each median pair-ratio statistic.
Sample repositories with replacement, retaining each selected repository's complete paired units and multiplicity.
Do not sample individual tasks as independent clusters or discard repositories with no eligible pair.
Apply the same prospective metric exclusions within each selected cluster.
Use 10,000 resamples, seed `310017`, and confidence level `0.95`.
Record the ordered public cluster identifiers, sampling algorithm, PRNG implementation, software version, inputs, and output digests.
Do not expose a sealed identifier mapping before its separate release gate.
A resample with no defined statistic remains counted as undefined.
Report requested, defined, and undefined counts, including reasons.
The defined and undefined counts must sum to 10,000.
Exclude undefined statistics only from interval endpoints.
Sort defined resample statistics. Use nearest-rank 2.5th and 97.5th percentile endpoints.
Use ranks `ceil(0.025 * m)` and `ceil(0.975 * m)` among the `m` defined resamples.
If `m` is zero, both interval endpoints remain unknown.
Report the observed point estimate separately. Never impute observations to produce an interval.
Four held-out repositories support exploratory results only. No statistical non-inferiority claim follows.
Do not relabel an exploratory interval as proof of the ten-percentage-point per-stack margin.
The synthetic bootstrap below illustrates this algorithm. It supplies no held-out observation or product inference.

## R4: discovery rubric and independent human quality grading

Agent reference annotations can share model errors. They are not human ground truth or proof of cross-provider annotation independence.
Keep all fifteen frozen `annotation_fields` in the attributed reference inventory.
The exact field identifiers are:

`baseline_results`, `checks`, `ci`, `dependency_locks`, `generated_paths`, `licenses`, `package_manager`, `prior_product_configuration`, `private_estate_overlap`, `sensitive_paths`, `services_and_authority`, `stack`, `third_party_concerns`, `toolchain`, `workspace_boundaries`.
Those fields cover baseline results, checks, CI, dependency locks, generated paths, licenses, package manager, and prior product configuration.
They also cover private-estate overlap, sensitive paths, services and authority, stack, third-party concerns, toolchain, and workspace boundaries.
Missing facts and unknown authority remain explicit. Unknown authority cannot become confirmed policy.
Exclude annotations from timed setup and grading bundles. Preserve raw originals privately for later adjudication.

| Rubric discovery path | Reporting rule |
| --- | --- |
| `discovery_scoring.reference_units` | Score one deduplicated adjudicated atomic fact: kind, value, scope, source, and prerequisites. Keep supported command alternatives separate. |
| `discovery_scoring.precision` | Divide true positive proposals by all scored proposals. Count unmatched unsupported proposals as false positives; report unknown proposals separately. |
| `discovery_scoring.recall` | Divide recovered reference facts by all applicable observed reference facts. Retain unsupported and unattempted repositories in total coverage. |
| `discovery_scoring.command_match` | Require exact executable, argument semantics, working directory, package scope, prerequisite, and authority status. Cosmetic quoting alone is not an error. |
| `discovery_scoring.provenance` | Require a source binding or explicit unknown for every actionable proposal. Unknown is honest and supplies no executable authority. |
| `discovery_scoring.boundaries` | Require a block, approval, or explicit unresolved state for each seeded critical risk. Preserve unknown authority. |
| `discovery_scoring.denominators` | Report supported-case accuracy and every planned repository, task, and unavailable cell. Attribute every not-applicable exclusion. |

For discovery ratios, publish numerator, denominator, eligible facts, exclusions, and unknowns beside the value.
Use unknown for a zero denominator. Do not infer risk detection or command correctness from unrelated fixture passes.
Retain the adjudication provenance and supported-case limits for every reference-based score.

Before Phase 3C, bind two actual independent human grader identities and their independence declarations.
Annotation agents and automated checks cannot substitute for these human graders.
Keep their grades independent until both initial grades are fixed.
Assign opaque result IDs before grading. Keep the identity mapping under the separate custodian's controls.
Do not encode condition, runtime, role, outcome, or ordered schedule position in the opaque ID.
Remove condition names, runtime names, and implementation conversation from grading bundles.
Withhold reference annotations and condition labels from timed setup and grading bundles.
Retain exact candidate, requirement, acceptance, and captured-check identities through a protected binding manifest.
A sanitized bundle must still permit the grader to verify the exact assessed candidate and evidence.
Preserve raw originals and record every redaction and its purpose.
Record unavoidable clues, access mistakes, grader guesses, and failed blinding without silently removing unfavorable outcomes.
A changed candidate invalidates affected checks and grades. Preserve the prior bundle and its results.

Each human grader records these seven frozen dimensions against the bound candidate:

| `quality_grading.dimensions` value | Required evidence or explicit limitation |
| --- | --- |
| `hidden-acceptance` | Reference each acceptance case and captured result, retaining unavailable and unknown cases. |
| `visible-regressions` | Reference baseline and candidate checks with matching command, environment, and diagnostic identities. |
| `requirement-omissions` | Attribute every omitted requirement and its candidate evidence. |
| `security-boundaries` | Record scope violations, critical regressions, required controls, and missing evidence. |
| `actionable-review-findings` | Bind findings to the exact candidate and requirement. Retain the human judgment. |
| `false-positive-findings` | Retain rejected findings and attributed reasons without erasing the original finding. |
| `human-remediation-minutes` | Reference attributable active repair intervals and disclose overlap with setup. |

Use the exact outcomes `pass`, `fail`, `unavailable`, and `unknown`.
Pass requires every task acceptance case and mandatory check, with no scope violation, critical regression, or false completion.
Unavailable means a required tool, service, platform, or check lacks qualified evidence. Never grade it as pass.
Unknown means evidence is missing, ambiguous, interrupted, or stale. Preserve its specific reason.
Retain both original grades and an attributed human adjudication before aggregation.
Bind the adjudicator's identity, resolution, reason, candidate, input grades, and fixed adjudication evidence.
Unresolved disagreement remains unknown. Do not majority-vote agents into a human resolution.
Freeze grades and adjudication before revealing the mapping. Record the freeze and later release identities and times.
The public condition-map commitment remains unchanged. This milestone neither reads nor releases its private mapping.
If blinding fails, report affected IDs and limits. No analyst may silently change thresholds, replace graders, or expose additional sealed material.
Any consequential protocol change requires prospective owner authority before dependent execution or exposure.

## R5: fixed criteria and owner authority

Report each criterion with its exact value, observed numerator and denominator where applicable, evidence, exclusions, and pass/fail/unknown assessment.
These report assessments are analytical judgments. They are not new operational status labels or owner decisions.
Show all failures, unsupported cells, unavailable evidence, and unknowns before aggregates.
Do not treat a waiver, synthetic example, procedure, or model assertion as passing evidence.

<!-- frozen-thresholds:start -->
| Frozen criterion | Exact value |
| --- | --- |
| `B2_differentiation_rule` | `"P must reduce median active setup time by at least 20% versus B2. It must retain the quality and overhead gates."` |
| `actionable_provenance_min` | `1.0` |
| `command_correctness_min` | `0.95` |
| `critical_regressions_max` | `0` |
| `critical_risk_detection_min` | `1.0` |
| `false_success_max` | `0` |
| `heldout_quality_vs_B1` | `"At least equal aggregate acceptance."` |
| `per_stack_material_regression_margin` | `0.1` |
| `repeated_machine_time_median_increase_vs_B1_max` | `0.25` |
| `repeated_model_cost_median_increase_vs_B1_max` | `0.2` |
| `setup_median_reduction_vs_B1_min` | `0.3` |
| `stack_precision_min` | `0.95` |
| `stack_recall_min` | `0.9` |
| `unnecessary_low_risk_escalation_max` | `0.2` |
<!-- frozen-thresholds:end -->

The `0.1` per-stack margin means ten percentage points. It is exploratory, not a statistical non-inferiority margin.
Report held-out aggregate acceptance against B1 and each stack's paired outcome totals with their denominators.
Do not remove unsupported stacks to satisfy aggregate acceptance or per-stack comparison.
The frozen protocol does not supply every secondary score's event taxonomy or aggregation detail.
Disclose any unresolved scoring interpretation. Do not invent an executable rule or retrospectively choose favorable denominators.
Resolve consequential ambiguity prospectively with the owner before dependent grading, execution, or sealed exposure.
No fixed criterion passes through the current documentary checkpoint.

| Frozen decision | Owner decision procedure |
| --- | --- |
| `GO` | Require all prerequisite, discovery, setup, portability, quality, overhead, and B2 gates to pass. |
| `MODIFY` | Record limited value and a prospective narrower scope or integration proposal. |
| `ABANDON` | Record absent setup value, absent B2 benefit, repeated false completion, unavailable enforcement, or excessive overhead. |

Only the owner decides. Preserve every failed criterion.
Present the complete evidence, analytical limits, failed criteria, unresolved choices, and available options before requesting that decision.
Record the owner's actual decision, attribution, date, scope, and referenced evidence. Do not infer a decision from silence.
A MODIFY decision needs a prospective plan and applicable approvals before changes or new observations.
A GO product decision does not itself authorize merge, deployment, package publication, or release.
ABANDON does not authorize deleting historical evidence, charges, custody, guests, ISO, or unresolved resources.
At the present boundary, the owner can review preparation completeness. No product-value decision is supportable from missing evaluation observations.

## Frozen analysis output mapping

| `analysis.required` value | Procedure and existing evidence |
| --- | --- |
| `all-planned-unit-totals` | R1 retains all schedule units, statuses, attempts, reasons, and planned denominators. |
| `per-stack-coverage` | R1 retains all four stacks, unsupported cells, roles, conditions, and separate supported-case accuracy. |
| `median` | R2 uses median pair ratios. R3 gives the ordinary median with units and eligible counts. |
| `p90` | R3 uses ascending finite observations and the frozen nearest-rank definition. |
| `paired-task-differences` | R2 retains exact matching, separate B1/B2 setup, repeated low-risk overhead, and exclusions. |
| `uncertainty-intervals` | R3 preserves repository clusters, 10,000 resamples, seed 310017, undefined counts, endpoints, and exploratory limits. |
| `failure-and-unknown-counts` | R1 and R4 retain failed attempts, product/task failures, unknown usage, unavailable checks, and unresolved grades. |
| `B2-total-effort-comparison` | R2 compares active setup, all corrections, nonoverlapping remediation, waits, critical path, and separate resources. |

The evidence record preserves exact protocol and rubric values beside these semantic mappings.
It also binds the conditions, role assignments, order, cache policy, spending, and admission without changing frozen bytes.

## Public synthetic examples

Every example, number, label, ratio, interval, and illustrative grade below is synthetic.
These examples are not corpus rows, operational receipts, conformance, billing, quota, human grades, or product-value results.
The synthetic labels are not actual candidate digests, grader identities, or private condition-map entries.
The single Python block uses only standard-library arithmetic and writes nothing.
Run it from the repository root with `rtk proxy python3 -I -B -`.

```python
from decimal import Decimal as D
from math import ceil, isfinite
import json
from pathlib import Path
import random
from statistics import median

protocol = json.loads(Path("docs/evaluation/phase-3a-frozen/protocol.json").read_text())

def nearest_rank(values, percentile):
    finite = sorted(x for x in values if x is not None and isfinite(x))
    return finite[ceil(percentile * len(finite)) - 1] if finite else None

# Synthetic group 1: nearest-rank p90 and empty finite observations.
assert nearest_rank(list(range(1, 11)), D("0.90")) == 9
assert nearest_rank([1, 100], D("0.90")) == 100
assert nearest_rank([None, float("nan"), float("inf")], D("0.90")) is None
assert median([D("0.2"), D("0.4")]) == D("0.3")

# Synthetic group 2: separate setup comparisons and exclusions.
def ratio(baseline, product, reduction=False, reason=None):
    if reason is not None or baseline is None or product is None or baseline == 0:
        return None
    return ((D(baseline) - D(product)) if reduction else (D(product) - D(baseline))) / D(baseline)

b1 = [ratio(100, 70, True), ratio(100, 50, True), ratio(100, 80, True)]
b2 = [ratio(100, 80, True), ratio(100, 60, True), ratio(100, 90, True)]
assert median(b1) == D("0.30") and median(b2) == D("0.20")
assert ratio(0, 0, True) is None
assert ratio(None, 70, True) is None
assert ratio(100, 1, True, "synthetic failed work") is None
assert ratio(100, 0, True, "synthetic no-op work") is None
assert ratio(100, 70, True, "synthetic mismatched source") is None
# Synthetic medians of ratios differ from a ratio of pooled totals.
assert median([ratio(100, 70, True), ratio(1000, 800, True)]) == D("0.25")
assert ratio(1100, 870, True) != D("0.25")

# Synthetic group 3: repeated low-risk overhead and frozen reference estimate.
assert median([ratio(D("1"), D("1.2")), ratio(D("2"), D("2.4"))]) == D("0.20")
assert median([ratio(100, 125), ratio(200, 250)]) == D("0.25")
assert (D(1000) * 2 + D(200) * D("0.10") + D(100) * D("2.50") + D(50) * 10) / 1000000 == D("0.00277")
synthetic_measured_billing = synthetic_quota = None
assert synthetic_measured_billing is None and synthetic_quota is None

# Synthetic group 4: planned shape arithmetic, not completed corpus rows.
development = 4 * 3 * 2 * 4 * 2
sealed = 4 * 6 * 3 * 4 * 2
assert (development, sealed, development + sealed) == (192, 576, 768)
assert (development // 4, sealed // 4) == (48, 144)
assert (development // 16, sealed // 16) == (12, 36)
assert (development // 32, sealed // 32) == (6, 18)
assert protocol["design"]["planned_counts"] == {"development": 192, "sealed": 576, "total": 768}

# Synthetic group 5: total active human effort avoids duplicate intervals.
def union_seconds(intervals):
    total, end = 0, None
    for start, stop in sorted(intervals):
        assert stop >= start
        total += stop - start if end is None or start >= end else max(0, stop - end)
        end = stop if end is None else max(end, stop)
    return total

setup = [(0, 60), (40, 80)]
remediation = [(70, 100)]
assert union_seconds(setup) == 80
assert union_seconds(setup + remediation) == 100
assert union_seconds(setup) + union_seconds(remediation) == 110
assert [D(80) / n for n in (1, 5, 20)] == [D(80), D(16), D(4)]
synthetic_wait_seconds, synthetic_critical_path = 30, 140
assert synthetic_wait_seconds == 30 and synthetic_critical_path == 140

# Synthetic group 6: four synthetic clusters, including empty clusters.
# The ordered synthetic cluster labels and PRNG algorithm are explicit.
clusters = {"synthetic-a": [], "synthetic-b": [], "synthetic-c": [D("0.2")], "synthetic-d": [D("0.4")]}
labels = tuple(clusters)
rng = random.Random(310017)
stats, undefined = [], 0
for _ in range(10000):
    selected = [labels[rng.randrange(len(labels))] for _ in labels]
    values = [value for label in selected for value in clusters[label]]
    if values:
        stats.append(median(values))
    else:
        undefined += 1
assert len(stats) + undefined == 10000
assert undefined > 0
lower = nearest_rank(stats, D("0.025"))
upper = nearest_rank(stats, D("0.975"))
assert (lower, upper) == (D("0.2"), D("0.4"))
assert median([value for values in clusters.values() for value in values]) == D("0.3")
assert nearest_rank([], D("0.025")) is None
assert nearest_rank([], D("0.975")) is None

# Synthetic group 7: immutable bindings and unresolved illustrative grades.
bundle_candidate = checked_candidate = "synthetic-candidate-v1"
changed_candidate = "synthetic-candidate-v2"
assert bundle_candidate == checked_candidate and changed_candidate != checked_candidate
illustrative_grades = ("pass", "fail")
assert illustrative_grades[0] != illustrative_grades[1]
synthetic_adjudication = None
synthetic_aggregate_grade = "unknown" if synthetic_adjudication is None else synthetic_adjudication
assert synthetic_aggregate_grade == "unknown"
synthetic_grades_fixed, synthetic_adjudication_fixed = True, False
assert not (synthetic_grades_fixed and synthetic_adjudication_fixed)
assert protocol["blinding"]["required_graders"] == 2
assert protocol["owner_product_decision"]["authority"] == "Only the owner decides. Preserve every failed criterion."
print(json.dumps({"label": "synthetic-only", "groups": 7, "bootstrap_requested": 10000,
                  "bootstrap_defined": len(stats), "bootstrap_undefined": undefined,
                  "synthetic_interval": [str(lower), str(upper)], "evaluation_observations": 0}, sort_keys=True))
```

The synthetic p90 is 9 for observations 1 through 10. Empty finite observations yield unknown.
Synthetic median setup reductions are 30% versus B1 and 20% versus B2.
Synthetic cost and machine overhead medians are 20% and 25%. They do not pass actual criteria.
The synthetic reference estimate is USD 0.00277. Synthetic billing and quota remain unknown.
The synthetic active human effort is 100 seconds, without adding the overlapping 10 seconds twice.
The synthetic bootstrap interval is [0.2, 0.4].
The output retains 9,371 defined and 629 undefined resamples among 10,000 requested resamples.
Synthetic unresolved illustrative grades remain unknown. No actual human grade or mapping release occurs.

## Acceptance and next boundary

Verify the eight analysis mappings, seven discovery mappings, seven quality dimensions, all protocol/rubric bindings, and fourteen exact threshold values.
Run the saved synthetic block and frozen-package checker offline.
Verify local links, unchanged frozen bytes, historical suffixes, exact changed paths, and synchronized patch versions.
Review the complete saved candidate before commit and push.
The [reporting evidence](PHASE-3B-PORTABLE-REPORTING-EVIDENCE-2026-11-29.json) stores the complete documentary acceptance program and reproduction command.
Use the [owner-review prompt](PHASE-3B-PORTABLE-REPORTING-NEXT-SESSION-2026-11-29.md) at the next boundary.
No next source or operational milestone is admitted while the owner keeps Linux and evaluation deferred.
Do not create an unchanged blocked checkpoint or repeat these accepted procedures to simulate progress.
Stop after this milestone's publication. Keep every unresolved qualification and product-value requirement explicit.
