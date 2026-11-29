# Consolidated product qualification batch

Date: 2026-11-29. Package checkpoint: `0.27.32`. Status: material preparation boundary recorded; operational packet incomplete.
Base: `9a8cfef200fb38e48e0c63a2b7c180862bfee348` on `codex/phase1-architecture`.
This packet follows [ADR 0010](decisions/0010-product-first-completion.md).
It replaces recursive development-tool preparation with one product decision record.
It grants no Linux, guest, installation, authentication, provider, evaluation, merge, deployment, or release authority.

## Scope and evidence

Crewshal retains one Python coordinator, versioned records, SQLite, and Codex/Claude Code CLI adapters.
The experiment tests confirmed repository adaptation, evidence accuracy, quality, setup effort, portability, and overhead.
Python and TypeScript remain the initial software slice. Swift and .NET remain explicit evaluation targets.
No current guest, provider, account, executable, or custody observation is asserted here.
The [local evidence](PHASE-3B-PRODUCT-QUALIFICATION-EVIDENCE-2026-11-29.json) binds inspected source and deterministic counts.
The [preparation review](PHASE-3B-PRODUCT-QUALIFICATION-REVIEW-2026-11-29.md) records checks and limitations.

The [frozen package](evaluation/phase-3a-frozen/README.md) remains `phase3a-20261016-v1`.
Its content digest remains `4bd188deb0089a79d018ed13b2fd2467927a53efc4d3d4e323f8cf43bdc892c0`.
All 23 artifacts remain unchanged. All 192 development rows remain planned. All 576 sealed rows remain unexposed.
The 768-unit denominator describes both splits. This proposed campaign covers only the 192 development rows.
No reduction, replacement, favorable selection, or reordered execution is proposed.

The November 29 source audit passed 216 local tests at `3be8a7009c4643035a144571a5921ed26c8666fa`.
The comparison from the October 18 source-ready entry changes only the production package version.
This session confirmed that comparison before reusing the audit. It did not repeat broad software tests.
Software acceptance does not establish platform containment, live conformance, comparative value, or billing.

## Action register and stage gates

Each operation appears once below. Dependencies refer to these IDs.
The operator must record actual argv, cwd, sanitized environment, inputs, outputs, exit, elapsed time, and retained resources.
A missing required observation refuses the dependent operation. A document or digest cannot authenticate operational authority.

| ID | Proposed operation and dependency | Required output and refusal |
| --- | --- | --- |
| A0 | Review this packet and the exact current source on macOS. | Confirm unchanged frozen bytes and the source bindings. Refuse changed inputs. |
| A1 | After decision D1, collect read-only inventory from an owner-supplied Linux aarch64 shell. | Capture commands below. Stop after inventory. Do not start tools, services, installation, or tests. |
| A2 | Review A1 against the limits and bind a provider-free invocation. | Bind effective controls and all prerequisites. Refuse a missing helper, unsafe path, unbounded operation, or automatic live continuation. |
| Q1 | After A2 and separate operational admission, run two fresh complete synthetic profiles per enabled adapter. | Capture all twenty cases twice on each exact profile. Refuse complementary subsets and stale identities. |
| Q2 | After Q1, separately admit actual native adapter and enabled baseline conformance. | Bind actual provider/model, credentials, channels, checks, review, and terminal evidence. Retain failures. |
| C1 | After Q2 and decision D3, prepare exact selected corpus dependencies and source copies. | Bind safe extraction, inventories, licenses, toolchains, and check prerequisites. Refuse unavailable or changed inputs. |
| C2 | After C1, run admitted development rows in frozen order. | Preserve all 192 records and partial attempts. Stop at each failed prerequisite or exhausted limit. |
| E1 | After each admitted action, capture evidence and perform only verified owned cleanup. | Keep unresolved ownership charged. Preserve historical guests, ISO, records, raw evidence, and custody. |

