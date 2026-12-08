〔 crewshal skill v1.0.0 active 〕

# R3 staged manual path — 2026-12-07

December 8 boundary: the [initial operation](R3-INITIAL-OPERATION-2026-12-08.md) consumed one admitted native launch before any model turn.
Do not replay its stage or reuse this guide as permission for another launch.
Use the [current continuation](R3-CONFIGURATION-BOUNDARY-NEXT-SESSION-2026-12-08.md) and preserve that failed evidence.
The commands below retain the original prepared source path and its separate admission gates.

This guide describes the installed source path. It grants no operational authority.
The real R3 implementation and independent review remain pending.
The commands use the checkout's selected virtual environment explicitly.
Use fresh external directories. Preserve every earlier attempt and manual output.
Never open, recover, or replay the three R2 manual stores.

## Fixed task and source

The task fixes final-line unified diffs in `src/crewshal/review.py`.
The original checkout still contains the defect.
The runtime candidate uses revision `8164b7b82054391b4245d90e7b988ddec76b282d`.
It contains exactly 59 selected files, not the complete repository.
The [projection record](R3-SOURCE-PROJECTION-2026-12-07.json) lists every selected path.
Only `src/crewshal/review.py` receives a native write grant.
Dirty and untracked checkout files stay outside the projection.

The selected trusted check is `scripts/r3_review_diff_check.py`.
Its SHA-256 is `35adbd56679d9c9a74d0c3935a99c93f87a0ad4da3bc757dece335a252c9dab1`.
It preserves four literal behavior expectations.
It replaces only the deterministic external fixture boundary with an in-process fixture effect.
Those nested process observations are synthetic test inputs.
The outer validator observation comes from the actual bounded process.
The old `5a2845…` check and its failures remain historical evidence.

The expected baseline exits `1` with empty stderr.
Its stdout SHA-256 is `db67d5988c123507025b2dc9ce7ff3ecf2ce0017514ea8a684fae6d1d2e041f5`.
The candidate must pass the same approved check definition and check bytes.

## Passive preparation

Use the installed package in the selected virtual environment.
Do not replace the virtual environment invocation with its resolved framework launcher.
The producer binds both paths, the framework body, symlink metadata, and `pyvenv.cfg`.
These fingerprints do not qualify the complete toolchain.

The [passive preparation record](R3-PASSIVE-PREPARATION-2026-12-07.json) contains the complete installed CLI argument list.
Inspect that record before invoking it.
The following command creates only a source, model, task, and check proposal:

```sh
rtk proxy env -u PYTHONPATH PYTHONDONTWRITEBYTECODE=1 .venv/bin/python -I -B -c 'import json; from pathlib import Path; from crewshal.cli import main; raise SystemExit(main(json.loads(Path("docs/R3-PASSIVE-PREPARATION-2026-12-07.json").read_text())["argv"]))'
```

The recorded output is `/private/tmp/crewshal-bugfix-r3-proposal-001`.
The command refuses an existing output directory.
It submits zero checks and zero native tasks.

Read `proposal.json`, `project.json`, `task.json`, `policy.json`, and `excluded-paths.json`.
Supply an explicit `DecisionBatch` for every project fact.
Bind that batch to the exact proposal digest.
Do not automatically convert proposed facts into human confirmations.
Repeat passive preparation with `--decisions` and a new confirmed output directory.
Preserve the first proposal.

Prepare the staged profiles from the confirmed output:

```sh
rtk proxy env -u PYTHONPATH PYTHONDONTWRITEBYTECODE=1 .venv/bin/crewshal bugfix-plan /private/tmp/crewshal-bugfix-r3-confirmed-001 \
  --output /private/tmp/crewshal-bugfix-r3-staged-001 \
  --codex /opt/homebrew/bin/codex \
  --claude /Users/hamedprooshani/.local/bin/claude \
  --implementation-model gpt-6.1-sol \
  --review-model claude-sonnet-5-5 \
  --native-home /Users/hamedprooshani \
  --codex-home /Users/hamedprooshani/.codex \
  --native-path /opt/homebrew/bin:/usr/bin:/bin \
  --validator-library /opt/homebrew/opt/sqlite/lib/libsqlite3.dylib
```

