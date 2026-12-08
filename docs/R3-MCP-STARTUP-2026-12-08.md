〔 crewshal skill v1.0.0 active 〕

# R3 MCP startup repair

The owner asked to continue in the same chat and remove redundant steps.
R3 remains active. The baseline, protected candidate, trusted check, and independent review remain required by the [focused plan](DEVELOPMENT-PLAN.md#ordered-delivery-and-acceptance).

The configuration-only observation after `0.31.1` used the owner's continuation request as authority for the prepared diagnostic.
That interpretation covered one configuration read, with no account, thread, turn, or usage request.
The pinned child exited `0` in 5.828 seconds. The diagnostic returned `1` and `customization_unresolved`.
Only `mcp_servers_empty` was false. The private evidence retains the original response digest and the fixed predicate results.
The earlier implementation launch remains failed and consumed.

Codex merges TOML tables recursively. An empty table contributes no deletions.
The pinned connection manager opens connections only for enabled servers.
See the [merge implementation](https://github.com/openai/codex/blob/086ccc833bc9cf01024ad2dd6af7dbd421b6bf9a/codex-rs/config/src/merge.rs) and [connection filter](https://github.com/openai/codex/blob/086ccc833bc9cf01024ad2dd6af7dbd421b6bf9a/codex-rs/codex-mcp/src/connection_manager.rs#L458).

The installed `bugfix-plan` command now accepts repeatable `--disable-mcp-server NAME` options.
Codex applies one inline TOML table of explicit startup disables.
The producer checks that the effective table contains the exact declared names and that every `enabled` value is false.
The failure path stops before account or thread requests. The transcript retains a count and profile digest for a nonempty disabled table.
The candidate review verifies that summary against its retained implementation profile when it rechecks the implementation identity.

## Verification

- The native and staged acceptance modules passed 27 tests. They covered exact disable readback, refusal, redaction, and separate candidate approval.
- Ruff and mypy passed. The frozen-package check retained 23 artifacts and 768 planned units with execution disabled.
- A pinned Codex `0.167.0` fixture used an isolated home, file-based authentication mode without credentials, and network denial.
- The fixture inherited one synthetic MCP server. The legacy command refused. The new flag produced the expected disabled entry and passed configuration validation.
- The fixture sent only initialization and configuration messages. MCP connection startup and the owner context were outside this fixture.
- One offline wheel build and install passed. The installed staged flow test passed with two provider-free emulators.
- The installed CLI prepared the fresh private stage. Its result recorded zero checks, zero runtime submissions, and no execution authority.
- The retained canonical `0.31.1` input profile serialized byte for byte and still matched its admission digest.
- The first comparison used a sorted presentation export. Canonical coordinator serialization resolved that inspector mismatch.

Source test command:

```sh
rtk proxy env -u PYTHONPATH -u PYTHONHOME PYTHONDONTWRITEBYTECODE=1 .venv/bin/python -B -m unittest -q tests.acceptance.test_bugfix_native tests.acceptance.test_bugfix_flow
```

Wheel SHA-256 is `dc7ea06f44523413d58679ca7f23cf3bb0302e3135bb9cb583d3f09adb4985f4`.
The private preparation and test results are in `crewshal-r3-admission-prep-20261208/mcp-repair-pyzuz7s6`.
The earlier fixture and package evidence remain valid for their original revisions. Linux tests remain deferred.

## Approved operation result

The owner replied `Approve this exact operation` to the prepared stage with two proposed MCP names.
The installed coordinator captured the matching expected baseline failure in receipt `81c6f529c08fc7476be557ad814f1fd1e8e8d74b4e6dc15eb7d14b9b9c53a10d`.
Native admission passed. The one admitted launch refused in `config/read` with `customization_unresolved`.
The child exited `0` after 5.894 seconds. The command exited `1`. Its capture is `2bf9762c338b46036da25429d15c2897f46e20815d19a55eeec30b5a291518e8`.
The live refusal code does not distinguish an MCP mismatch from another customization predicate.
No evidence proves that the two proposed names match the current effective table.
The sanitized report shows no account, thread, turn, or usage response. Actual identity and accounting remain unknown.
All 59 working files still match the baseline in bytes and modes. No protected snapshot exists.
The fresh launch is consumed. Keep it and the earlier launch closed.

## Continue R3

Read [HANDOFF.md](HANDOFF.md), the [focused plan](DEVELOPMENT-PLAN.md#focused-route-to-practical-use--2026-12-03), this record, and [the staged guide](R3-MANUAL-PATH-2026-12-07.md).
Use the private `OPERATING-DECISION.md`, terminal action receipts, and content-addressed capture for readback only.
Obtain an exact launch configuration with verified MCP disablement before proposing another implementation action.
Use the recorded confirmed model and trusted check when their inputs match. Do not repeat the emulator or package checks for unchanged bytes.
Do not treat tool names in project documentation as evidence of the complete effective table.
After a protected candidate exists, bind its approval and the Claude admission to that exact candidate.
Require a passing trusted check and actual independent provider evidence before closing R3 or starting R4.