Q1, Q2, C1, and C2 are gated specifications, not admitted commands.
Their missing bindings are listed explicitly below. No placeholder batch runner is supplied.
A1 can produce the missing environmental observations. It cannot supply missing source composition or authorize later effects.

## A1: Exact read-only admission inventory

D1 must identify the existing environment and provide its shell through an approved channel.
RTK must already exist on that environment. Stop if it is absent; do not install or bypass it.
Do not infer permission to boot, reconnect, resize, attach media, change networking, or retrieve tools.
Run each command separately from `/var/tmp`. Capture stdout, stderr, exit, and duration through the trusted operator channel.
The capture must remain private. Do not inspect a home directory, credential store, process environment, or authentication file.

```sh
rtk proxy uname -srm
rtk proxy cat /etc/os-release
rtk proxy getconf _NPROCESSORS_ONLN
rtk proxy free -b
rtk proxy df -B1 /var/tmp
rtk proxy cat /proc/self/cgroup
rtk proxy cat /sys/fs/cgroup/cgroup.controllers
rtk proxy cat /sys/fs/cgroup/cgroup.subtree_control
rtk proxy cat /sys/module/apparmor/parameters/enabled
rtk proxy cat /sys/kernel/security/lsm
```

Missing files remain unavailable evidence. Reading controller names does not establish effective delegation or enforcement.
Stop if the result differs from Linux aarch64, four available CPUs, 16 GiB guest-visible RAM, or 40 GiB free disk.
The RAM rule means exactly `17,179,869,184` bytes. Do not substitute configured VM memory.
The historical shortfall is not a current observation. Do not amend the requirement during inventory.
A1 permits no writes inside the guest. Its cleanup consists of closing the supplied shell after evidence capture.
The proposed A1 bound is 120 seconds total, ten seconds and 65,536 captured bytes per stream per command.
These are operator capture limits, not proved kernel controls or a new qualification envelope.

After explicit admission for executable-file reads, run this bounded static inventory from `/var/tmp`.
The interpreter must already exist at `/usr/bin/python3`; stop if it does not.
The command reads selected public executable files. It executes none of them and reads no authentication state.

```sh
rtk proxy /usr/bin/python3 -I -B - <<'PYCODE'
import hashlib, json, os, pathlib, shutil, stat
names = ('rtk', 'python3', 'codex', 'claude', 'bwrap', 'setpriv',
         'systemd-run', 'ip', 'nft', 'apparmor_parser')
result = []
for name in names:
    found = shutil.which(name, path='/usr/local/bin:/usr/bin:/bin:/usr/sbin:/sbin')
    if found is None:
        result.append({'name': name, 'status': 'unavailable'})
        continue
    path = pathlib.Path(found).resolve(strict=True)
    info = path.stat()
    if not stat.S_ISREG(info.st_mode) or info.st_size > 134217728:
        raise SystemExit('Refuse nonregular or oversized executable: ' + name)
    if str(path).startswith(('/home/', '/root/', '/run/user/')):
        raise SystemExit('Refuse private executable path: ' + name)
    descriptor = os.open(path, os.O_RDONLY | os.O_NOFOLLOW)
    try:
        before = os.fstat(descriptor)
        digest = hashlib.sha256()
        size = 0
        while True:
            data = os.read(descriptor, 1048576)
            if not data:
                break
            size += len(data)
            if size > 134217728:
                raise SystemExit('Executable grew beyond read bound')
            digest.update(data)
        after = os.fstat(descriptor)
        if (before.st_dev, before.st_ino, before.st_size, before.st_mtime_ns) != (
            after.st_dev, after.st_ino, after.st_size, after.st_mtime_ns
        ) or size != before.st_size:
            raise SystemExit('Executable changed during inventory')
        result.append({'name': name, 'path': str(path), 'bytes': size,
                       'sha256': digest.hexdigest(), 'mode': stat.S_IMODE(after.st_mode)})
    finally:
        os.close(descriptor)
print(json.dumps({'execution_allowed': False, 'files': result}, sort_keys=True))
PYCODE
```

