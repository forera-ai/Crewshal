# R2 native startup repair

Date: 2026-12-05. Base revision: `123ade24f08ee1436698c3d43a1854bb4e24ec94`.
Branch: `codex/phase1-architecture`. Initial dirty files: none. Initial package: `0.30.0`.
Milestone: repair native startup and prepare another manual R2 handoff.
No live model retry belongs to this repair.

## Preserved manual outcomes

The first manual output, `/private/tmp/crewshal-review-r2-001`, refused confirmation of unknown facts before any submission.
Its result SHA-256 is `3945cf9e73224ae180483cc6f87cee8db1842e7912291d09ef023d495c028cff`.
The owner then rejected unknown facts and created `/private/tmp/crewshal-review-r2-002`.
That wrapper launched once. Codex `0.167.0` exited `1` before it produced stdout or a review report.
The captured diagnostic contains these exact lines:

```text
WARNING: proceeding, even though we could not create PATH aliases: Operation not permitted (os error 1)
Error: failed to initialize in-process app-server client: Operation not permitted (os error 1)
```

| Preserved artifact | SHA-256 |
| --- | --- |
| Native stderr, 199 bytes | `2d8b902fb51c4fb0108c58a40b037f3ed52641f00cdae67901d7cbda9b4b8473` |
| Result | `398a93c373e1c8df3b299b71bc56a3a7b1f94b2c05c060b723a1de81f7f035ea` |
| Intent | `b0e4c9d76fb237901a41295f7d58bee0a566d756563ceb07da7a8d94eff823f9` |

Both output directories remain intact. One wrapper launch does not prove one provider request or known subscription consumption.
Actual provider use, model identity, billing, and subscription accounting remain unknown.

## Confirmed mechanism

The pinned upstream source is tag `rust-v0.167.0`, commit `cb41599ccbe371272892f156286a236aa097bada`.
The [in-process startup](https://github.com/openai/codex/blob/rust-v0.167.0/codex-rs/app-server/src/in_process.rs) resolves the native installation identifier before the client becomes ready.
The [identifier resolver](https://github.com/openai/codex/blob/rust-v0.167.0/codex-rs/core/src/installation_id.rs) opens `CODEX_HOME/installation_id` with read/write access, even for an existing valid identifier.
The original policy denied that mandatory write-open. Moving SQLite and logs alone reproduced the same fatal diagnostic.
The earlier debug prompt rendering never exercised this startup path.
PATH-alias and system-skill installation warnings are separate, nonfatal observations. They supply no reason for broader directory grants.

An independent paired probe reproduced the exact 199-byte failure using disposable authentication homes and one network-denied policy.
A strict initialize-only probe then passed with the narrow data-write exception and scratch runtime paths.
It sent only `initialize` and `initialized`, received a response, and exited `0` in 0.059 seconds.
It sent no thread or turn request. The synthetic identifier bytes remained unchanged.
Nine finite controls also passed: the identifier's read/write open succeeded while protected writes and identifier replacement remained denied.
An earlier separate provider-free exec diagnostic advanced to thread/turn events under network denial and empty credentials.
That diagnostic is distinct from the initialize-only proof. It supplies no live inference or operational acceptance.

## Concrete limited-profile amendment

The owner's headless amendment authorizes this necessary integration repair and its preparation for a later manual invocation.
The global `deny file-write*` policy remains active.
The corrected model runtime permits writes inside scratch and to `/dev/null`, as before.
It additionally permits `file-write-data` for exactly the original native `CODEX_HOME/installation_id` path.
That existing nonsecret file must be owned, regular, mode `0644`, and have one hardlink.
The coordinator binds its canonical path, device, inode, owner, mode, and link count, then rechecks them before launch and after capture.
This exception permits no credential-file writes, home-directory creation, identifier chmod, unlink, or replacement.
It copies no authentication file and changes no native authentication context.
SQLite and log paths move into scratch through supported native configuration. History persistence is disabled.
The existing managed `--version` and `login status` preflight calls remain outside the model-runtime policy.
Their behavior is separate from the model runtime's write restrictions and remains unqualified.

This amendment changes the limited native profile. It does not qualify a platform or amend the accepted twenty-case requirements.
Host reads, network access, native credential handling, actual model identity, and complete descendant ownership remain unqualified or unknown.
The owner must invoke the next manual command explicitly in a new output directory.
Preserve all consumed worker turns. This repair integrates the accepted worker candidates and starts no new source-worker route.
Keep R3, Linux operations, evaluation, custody, merge, deployment, package release, and unrelated features closed.

## Verification and handoff

The production-helper initialize-only probe passed with actual Codex `0.167.0` and one network-denied policy.
It exited `0` in 0.066 seconds, without thread or turn requests. The synthetic identifier bytes and metadata remained unchanged.
Actual host metadata also satisfies the new identifier precondition. That check read no identifier contents or credentials.
Passive RTK inspection under the corrected policy passed without another cache-write failure.

The saved macOS offline recipe passed 295 tests in 27.498 seconds, with all five success lines and unchanged checkout state.
The separate native fixture suite passed sixteen tests in 11.515 seconds with no network used.
The fixture now exercises identifier read/write opening, scratch SQLite/log writes, protected credentials, and denied identifier metadata changes.
It also verifies safe refusal, stale-file invalidation, preserved diagnostics, cancellation, timeout, capture limits, and recovery.
Ruff passed. Mypy passed all 52 production files. The frozen checker retained 23 artifacts, 768 planned units, and false execution flags.
The freshly built and installed package passed the same 311 occurrences, with unchanged dependency versions.
All 53 package source files and README metadata matched byte for byte.
The final wheel digest and precise installed timings appear in the current handoff.

The next step is one explicit operator invocation from the [December 5 manual prompt](R2-MANUAL-TEST-NEXT-SESSION-2026-12-05.md).
Use the new output name `crewshal-review-r2-003`. Preserve both earlier manual outputs.
Actual native review, manual report inspection, and full qualification remain pending.
