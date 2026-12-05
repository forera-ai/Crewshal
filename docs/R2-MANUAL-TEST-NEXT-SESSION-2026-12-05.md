# R2 manual native review test

Date: 2026-12-05. Package checkpoint: `0.30.1`.
Milestone: inspect one limited native review through the installed command.
R2 source verification does not complete this manual acceptance.

## Exact operator command

Use the existing macOS arm64 checkout and native Codex `0.167.0` with an existing ChatGPT CLI login.
The command uses the original native authentication context. Do not copy or inspect credentials.
The original `CODEX_HOME/installation_id` must already be an owned regular file, mode `0644`, with one hardlink.
The launcher inspects only its metadata. It refuses missing, unsafe, or changed metadata before a review submission.
The output directory must not exist. Use another new name if an earlier attempt already owns that path.
Do not treat an interrupted or failed attempt as permission for automatic replay.

```bash
rtk proxy /Volumes/X10Pro/Crewshal/.venv/bin/crewshal review /Volumes/X10Pro/Crewshal --base b36e7549b8bcbec56331e2f6aa98f6fda83c0c7e --head f187f95a85363cb31d93ff1da68624af14e2fa82 --dirty-policy exclude --scope-changed --interactive --supervised-review --accept-subscription-usage --output /tmp/crewshal-review-r2-003
```

The command captures the complete historical source before it asks for fact decisions.
Confirm facts which you can verify. Reject unknown or unsupported proposals when appropriate.
A confirmed command fact does not cause this review to execute that command.
Unresolved facts prevent a native submission. The original checkout and its dirty bytes remain excluded from the captured comparison.

The selected comparison contains 13 changed paths and 82,379 diff bytes.
This first intake path accepts complete 40-character Git commit IDs. SHA-256 Git repositories remain unsupported.
Its complete diff SHA-256 is `37eacb08bdbcfac1e52bba81a283e7169b229c5e3d93cc1fba1bc28c4b7ca7aa`.
The command preserves the full base and head trees. It does not truncate this diff to the legacy request limit.
The external snapshot permits at most 2,000 files, 16 MiB per file, and 64 MiB per tree.
The complete external diff permits at most 262,144 bytes. Existing legacy limits remain unchanged.

For preparation without a model submission, replace the three interactive/admission flags with `--prepare-only` and use a new output directory.
This mode writes `proposal.json`, `change.diff`, exact source snapshots, and `result.json`.
It does not confirm facts or launch a reviewer.
A later fresh output can consume an explicit digest-bound `--decisions` file for the same historical proposal.
The program never creates that human decision batch automatically.

## Actual operating limits

This mode admits one supervised review with no automatic retry.
It bounds native execution at 120 seconds. Each TERM/KILL cleanup wait uses a five-second grace.
Each captured stream permits at most 65,536 bytes. Overflow produces a non-completed result.
The outer macOS policy retains its global write denial. Scratch permits general runtime writes, including SQLite and logs.
One exact exception permits data writes to the existing nonsecret `CODEX_HOME/installation_id` file.
Its canonical path and inode metadata are bound and rechecked before launch and after capture.
That grant permits no identifier chmod, unlink, replacement, credential writes, or home-directory creation.
The original repository, frozen candidate, and coordinator state remain protected.
History persistence is disabled. Authentication files stay in the original native context without copying.
The managed version and login-status preflight calls remain outside the model-runtime policy.
Codex receives `--sandbox danger-full-access` inside that outer policy. It adds no inner native sandbox.
This explicit external-sandbox selection avoids macOS's refusal of nested Seatbelt initialization.
The outer write-denial policy remains active for the native runtime, its file tools, and its child processes.
The policy permits host reads and network access. Credential handling and full descendant ownership remain unqualified.
The report keeps the requested provider/model separate from unknown actual resolved identities.
Native subscription use and billing remain unknown. No financial ceiling is promised.
These limits do not establish full platform qualification or independent-provider acceptance.

## Inspect the result

Read `result.json`, `intent.json`, `stdout.jsonl`, `stderr.txt`, and the coordinator records in the returned canonical output directory.
A failed native exit now includes an error message with the exact captured stderr path.
Preserve `/tmp/crewshal-review-r2-001` and `/tmp/crewshal-review-r2-002`; do not reuse either output directory.
The directory can resolve to `/private/tmp/crewshal-review-r2-003` on macOS.
The successful capture status is `review_completed_limited`.
It means that one complete native judgment was captured. It does not certify project tests or approve application of a change.
Findings can request changes while the capture itself completes successfully.

Verify these observations:

1. The source IDs, 13 paths, complete diff digest, and candidate binding match the admitted comparison.
2. The report states `checks_status: not_run` and `platform_qualified: false`.
3. The actual executable, version, policy, selected model, process outcome, and private stream digests are present.
4. The captured report contains actionable findings or an explicit approval judgment without unsupported test claims.
5. The original checkout and its initial dirty bytes remain intact.
6. Native failures and unknown identity, subscription use, billing, and descendant ownership remain visible.

If the process or collection is interrupted, preserve the complete output directory.
The reconciliation command below records uncertain persisted launches as interrupted. It does not stop processes or launch another review.

```bash
rtk proxy /Volumes/X10Pro/Crewshal/.venv/bin/crewshal review-recover /tmp/crewshal-review-r2-003
```

Inspect actual process ownership before any separately admitted subsequent attempt.
Return the output directory and observed result for independent readback.
Keep R2 operational acceptance pending until that readback passes. Do not start R3 from fixture success.

## Exact continuation inputs

- `AGENTS.md` and `/Users/hamedprooshani/.codex/RTK.md`.
- `docs/HANDOFF.md`, current R2 entry and the preserved earlier attempt entries.
- `docs/DEVELOPMENT-PLAN.md`, focused route and retained acceptance conditions.
- `docs/R2-HEADLESS-COMPLETION-2026-12-03.md`, `docs/R2-STARTUP-REPAIR-2026-12-05.md`, and this manual prompt.
- `docs/FOCUSED-REVIEW-NEXT-SESSION-2026-12-03.md` and its accepted architecture and ADR inputs.
- `src/crewshal/review_snapshot.py`, `review_external.py`, `review_command.py`, `cli.py`, and `durable.py`.
- The three new R2 acceptance modules and the retained portable regression modules.
- The global Crewshal skill, its references, and the required companion skills.

Keep unrelated features, Linux, sealed evaluation, custody, merge, deployment, and package release closed.