Verify the actual selected CLI paths before using this example.
Both selectors are proposals. Their availability and actual execution identities remain unverified.
The Inkling source-worker selection remains unchanged.
This command launches no version, authentication, account, model, or check request.
It reads only the native executable bytes and nonsecret installation-file metadata.
It saves the exact source copies, profiles, typed plan, and empty approval templates.
It rejects stage output inside the bound original repository.

## Concrete admission package

Review `plan.json`, `policy.json`, both validator profiles, and both native profiles.
The initial approval binds source, task, model, policy, scope, and candidate digests.
A profile file alone cannot launch a process.
Approval templates have blank owner fields and false acknowledgements.
They are not approvals.

The validator uses a default-deny Seatbelt policy.
It permits the exact selected Python execution chain and required read inputs.
It permits scratch writes and denies network, Mach lookup, and process creation.
It binds the selected dependency files and exact SQLite library aliases, bytes, and metadata.
Finite controls test reads, writes, links, fork, spawn, network, and a kernel-only Mach policy decision.
They never contact a credential broker.
A complete validator PID exit establishes one-process closure only after those exact controls pass.
It supplies no native implementation closure claim.

Codex uses app-server `0.167.0` with `danger-full-access` inside the outer Seatbelt write restriction.
The outer profile permits only its scratch, the one candidate file, and the bound installation-file data write.
The producer verifies its version from the same process's initialize reply.
It observes the effective first-party route and managed ChatGPT authentication before the single turn.
The producer configures hooks, plugins, apps, MCP servers, cloud skills, and host skill discovery off.
It verifies the effective configuration readback before the turn.
Native security rules remain active.
Unresolved custom instructions or routing refuse before the turn.

Claude uses `--safe-mode`, empty settings sources, strict empty MCP configuration, and `--tools ''`.
Its native sandbox state remains unknown and unqualified.
Its outer Seatbelt profile allows writes only in reviewer scratch.
The review receives the complete diff and cannot request read tools.
Version and native authentication checks precede its one review task.
The result must supply actual native model-usage and served-provider metadata.
Configured selectors, init selections, and pricing aliases cannot fill missing execution identity.

Host reads, native credential handling, subscription accounting, and complete native descendant ownership remain unqualified or unknown.
The profiles supply no platform qualification, custody, merge, deployment, or release authority.
The R1 README exception and R2 read-only exception do not authorize R3 writes.
Obtain the concrete R3 operational decision before any execution command below.

## Resource and failure bounds

Native executable fingerprints use a 512 MiB input ceiling and 1 MiB read chunks.
Binary hashing refuses oversized, changed, nonregular, or multiply linked files.

Each validator control and check process has a five-second deadline.
Each native stage has one shared 120-second deadline.
Codex sends one initialize/config/account/fresh-thread/turn/owned-thread-usage exchange.
It sends no retry, fallback, resumed thread, or second turn.
Native internal service requests and subscription usage remain unknown.
The Claude stage permits version and auth-status metadata processes, then one review process.
Its metadata checks share the first five seconds of the stage deadline.
All captured raw stdout and stderr streams have separate 64 KiB bounds.
Cleanup uses at most two signals with bounded waits.
Native cleanup never proves complete descendant ownership.
Billing remains unknown. Client cost estimates are not invoices or financial ceilings.

Every launch commits an intent before process creation.
Failed, interrupted, pending, or completed launches cannot replay automatically.
Wrong baseline signatures retain actual check streams and process observations.
Raw config and account values are omitted from native transcripts.
Their opaque digests and necessary nonsecret readbacks remain available.
The actual owned-thread usage payload and lifecycle evidence remain available for independent readback.

