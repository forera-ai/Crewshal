# R3 limited native acceptance

R3 passed the limited native workflow on December 9, 2026.
The installed workflow bound one Codex implementation, the trusted check, and one independent Claude Code review to the same protected candidate.

| Evidence | Result |
|---|---|
| Codex implementation | `gpt-6.1-sol`, `openai`, `0aaf2253e6500bfb29a0b3ff264f23db05243e833b6e59cab1ba646c27060352` |
| Protected candidate | `d95a50aba8f5cd553e477584938dd0cb016f52bdbfc2472f2f05819bb7fd6795` |
| Trusted candidate check | Exit `0`, `ff282c11b1ecd2b3def66ef032b613b1497291d481eb4fbba39924a14eacae87` |
| Independent Claude review | Approved, `claude-sonnet-5-5`, `anthropic`, `6fd11113d5709d53f22bd67bdc80bdb2f0ccb17b6ccd37ca1d4091a2c488d494` |

The candidate changes only `src/crewshal/review.py`.
Claude returned four notes with its approval. Crewshal preserves their exact text beside the operational verdict.
One note identifies a false missing-newline marker for some non-LF separators. Another identifies inconsistent indentation.

## Recovery evidence

The owner signed in to Claude Code. The direct CLI saw the subscription, while the review profile still reported signed out.
The exact sandboxed profile authenticated after Codex added the local account name in `USER`.
The recovery admission bound that environment change to the same executable, command, write policy, candidate, and trusted check.
It preserves the original signed-out preflight. The review process completed once in 9.479 seconds.

The older report validator refused Claude's approval because the approval included notes.
The installed `bugfix-stage read-review` command verified the retained exact bytes under network denial. It created a separate acceptance record.
Independent readback verified the Claude provider, the reported model, and the original approval and notes.
The stage contains one Codex submission and one Claude review submission.
The existing failed records remain available. Native descendant ownership and billing remain unknown.

## Checkpoint

`0.31.9` passed 38 focused tests, Ruff, and mypy.
The final test run reported a transient subprocess resource warning.
The wheel built and installed with network denied. Its contents and README matched the checkout.
Wheel SHA-256 is `a1b112321e5ad23f8da010093b64dad5224172dea64e0524e33d2b0af8473fdb`.
The private `crewshal-r3-native.rdUCcv/body-model-probe` directory retains the exact stage and verified acceptance report.
This checkpoint supplies limited native acceptance. It supplies no full platform qualification, evaluation, merge, or release approval.

## Next milestone

Continue R4 with the [ordered development plan](DEVELOPMENT-PLAN.md#ordered-delivery-and-acceptance) and the [handoff](HANDOFF.md).
Select a separate bounded task. Bind Claude Code as implementer and Codex as independent reviewer.
Reuse the existing task, check, capture, and review contracts. Preserve R3 evidence and consumed attempts.

> Prepare R4 on a separate task. Verify actual model identity for both reversed roles. Proceed headlessly within the admitted scope.
