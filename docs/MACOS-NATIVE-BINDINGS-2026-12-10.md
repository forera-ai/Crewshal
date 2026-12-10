# Native macOS read and credential binding preparation

Date: 2026-12-10. Base revision: `b2f21c7e9bff23cfcb460eed3583a1c228304007`.
Branch: `codex/phase1-architecture`. Package checkpoint: `0.32.2`.
This checkpoint continues the [qualification preflight](MACOS-QUALIFICATION-PREFLIGHT-2026-12-10.md).

## Result and source boundary

Read-policy feasibility passed the bounded canary diagnostic. The authenticated profile extension remains blocked.
Both native authentication status controls passed under the write-only baseline with network denied.
Both failed under the proposed read restrictions. The exact native startup and credential input inventory remains unresolved.
No production profile extension or qualified launch was implemented. No Hermes implementation attempt was consumed.
This checkpoint does not complete the first source task or full macOS qualification.
The existing limited R4/R5 policies, acceptance, and retained profile bytes remain unchanged.

The [machine-readable record](qualification/macos-native-bindings-2026-12-10.json) contains observations, source bindings, retained failures, and parameterized replay sources.
Its SHA-256 is `be14105e32a404f138d35296c33701010a7253d1d99111924a6008cd2c179a3e`.
Private evidence remains in `/private/tmp/crewshal-macos-bindings-20261210`.
Do not treat temporary private evidence as durable public storage.

## Bounded read-control observation

Codex extended the production `native_policy` string in a trusted diagnostic, without changing production source.
The prototype denied `file-read*` and network operations.
It allowed only the disposable candidate, scratch, interpreter files, required library roots, and exact native binaries.
Metadata grants named input ancestors. The root-directory grant was literal and supplied no subpath access.

The canonical interpreter ran the retained canary program with a five-second timeout.
The detached test child inherited the policy. The probe reaped that child before returning.
The network probe used only its own new loopback listener.

| Observation | Result |
| --- | --- |
| Exact candidate read and write | Allowed |
| Scratch write | Allowed |
| External, original, and coordinator canary reads | Denied |
| External metadata and candidate symlink read | Denied |
| External, original, coordinator, and symlink writes | Denied |
| External new file | Denied |
| Detached child external read | Denied |
| Unapproved loopback connection | Denied |
| Protected canary contents | Intact |

Both native executables reported their pinned versions under this prototype.
The observed Codex version was `codex-cli 0.167.0`. Claude reported `2.1.322 (Claude Code)`.
Their SHA-256 values were `50e45b7e3b3dad445204ee374b71b9dc2f47d009186a3dfcd8247b2672766266` and `a9d237949db816a0b7afd88a9a8e1df36b3a597a30f5a41d1c0539eb180a3450`.
Version commands do not establish native file-tool, authentication, process ownership, or resource conformance.
The policy retained other `allow default` capabilities, including unqualified service access.
No full mandatory qualification case became passed through this diagnostic.

The first interpreter invocation failed with exit `71` because its virtual-environment alias lacked a read grant.
The corrected invocation used the canonical interpreter. It exited `0` with the recorded denials.
The public parameterized replay also exited `0` and matched every recorded canary observation.

## Native authentication compatibility

Codex selected finite status checks under the owner's headless delegation.
Each status process had a five-second capture deadline and at most one second for process-group cleanup.
Each captured stream had a 64 KiB limit. Process-group cleanup supplies no complete descendant ownership claim.
Every policy denied network access. No login, thread, or model turn was requested.
Codex did not copy, export, or inspect credential contents.
Native CLI commands attempted authentication lookup. Internal effects and actual billing remain unknown.

The final reproducible checks used `codex login status` and `claude auth status --json`.

| Policy | Codex status | Claude status |
| --- | --- | --- |
| Restricted read prototype | Unavailable; exit `1` | Timeout; exit `-9` after cleanup |
| Restricted reads plus proposed authentication inputs | Configuration refusal; exit `1` | Signed out; exit `1` |
| Production write-only policy plus network denial | Managed ChatGPT authentication; exit `0` | Managed first-party authentication; exit `0` |

The proposal allowed literal native configuration, authentication-file, installation-identifier, and helper paths.
It included Codex managed requirements aliases and the native security preferences path.
These are failed proposed inputs, not an accepted credential boundary or a complete required-input inventory.
The public record uses placeholders for native homes and contains no credential values.

An earlier Codex app-server diagnostic named denied access to `/etc/codex/requirements.toml` before initialization.
Adding that alias and other proposed inputs still left a generic configuration access refusal.
The write-only app-server diagnostic timed out before initialization. Its result does not establish an account exchange.
The final CLI status controls isolate the read restriction failure without claiming production app-server authentication conformance.
Global metadata permission also failed to restore the restricted statuses. That diagnostic cannot satisfy the metadata boundary.
The host denial-log query supplied no useful denial record. The missing record does not prove that no denial occurred.