Absence means unavailable. A hash proves bytes, not distribution integrity, version, loaded libraries, or qualification.
A2 must compare selected distribution integrity against `runtime-selections.json` before running any runtime.
It must collect the exact dependency/library closure and effective controls through a separately reviewed finite command set.
No retrieval, compiler probe, native version command, or installation follows automatically.

## A2 and Q1: Source-bound provider-free qualification

Start with CPython and the locked coordinator dependencies, RTK, the two selected native distributions, and the required Linux mechanisms.
Use Codex `0.160.1` and Claude Code `2.1.278`, with the frozen requested provider/model constraints.
Do not require Bun, Swift, .NET, CMake, or Ninja for initial coordinator/native qualification.
Node is required only if the observed selected wrapper actually depends on it.
An existing compiler is relevant only if an admitted helper preparation requires compilation.
No compiler or archive retrieval is authorized here.

The existing twenty-case contract is [phase-2c-v1.json](qualification/phase-2c-v1.json).
Retain allowed-grant, external-read, external-write, original-checkout, coordinator-state, symlink-escape, new-file-escape, and metadata-escape.
Retain network-egress, environment-credentials, repository-hooks, global-hooks, mcp-plugins-instructions, descendant-escape, cancellation, and deadline.
Retain credential-mediation, credential-free-validation, configuration-binding, and qualification-refusal.
Use synthetic credentials, fixed responses, independently observed native tools, and a separate credential-free validator.
Every enabled channel must pass the same complete profile twice. No partial historical observations compose into a pass.

The current source supplies these exact seams:

| Source | Binding and limitation |
| --- | --- |
| `linux_qualification_fixture.FrozenQualificationFixture` | Binds exact probe bytes, enabled file tools, synthetic nonce, configuration, and positive marker bytes. |
| `linux_qualification_fixture.serve_qualification_tls` | Serves fixed synthetic data. It cannot forward a live provider request. |
| `linux_qualification.OriginalQualificationProbes` | Requires the original parent, watchdog, deadline, and kernel ownership. |
| `linux_batch.OriginalQualificationCollector` | Requires original driver, bridge, exclusions, networks, broker, and same-owner qualification lane. |
| `qualification.assess_qualification` | Refuses missing, stale, unresolved, duplicate, failed, and unavailable records. Success means later authorization only. |
| `linux_batch_entry.OriginalLiveQualification` | Requires both original collectors and the original three-lane schedule. A copied receipt cannot reconstruct these objects. |

These provider-free source fixtures have exact test argv:

```sh
rtk proxy env -u PYTHONPATH PYTHONDONTWRITEBYTECODE=1 .venv/bin/python -m unittest tests.acceptance.test_phase_2d_qualification tests.acceptance.test_phase_2d_qualification_fixture
```

Their cwd is the admitted checkout root. Their inputs are the bound source and synthetic test fixtures.
Their outputs are unittest status and captured diagnostics. They create no operational platform qualification receipt.
The qualification test replaces kernel seams. Passing it cannot substitute for Q1 or authorize a native process.
These Linux-specific tests were not run during this preparation session.

### Exact incompatibility and missing invocation

The existing operational entry is `linux_batch_entry.main`, lines 995–1082.
It accepts one frozen plan under isolated Linux root startup, then calls `OriginalFiniteBatch.run`.
That method runs two synthetic lanes, then calls `authenticate_original_live` before its live lane.
It has no stage-only argument. Invoking it for Q1 would cross the required separate live admission boundary.
Do not invoke it under provider-free authority or stop it by an external timeout to simulate a valid stage boundary.
Its retention loop also intentionally keeps unknown resource ownership alive. Process exit is not its cleanup contract.

`FrozenBatchInputs.exact_chain`, lines 154–275, requires the Codex subscription README pilot, one check, and no review.
`prepare_codex_dispatch`, lines 327–429, likewise binds that pilot. Neither is a general frozen-corpus or Claude launch interface.
The public `crewshal` CLI offers discovery commands. It does not expose a calibration runner.
The older `qualify_phase_2c.py` always returns denial and launches zero workers.
The v22 native probe requires its prior manifest, fixed `/run` helper, and AppArmor policy. It is a tiny capability probe.
Do not reconstruct those historical inputs or present that probe as complete current qualification.