## Staged execution after admission

Use only the newly prepared stage directory.
A person must supply the exact owner decision records.
The following commands describe separate authorized actions:

```sh
rtk proxy env -u PYTHONPATH PYTHONDONTWRITEBYTECODE=1 .venv/bin/crewshal bugfix-stage STAGE approve-task --decision TASK_APPROVAL_JSON
rtk proxy env -u PYTHONPATH PYTHONDONTWRITEBYTECODE=1 .venv/bin/crewshal bugfix-stage STAGE baseline
rtk proxy env -u PYTHONPATH PYTHONDONTWRITEBYTECODE=1 .venv/bin/crewshal bugfix-stage STAGE admit-native --decision IMPLEMENTATION_ADMISSION_JSON
rtk proxy env -u PYTHONPATH PYTHONDONTWRITEBYTECODE=1 .venv/bin/crewshal bugfix-stage STAGE implement --admission-id implementation-admission
```

`implement` captures the observed result into a new snapshot outside all native write grants.
It then returns `awaiting_candidate_approval`.
The earlier approval keeps its old digest and cannot approve that snapshot.
Native descendant ownership remains unknown.

Read the current binding from the stage result.
Provide a fresh candidate approval and a separate review admission for that exact binding:

```sh
rtk proxy env -u PYTHONPATH PYTHONDONTWRITEBYTECODE=1 .venv/bin/crewshal bugfix-stage STAGE approve-candidate --decision CANDIDATE_APPROVAL_JSON
rtk proxy env -u PYTHONPATH PYTHONDONTWRITEBYTECODE=1 .venv/bin/crewshal bugfix-stage STAGE check
rtk proxy env -u PYTHONPATH PYTHONDONTWRITEBYTECODE=1 .venv/bin/crewshal bugfix-stage STAGE admit-native --decision REVIEW_ADMISSION_JSON
rtk proxy env -u PYTHONPATH PYTHONDONTWRITEBYTECODE=1 .venv/bin/crewshal bugfix-stage STAGE review --admission-id review-admission
rtk proxy env -u PYTHONPATH PYTHONDONTWRITEBYTECODE=1 .venv/bin/crewshal bugfix-stage STAGE inspect
```

The candidate validator uses its distinct prebound profile and protected copy root.
Its check definition and environment match the baseline definition.
The review verifies the unchanged comparison baseline before any authentication request.
It also requires the retained successful candidate check and known implementation execution identity.
Required independence stays closed when either execution identity is missing or ambiguous.
A review judgment remains separate from a qualified coordinator verdict.

Owner approvals contain `schema_version`, `id`, `run_id`, `binding`, `owner`, and `reason`.
Native admissions also bind `profile` and the compiled outer `policy` digest.
They require explicit subscription and external-profile acknowledgements.
The implementation admission requires `allow_backend_usage_read: true`.
The review admission requires `allow_claude_auth_status: true`.
A profile digest and policy digest must come from the exact selected role.
Do not copy the initial binding into the candidate approval or review admission.

## Inspection and source acceptance

`inspect` validates the owned plan marker and existing state before opening the coordinator.
It creates no missing state and performs no recovery or replay.
Read the retained attempts, validator captures, native captures, and review record.
Terminal negative results return a nonzero CLI exit and preserve their reports.
These include failed checks, failed implementation, unavailable identity, and requested changes.
Stop and inspect such results. Do not retry the same stage.

The [source verification recipe](R3-SOURCE-VERIFICATION-2026-12-07.json) runs only local source and provider-free fixtures.
Its native producers are explicit emulators. They make no actual provider calls.
Do not add an outer Seatbelt policy to this recipe.
The exact validator profile failed under the tested additional outer policy.
Its direct process controls passed. Preserve that harness failure separately from source acceptance.
The recipe includes the retained Phase 2E checks and the frozen package checker.
Linux checks remain deferred.
A source checkpoint does not complete the real R3 task or qualify either native runtime.
