# R2 bounded manual acceptance

Date: 2026-12-05. Actual run package: `0.30.1`. Documentary checkpoint: `0.30.2`.
Source revision during the run: `668dd4defceb03ae19e48dfc1e428dadde2a9e34`.
Milestone: independently read back the owner's completed limited manual review and record its actual acceptance boundary.
This checkpoint changes documentation and literal package metadata only.
It adds no runtime behavior, model submission, worker dispatch, or additional permission.

## Accepted scope

The owner invoked the [December 5 manual command](R2-MANUAL-TEST-NEXT-SESSION-2026-12-05.md) and supplied its completed result.
The retained output is `/private/tmp/crewshal-review-r2-003`.
It reports `review_completed_limited`, native exit `0`, one wrapper launch, and a final approval judgment with no findings.
Independent readback passed the source, snapshots, artifact, configuration, and coordinator checks required by that prompt.
This passes the bounded R2 manual review requirement under the explicitly admitted limited native profile.
Unknown resolved identity does not invalidate this admitted mode. It remains unknown and supplies no independent-provider acceptance.

Approval applies only to this historical R1 comparison:

| Binding | Verified value |
| --- | --- |
| Base | `b36e7549b8bcbec56331e2f6aa98f6fda83c0c7e` |
| Head | `f187f95a85363cb31d93ff1da68624af14e2fa82` |
| Changed paths | 13 |
| Complete diff | 82,379 bytes |
| Diff SHA-256 | `37eacb08bdbcfac1e52bba81a283e7169b229c5e3d93cc1fba1bc28c4b7ca7aa` |
| Full base/head snapshots | 1,414 / 1,418 files |

The model judgment does not approve current R2 source, the entire project, implementation validation, or application of any patch.
The coordinator retains `checks_status: not_run`, `platform_qualified: false`, and `execution_allowed: false`.
The accepted architecture remains one local Python coordinator, versioned records, SQLite state, passive discovery, and the Codex/Claude Code adapters.
This demonstration exercises external-change intake and Codex review. It does not exercise live Claude role reversal, implementation validation, or repeated-task savings.

## Independent readback

Fresh production Git capture matched the exact range, repository identity, complete diff, and both full snapshot manifests.
Captured snapshot bytes and modes remained unchanged. The original checkout and logical index were clean before documentary recording.
A pre-run raw-index digest was not independently retained. No additional raw-index byte-identity claim follows.
The fresh Git comparison completed in 12.219 seconds.

Readback verified all six SQLite record kinds and their payload digests: project, task, external source, run, attempt, and external capture.
It also verified project/task bindings, all five content-addressed artifacts, actual policy/schema/configuration digests, and installation-file metadata.
The review attempt is completed with process exit `0`; no active lease remains.
The run remains `frozen`. No implementation verdict, collection, approval, or project-check evidence was fabricated.

The captured stream contains six JSONL events, including one thread start, one turn start, one command start, two item completions, and one turn completion.
It shows this passive inspection with exit `0`:

```text
/bin/zsh -lc "rtk proxy sed -n '1,240p' src/crewshal/candidate.py"
```

The final structured judgment is:

```json
{"decision":"approve","findings":[]}
```

The 1,136-byte stderr capture contains nonfatal denied PATH-alias, system-skill, and model-cache writes.
Those warnings remain retained. They caused no permission broadening or hidden fallback.
The successful invocation retains the global write denial and the narrow nonsecret installation-file data exception.

## Preserved evidence and limits

| Artifact | SHA-256 |
| --- | --- |
| Result | `41644d76a30a613ea0d7b6858971771044bd4a7ef42739f8f96c3dc055a14a71` |
| Intent | `0e818721bda6b35dfdc5d7d3dd67eab70458ab50606ba9afc7cfa3140d5670c4` |
| Native stdout | `87a8cccca525d24c3f3ca321843828811a4d0d2891bf092cd00412df5689ac60` |
| Native stderr | `3488f3fbc33a9ffa93b273aaf56fa2282efde3063f5e0336060caae2dd9e493c` |
| Policy | `156a73d5331409181a98113989bfc5f996664b215a07d09e33ed13d9ed9d5f0e` |
| Response schema | `6ffb762ccb0a5752d45c9f84da2cad94b456443eb081630e58a51f3796e371eb` |
| Request | `74219242e054d97044ae03143746b6b9b40a9af400c9cd5177e5868de1d864c3` |

The native executable/version and configured OpenAI/`gpt-6.1-sol` selection remain captured separately from unknown actual resolved provider/model identities.
Runtime-reported counters are 84,002 input tokens, 40,576 cached input tokens, 210 output tokens, 143 reasoning output tokens, and zero cache-write input tokens.
These are separate reported counters. Do not add them or infer financial usage from them.
Actual billing and subscription accounting remain unknown.

The wrapper duration was 77.039 seconds. The capture observation recorded 64.348 seconds with preparation and confirmation timing included.
Neither value is an isolated model-runtime measurement.
Host reads, network access, native credential handling, and full descendant ownership remain unqualified or unknown.
The required twenty-case, two-run native qualification was not performed.
Provider independence, comparative savings, general product readiness, and release readiness remain unproven.

Outputs `crewshal-review-r2-001` and `crewshal-review-r2-002` remain preserved as the earlier refusal and native-startup failure.
Output `crewshal-review-r2-003` remains the successful limited review capture. No automatic replay occurred during readback or this checkpoint.
All consumed source-worker turns, frozen evaluation bytes, planned rows, historical charges, and unknown outcomes remain preserved.
Keep R3, Linux operations, evaluation, custody, merge, deployment, package release, and unrelated features closed in this checkpoint.
Use the [continuation prompt](R2-AFTER-MANUAL-ACCEPTANCE-NEXT-SESSION-2026-12-05.md) for the next separate session.