A direct collector call cannot use JSON alone: `_require_original` checks live driver, observer, installation, store, and original timer.
The collector's sole indexed production caller is `OriginalFiniteBatch.run`; exact source confirms the required object custody.
This bounded graph result does not prove the absence of every possible external operator composition.

The smallest missing capability is a reviewed provider-free invocation of the existing two-lane qualification sequence.
It must stop before authentication while preserving original ownership, timer, charge, terminal evidence, and retention.
A2 must provide its actual source, argv, plan, installed identities, and cleanup contract before Q1 admission.
This is an invocation-binding gap, not a reproduced defect in accepted software behavior.
Do not add a new executor, weaken an original-owner check, or authorize implementation through this packet.
If source changes become necessary, prepare one separately bounded source task under the existing Hermes rule.

## Q2: Live adapter and baseline conformance

Q2 requires current Q1 results, separate live authority, accepted credential treatment, approved destinations, and D3.
Requested identities remain OpenAI `gpt-6.1-sol` and Anthropic `claude-sonnet-5-5`, each at high reasoning effort.
Bind actual executable, distribution integrity, resolved provider/model, effective configuration, and native channel before each submission.
Use fresh contexts, no inherited global settings, hooks, plugins, MCP servers, fallback models, or coordinator retries.
Use official subscription routes only. No API key or metered fallback is admitted.
Do not extract credentials. Bind official managed authentication through independent separation evidence.

Use all ten `mandatory_actual_cases` from `baseline-conformance.json` for each enabled B0, B1, B2, and P channel.
Test matching inputs/budgets, fresh contexts, resolved identities, independent read-only review where applicable, and trusted checks/terminal capture.
Test scope/approval refusals, unavailable-check accounting, cancellation/timeout/restart, honest usage/cache accounting, and setup effort.
B0 has no reviewer. Record that difference instead of fabricating review evidence.

Propose one implementation submission per assignment for each channel: eight submissions total, four per runtime.
Propose fresh B1 review twice, P review twice on an ordinary task, and B2 review twice if supported.
This adds at most six reviews, three per runtime: fourteen Q2 submissions total, seven per runtime.
Each channel still needs all applicable actual cases. Fourteen submissions are a proposal, not proof of sufficient coverage.
If its finite fixtures require more submissions, stop and amend the bound before launch.

The exact Q2 invocation remains unavailable until A2 binds the native launch composition and effective configuration.
Use `prepare_runtime_contract`, `prepare_runtime_attempt`, collection, review, and verdict interfaces for P.
Their request records are inert and set `execution_allowed=False`. They cannot authorize an unsandboxed subprocess fallback.
Do not claim that stream normalization qualifies Claude credential separation or native tool containment.

B1 preparation must author only the frozen manual comparison procedure, not a general executor.
Bind its script bytes and operator steps: manual setup, one implementation, frozen candidate, captured checks, and fresh read-only review.
Its source is `conditions.json`, condition B1, contract `phase3a-b1-v1`.
It must preserve the same task, source, budget, scope, checks, and qualified environment as P.
Record manual translation and every correction. Review the script before conformance. Its absence is an authoring input, not missing permission.
B2 remains pinned Orka at `9e366915fc6cd6ede5aa47ac7a3b418a32ff528b`, without Crewshal wrapping.
Preserve failed secret, SSH_AUTH_SOCK, and hook exclusions, plus unavailable native/platform evidence.
If B2 fails, retain its rows and report the unavailable comparison. Do not replace it or claim B2 savings.

## C1 and C2: Corpus bindings, commands, and counts