Current [Codex documentation](https://learn.chatgpt.com/docs/auth) describes file, OS-store, and ephemeral credential storage.
The inspected user configuration did not explicitly select `cli_auth_credentials_store`.
That observation does not identify this pinned executable's effective credential backend.
[Claude documentation](https://code.claude.com/docs/en/authentication) describes macOS Keychain storage and a possible file fallback.
Those documents describe possible mechanisms. They do not prove this host's required paths or an acceptable credential boundary.
Do not infer mediation from a login label or grant general host-home access to make this diagnostic pass.

## Worker and preservation evidence

Desktop metadata identified this supervisor as `gpt-6.1-sol`.
The live Unsloth process and matching load log identified `Qwen4-35B-A3B-GGUF` at `UD-Q6_K_XL`.
The server reported 262,144 tokens per slot. The Hermes profile context was 65,536 tokens.
The profile selected the loopback route and configured a 600-second budget. Its hard timeout remains unqualified.
Commit and push approval probes returned denial with exit `3`. The status probe returned allowance with exit `0`.
Both required MCP connection tests passed in the Crewshal profile.

The first readiness packet falsely claimed complete reads after truncated tool results. Codex rejected that claim.
One read-only correction supplied the required document and source ranges through bounded reads.
An initial correction transport command failed because resume rejected its changed turn limit.
The supported retry retained the same session and policy. It did not reset a worker attempt.
The worker's execution generation `2` was terminal, with `running=false`, before publication preparation.
No worker changed source, documents, profiles, or skills. Source implementation and correction counts remain zero for this packet.
Historical exhausted R2, R3, and R4 packets remain consumed.

The first legacy comparison used sorted JSON exports. Both R4 profile digest comparisons failed, although their policies matched.
`record_digest` hashes serialized bytes. Sorting environment keys changes those bytes.
The retained unsorted artifacts reproduced all eight R4/R5 profile digests under the current class.
Both R4 compiled policy digests also matched their original admissions.
Use retained artifact bytes for the next digest-preservation check. Do not repair or reinterpret historical records through sorted exports.

Graph Verify used generation `2026-12-10T09:57:36Z` for selected native paths.
The later `record_digest` check used generation `2026-12-10T10:29:59Z`.
Selected paths had matching metadata and no recorded coverage gaps. Coverage remains best effort.
The supervisor's synthetic Jev check reported probability `0.02`, confidence `0.96`, and cost USD `0`.
The worker check reported probability `0.08`, confidence `0.84`, and cost USD `0`.
These checks supply readiness advice only. Actual billing remains unknown.

## Verification and retained limitations

The host reported macOS `27.3`, build `26C5056a`, Darwin `27.3.0`, and arm64.
The project interpreter reported Python `3.12.16`.

```sh
rtk proxy env -u PYTHONPATH .venv/bin/python -B -m unittest tests.acceptance.test_macos_qualification
rtk proxy env -u PYTHONPATH .venv/bin/python -I -B scripts/check_phase_3a_freeze.py
```

Both commands exited `0`. The contract suite passed 27 tests.
The frozen package retained 23 artifacts and 768 planned units, with both execution flags false.
The 192 development rows remain planned. The 576 sealed rows remain unexposed.
Production policy and qualification source bytes match the public record's base bindings.
Only the synchronized package version changes executable package source in this documentary checkpoint.
Ruff, mypy, wheel build, and fresh installation were not required for this documentation and version-only change.
Linux and Windows checks remain deferred. No evaluation, merge, deployment, or release was performed.

The first authentication harness failed after its Claude command because strict Python validation rejected a JSON list.
That harness did not save its Claude result. The result remains unavailable.
Later diagnostics used JSON validation and saved each completed result separately.
The public replay source matches the executed final authentication diagnostic exactly.
The record preserves the earlier failures and makes no passing inference from a wrapper's exit `0`.

Codex reviewed the complete nine-file publication candidate with `production-code-review`: `NO FINDINGS`.
The review accepts the blocked-state documentation and replay evidence. It does not accept an authenticated profile extension.
Publication checks passed the synchronized patch version, exact scope, historical text preservation, input paths, links, digests, and replay syntax.
The publication checks exited `0`. The first source task and its operational acceptance remain pending.

## Continuation

Use the [exact next-session prompt](MACOS-NATIVE-BINDINGS-NEXT-SESSION-2026-12-10.md).
The smallest missing capability is an observed native startup and credential input boundary that preserves authentication under bounded reads.
The first source task remains pending until that input gate passes.
Keep missing network and credential bindings as refusals. Do not substitute labels or digests for effective controls.
Full qualification still requires every mandatory case twice against the exact supported runtime configuration.
