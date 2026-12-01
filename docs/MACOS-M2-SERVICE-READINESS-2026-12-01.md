# M2 supervised local-service readiness

Date: 2026-12-01. Package checkpoint: `0.27.39`. Crewshal skill: `1.0.0`.
Base revision: `4aac18e73764d5ddae8e9e885dce6d62024a3ac0`.
Branch: `codex/phase1-architecture`. Initial dirty files: none.
Status: local-service authority confirmed; selected model connection unavailable; M2 source dispatch remains blocked.

## Owner confirmation

The owner confirmed use of local services, including Hermes and other apps, under Crewshal skill supervision.
This confirmation opens bounded M2 local-service and worker readiness checks.
It supersedes the earlier Hermes-readiness parking restriction for this task.
The [project instructions](../AGENTS.md) now preserve that confirmation for later sessions.
The earlier [M2 packet](MACOS-M2-NEXT-SESSION-2026-12-01.md) retains the source scope, acceptance matrix, caller restrictions, and exact inputs.
Its former authority gap is resolved for bounded readiness work. Actual worker readiness remains a separate requirement.
Keep unrelated Apple, native-build, and private-translator chains parked.

## Observed preflight

Current local runtime metadata identified the supervisor as `gpt-6.1-sol`.
The checkout remained on the recorded branch and started clean at the base revision above.
The global Crewshal skill and its Hermes control reference supplied the applied requirements.
The prior same-chat companion reads and synthetic Jev check remain available; no duplicate model check was necessary.

| Check | Command or observation | Result |
| --- | --- | --- |
| Installed interface | `rtk proxy hermes --help` and `rtk proxy hermes -p crewshal chat --help` | Both exited `0`. The CLI exposes the bounded query-file interface. |
| Graph MCP connection | `rtk proxy hermes -p crewshal mcp test codebase-memory-mcp` | Exited `0`; connected and discovered 15 tools. |
| Jev MCP connection | `rtk proxy hermes -p crewshal mcp test jev` | Exited `0`; connected and discovered five tools. |
| Commit denial | `rtk proxy hermes -p crewshal approvals test --json -- rtk proxy git commit -m probe` | Exited `3` with `user-deny`. The evaluator did not execute Git. |
| Push denial | `rtk proxy hermes -p crewshal approvals test --json -- rtk proxy git push origin probe` | Exited `3` with `user-deny`. The evaluator did not execute Git. |
| Read-only Git allowance | `rtk proxy hermes -p crewshal approvals test --json -- rtk proxy git status --short` | Exited `0` with `allow`. |
| Selected model | Nonsecret profile fields | Provider `unsloth`; model `unsloth/Ornith-1.5-122B-GGUF:UD-Q4_K_XL`; endpoint `http://127.0.0.1:8888/v1`. |
| Selected model connection | Credential-free GET to `http://127.0.0.1:8888/v1/models`, with a five-second timeout | Returned `URLError` with `<urlopen error [Errno 61] Connection refused>`. No model request was submitted. |
| Unattended approvals | Nonsecret profile fields | `approvals.single_query_mode` was `deny`. |
| Existing task budget | Nonsecret profile fields | `agent.run_budget_seconds` was `600`. No worker launched under this value. |
| Configured fallbacks and hooks | Nonsecret profile fields | No fallback providers or configured hooks were present. |

MCP connection and tool discovery establish connection readiness only. A worker must still prove its own required tool operations and complete reads.
The selected model's actual served identity, quantization, and effective context remain unverified.
The profile showed `agent.coding_context: auto`, pruning at 48,000 tokens, and compression threshold 70,000 tokens.
These settings do not prove an actual server context or an effective local auxiliary route.
The profile's SOUL SHA-256 was `911c6d5cc08c050429c96e8c8f6bd5f11c000e10a6ab93650b06e7b5631e7177`.
SOUL review confirmed the Codex review boundary and worker prohibitions on publication and profile mutation.
An initial profile-inspection command failed because system Python lacked `yaml`.
The same bounded inspection succeeded with Hermes's existing virtual-environment interpreter. No dependency was installed.

Graph project `Volumes-X10Pro-Crewshal` reported ready. Relevant source paths matched generation `2026-12-01T19:28:48Z` without recorded coverage gaps.
The updated `AGENTS.md` required direct-source fallback because its metadata changed. Its reviewed amendment records the owner's confirmation only.
Graph coverage remains best effort. No qualification source or test changed.

## Publication verification

Focused checks passed the exact seven-file scope, synchronized single patch bump, preserved dated records, and seven local links and anchors.
The frozen checker exited `0` under network denial. It preserved 23 artifacts, 768 planned units, and both false execution flags.
Its content digest remained `4bd188deb0089a79d018ed13b2fd2467927a53efc4d3d4e323f8cf43bdc892c0`.
Whitespace inspection exited `0`. Codex reviewed the complete candidate with `production-code-review`: `NO FINDINGS`.
The 216-test suite, Ruff, mypy, build, and fresh installation were not rerun for this authority and preflight checkpoint.
Their M2 source-acceptance requirements remain pending. Linux-specific tests remain deferred, not passing.

## Concrete missing capability and continuation

The selected local model endpoint must become reachable before the worker readiness task can run.
The [Hermes control reference](../skills/crewshal/references/hermes-control.md) states: “Do not reload or retune the server automatically.”
The skill also prohibits automatic local-model changes. This confirmation retains those supervision requirements.
A request now asks the owner to start the selected service or supply another authorized local endpoint and exact model.
No server restart, model substitution, profile mutation, inference, source dispatch, or source attempt occurred.

Use this continuation prompt with the [M2 packet and exact input list](MACOS-M2-NEXT-SESSION-2026-12-01.md#next-session-prompt-and-exact-inputs):

> Use `$crewshal` with verified Sol 6.1. The owner has authorized supervised local-service readiness for M2.
> Resume from this service preflight. Do not ask again for that authority or the native macOS platform selection.
> Establish the selected local endpoint's actual model, quantization, context, and effective auxiliary route.
> Follow the skill's server controls and preserve all recorded attempts and failures.
> Verify the complete bounded read-only worker readiness task before source dispatch.
> Then implement only `src/crewshal/qualification.py` and new `tests/acceptance/test_macos_qualification.py` under the existing M2 matrix.
> Complete independent checks and publication, then stop before M3.

Keep Linux, product execution, evaluation, quota, paid infrastructure, custody, merge, deployment, and release gates closed.
Preserve frozen inputs, failures, charges, unknowns, 192 planned development rows, and 576 unexposed sealed rows.
The delivery commit binds this authority record and the observed preflight. It does not accept M2 source work.