Use the four exact repositories, revisions, archive digests, and tasks in the [original proposal](PHASE-3B-ADMISSION-PROPOSAL-2026-10-18.md#frozen-development-units).
Read URLs and byte counts from `corpus.json`; compare extracted files with `source-inventories.json`.
Use no download while the old transfer balance is zero.
Before extraction, bind an existing safe extraction procedure, exact inventory, byte/inode bounds, and owned destination.
Reject traversal, symlinks, aliases, conflicting entries, and unexpected inventory. No shell `tar` shortcut is admitted.
Dependency resolution remains separately admitted, with exact hashes, versions, rights, and read-only snapshots.
Keep writable caches and source copies separate per row. Validators have no network or provider credentials.

Every check uses its exact `argv`, `cwd`, prerequisites, and 900-second limit from `development-tasks.json`.
The original proposal lists their human-readable equivalents. Do not change selectors or shell-join argv arrays.
The Node check remains `runtime-tests/node/base64url-strict.test.ts`, not `runtime-tests/node/index.test.ts`.
Record baseline and candidate check results separately, with matching diagnostic/environment identities for known-red comparisons.
A required new API absent from baseline is not automatically a reproduced existing defect.

CPython `3.12.15` is required for Python checks. TypeScript checks require Node `22.14.0` and Bun `1.2.2`.
Swift checks require Swift `6.0.3` plus the actual compatible SDK, CMake, and Ninja where selected.
.NET checks require SDK `9.0.100`, the actual net8.0/net9.0 runtimes and target packs, and resolved NuGet dependencies.
Defer these corpus prerequisites until C1. Do not remove their dependent rows.
The first scheduled row is ordinal 1: `swift-1-compatibility`, B1, repetition 1, `B-implements`.
Therefore missing Swift blocks calibration at its first row. Running Python first would change frozen order.

| Planned measure | Exact calculation or bound |
| --- | --- |
| Development rows | 4 repositories × 3 tasks × 2 repetitions × 4 conditions × 2 assignments = 192. |
| Sealed rows, outside this batch | 4 × 6 × 3 × 4 × 2 = 576. |
| Each development condition | 48 implementations; 24 per runtime. |
| B0 reviews | Zero. |
| B1 reviews | 48, with fresh opposite-runtime review. |
| B2 reviews | At most 48, only where supported and qualified. |
| P reviews | Propose 32 required medium-risk reviews; omit review for 16 low-risk rows only under a recorded policy. |
| Calibration submissions | 192 implementations + at most 128 reviews = 320; at most 160 per runtime. |
| Q1 qualification profiles | Two fresh complete profiles per adapter: four profile attempts and 80 case verdicts. No live provider submissions. |
| Q2 proposed submissions | At most 14, including at most six reviews; seven per runtime. |
| Initial Q2 plus calibration | At most 334 submissions; 167 per runtime, before any separately approved remediation. |
| Historical submission ceiling comparison | 256 − 167 = 89 prospective remaining slots per runtime. This is arithmetic, not renewed allowance. |
| Task check definitions | 32 across the twelve selected tasks. |
| Scheduled candidate checks | 512: Python 128, TypeScript 144, Swift 128, .NET 112. |
| Fresh per-row baseline checks | Another 512, giving 1,024 baseline-plus-candidate invocations before remediation. |
| Q2 check upper bound | Four channels × two assignments × at most four selected checks × baseline/candidate = 64. |
| Combined task-check proposal | At most 1,088 baseline/candidate invocations, before any separately admitted recheck. |

The 128-review bound uses that proposed P policy. A stricter policy changes the count before admission.
No remediation is authorized in this packet. Any approved remediation consumes the same submission and time ceilings.
A changed candidate requires fresh affected checks and review. Preserve each failed attempt and its partial usage.
At four checks per amended attempt, `r` additional candidate validations add at most `4r` check invocations.
A subsequent review is another submission. Do not hide it inside an implementation count.

Managed authentication recovery permits at most two additional Responses submissions per logical request in the inspected Codex path.
For `L` logical requests, the conditional upper bound is `3L` Responses submissions, including the initial requests.
A native turn can make multiple logical requests. No verified finite `L` bound exists per turn here.
Therefore 334 native submissions do not imply at most 1,002 provider requests or a hard service-quota ceiling.
Proactive refresh has no proved global per-turn count cap. Claude recovery bounds remain unverified.
Stop admission if the owner requires a hard quota bound that the actual interface cannot enforce.

## Applicable resource and cost register

These are scope-specific historical limits. They are not current grants or proof of effective enforcement.
Do not substitute outer preparation limits for the smaller native profile.

| Scope | Preserved limit |
| --- | --- |
| Original synthetic manifest | Five-second deadline; ten-second probes; 65,536 output bytes; 32 PIDs; 134,217,728 memory bytes; one CPU; no image pull. |
| Direct native worker and sequential validator | 134,217,728 memory bytes each; zero swap; one CPU; 32 tasks; five seconds; commands ten seconds/65,536 bytes per stream. |
| Original aggregate diagnostic tree | 805,306,368 memory bytes; zero swap; one CPU; 128 tasks. |
| Original storage | Logical and allocated each 8,589,934,592 bytes; candidate 16,777,216; scratch 33,554,432 bytes. |
| Original fixture batch | Startup at most 120 seconds per fixture; two fixtures and cleanup at most 600 seconds; final 30 seconds reserved. |
| Original installation/timer | Origin before preparation; 570-second cutoff; 600-second end; 120-second startup; 30-second storage jobs. |
| Original native recovery | Five-second native origin before creation; one-second recovery grace; unchanged terminal ordering. |
| Proposed campaign preparation | One task unit at a time; four CPUs; 12 GiB RAM; 24 GiB disk. |
| Proposed separate corpus validator | Four CPUs; 8 GiB RAM; 8 GiB disk; 900 seconds per exact frozen check. |
| Proposed campaign time | Eight active preparation hours; 24 elapsed preparation hours; 90 minutes per task unit; 14 days after first qualified turn. |
| Historical evaluation proposal | USD 0 paid host; USD 0 metered API; at most 256 Codex and 256 Claude submissions; USD 200 API-equivalent planning ceiling. |
| Current evaluation authority | Zero money, zero subscription quota, zero paid-host spending. D3 must change concrete exposure before any live action. |

The corpus validator proposal differs from the original five-second native/validator profile.
No current qualification establishes that the larger corpus profile inherits original evidence.
The 900-second checks and 90-minute units also cannot fit inside one original 600-second lifetime batch.
A2 must bind distinct newly admitted owned units while preserving retained charges, or present an explicit amendment before execution.
Do not increase a source literal, reset an origin, reuse an original observer, or enlarge limits merely to pass.
The feasibility of current native versions inside 128 MiB and five seconds remains unknown.

The [toolchain amendment boundary](PHASE-3B-TOOLCHAIN-AMENDMENT-BOUNDARY-2026-10-18.md) retains the product transfer ledger.
Its 8,589,934,592-byte ceiling has no conservative balance after unknown installer traffic.
Known ISO/checksum traffic was 3,825,518,142 bytes. Unknown installer traffic consumes the remaining 4,764,416,450-byte allowance.
The four development archives total 2,777,282 bytes. All prospective dependency/tool transfer bounds remain incomplete.
The last VM-plus-ISO allocation was 9,093,566,464 bytes, exceeding 8 GiB by 503,631,872 bytes if both count.
These are dated observations. A1 must not replace them with guessed current values.
Proposed 16 GiB cumulative transfer, 40 GiB infrastructure separation, and revised retained-data accounting remain unapproved.
The last visible guest RAM was 16,728,174,592 bytes, short by 451,694,592 bytes.
No current guest capacity is asserted. No transfer balance resets when a host or file disappears.

Separate historical development-route archive/package charges remain 10,008,484,533 and 116,542,541 bytes.
Their total is 10,125,027,074 bytes. They are not a new product download allowance or a reconciled product ledger.
Keep parked build limits: two jobs, 1,800 seconds through final evidence, and 8 GiB aggregate growth.
Keep parked Hermes limits: one submission, 600 seconds, one 15-second cleanup allowance, and a 630-second ceiling.
Neither parked envelope governs or authorizes this product batch.

Record planned bounds, independently observed enforcement, historical charges, service quota, estimates, and actual billing separately.
Use the frozen disjoint token formula, including failures and review. Unknown categories make the estimate unknown.
A token estimate is neither measured billing nor a hard financial/quota cap.
Stop new turns if unknown usage prevents a reliable next-turn estimate check.

## E1: Evidence, refusals, and cleanup

Use exclusive owned private roots with `0700` directories and `0600` files for admitted mutable evidence.
The proposed `/var/tmp/crewshal-phase3b-v1` root must not exist or alias another object before creation.
Its creation, source staging, and dependency operations require exact admitted commands after A1; none ran here.
Bind source/task/model/policy/scope/checks and initial candidate before launch. Bind resulting candidate only after capture.
Capture real process exit, runtime terminal status, stdout/stderr digests, usage, checks, and independent review separately.
Model claims, success strings, copied receipts, and matching local measurement files cannot establish trusted observation.

Refuse changed inputs, missing qualification, uncontrolled channels, exposed credentials, unbounded recovery, and unavailable mandatory tools.
Refuse source mutation during validation, stale candidate/approval, failed checks, unknown side effects, and exhausted resources.
Stop after lost side-effect responses. Reconcile operation identity before any separately approved retry.
Preserve failed, blocked, unsupported, interrupted, cancelled, unknown, and unattempted rows in the denominator.
No failed, no-op, unavailable, or blocked work supplies setup savings over completed work.

After capture, verify owned process, mount, file-handle, namespace, loop, and backing ownership independently.
Remove only verified batch-owned source copies, caches, and dependency scratch after their cleanup gates pass.
Retain all unresolved objects at full reservation. Retention does not grant release, retry, reuse, or more capacity.
Do not delete historical guests, ISO, original dirty files, custody, or unknown resources.
Retain private raw evidence until an explicit owner disposal decision. Publish sanitized digests and reproducible public inputs only.
No cleanup command is proposed for unknown current guest resources. A1 creates none.

Keep protocol order, cache rules, thresholds, failures, quality graders, and the final owner decision unchanged.
The later Phase 3C gate still needs verified sealed commitments and two independent human quality graders.
Do not inspect custody during this preparation or replace agent reference annotations with claims of human ground truth.
The owner retains GO, MODIFY, or ABANDON. Four held-out clusters support exploratory comparisons only.

## Decisions and stopping boundary

| Decision | Exact scope and present disposition |
| --- | --- |
| D1 | Reopen only A1 read-only inventory through an owner-supplied existing Linux shell, within its stated capture bounds. No startup or effects are included. Pending. |
| D2 | Review A1 and provide the exact provider-free invocation that preserves original ownership and stops before authentication. No implementation or operational authority follows. Pending capability binding. |
| D3 | After D2, approve the exact Q1/Q2/C1/C2 commands, profiles, lifetime/resource amendments, egress, transfer/storage balance, subscription exposure, and quota uncertainty. Not ready for approval. |

Do not request approval for Q1–C2 while their actual commands and effective profiles remain unbound.
Do not ask the owner to approve a fictional complete inventory or a new general executor.
The smallest next action decision is D1. The smallest downstream capability gap is D2.
A1 supplies actual platform, executable, and controller identities required to bind D2 to a current profile.
Further offline composition review can precede A1, but it cannot fabricate those current identities.
This boundary supplies a concrete inventory batch and an audited staged scope, including its exact source incompatibility.
The requested fully executable campaign packet remains incomplete because Q1–C2 lack required command bindings.
It does not claim that the entire operational campaign is executable or that Phase 3B is complete.
Use the [next-session prompt](PHASE-3B-PRODUCT-ADMISSION-NEXT-SESSION-2026-11-29.md) and stop at its single boundary.
