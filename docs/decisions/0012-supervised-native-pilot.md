# 0012 — Supervised native pilot under feature freeze

Date: 2026-12-03. Status: accepted through the owner's explicit decision in this chat.

## Decision

Freeze product features. Repair the native runner so the owner can test a real coding-agent session.
The owner approved this exact alternative: "Allow this supervised pilot and its subscription use".
The question disclosed the disposable README-only candidate, native CLI authentication, one submission, 120-second deadline, bounded capture, and no retry.
It also disclosed unqualified native sandbox controls and unknown subscription usage.

This decision permits a supervised diagnostic exception to the qualification-before-all-agent-writes rule.
It does not qualify macOS or replace ADR 0011's twenty-case requirements for the qualified execution path.
The exception does not admit arbitrary tasks, another runtime, evaluation, Linux operations, custody, merge, deployment, or release.

## Fixed operational scope

Add one `crewshal run` path for the existing README-only pilot.
Require both `--supervised-pilot` and `--accept-subscription-usage`, plus a new output directory.
Use the existing Codex CLI with its native workspace sandbox and managed authentication.
Run the fixed requirement against a disposable candidate copied from a synthetic original.
Do not expose an arbitrary command, task, provider, or unrestricted sandbox option.
Keep the current qualified adapters, qualification schemas, and strict normalizers unchanged.

Capture launch intent before submission. Preserve bounded raw streams and a machine-readable terminal report.
Refuse existing output directories. Never retry an interrupted or failed submission automatically.
Use an independent 120-second wall-clock deadline and finite process-group cleanup.
Process-group cleanup supplies no complete descendant-ownership claim.
Native authentication supplies no credential-containment claim. Subscription use and billing remain unknown unless actual evidence observes them.

## Acceptance

Require the initial trusted byte check to fail for the expected README mismatch.
Require normal Codex exit, a successful native terminal event, exact final README bytes, and the admitted inventory.
Freeze the candidate and validate a separate copy with network denied and no provider credentials.
Verify that validation preserves both copies and that the original remains unchanged.
Keep success explicitly named as supervised pilot success. Do not emit a qualified platform or full coordinator verification claim.
Test failure, malformed or missing terminal output, scope drift, timeout, capture overflow, and missing owner acknowledgements.
Run one live submission after independent source review. Preserve every failure and stop before another live attempt.

This milestone ends after local acceptance, its admitted live result, and the required publication ceremony.
Continue the feature freeze afterward. Obtain a new operational decision before another live submission.
