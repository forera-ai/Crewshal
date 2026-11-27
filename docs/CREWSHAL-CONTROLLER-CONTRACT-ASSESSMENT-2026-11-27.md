# Supported descendant-controller contract assessment

Date: 2026-11-27. Package checkpoint: `0.27.30`. Crewshal skill: `1.0.0`.
Base: `5ca121a057ab6267d9bedaf8e1373ea22b657ee1` on `codex/phase1-architecture`.
Delivery revision: the commit containing this record.

## Result and amended evidence authority

The owner permitted continuation without unavailable historical evidence or generation of fresh evidence.
Codex generated a fresh current baseline and completed one bounded controller contract assessment.
The candidate route combines descendant-scoped EndpointSecurity observation, audit-token process signals, and client synchronization.
This assessment identifies exact interface limits and a concrete conditional composition for further study.
It also prepares optional vendor questions without making an external answer a uniquely necessary prerequisite.
It does not establish an accepted complete controller, executable build proposal, or helper approval request.

The recorded historical private root is unavailable at its exact path.
Its original manifests, runners, tool-query bindings, event captures, and prior review bytes remain unavailable.
Fresh evidence cannot reconstruct those observations or prove their preservation.
Historical attempts remain consumed. Dated public records retain their historical meaning.

## Current capability evidence

The host reports macOS `27.3`, build `26C5047e`, arm64. The selected installed SDK reports macOS `27.2`.
Fresh evidence captures eight installed contract files, their hashes, and a baseline of `1,389` tracked regular files.
The selected Python executable and installed `eslogger` executable pass strict signature verification with exit `0`.
The Python signature exposes no EndpointSecurity client entitlement. The `eslogger` signature contains that entitlement.
The current `estrace --list-events` query exits `0`.
Its installed manual excludes application API use, disclaims schema stability, and excludes AUTH events.
Therefore, this diagnostic cannot supply the supported application controller required here.
These observations concern the inspected executables only. They establish no universal host-capability absence.

The installed libraries resolve these selected interfaces:

- `es_new_descendants_client`, `es_subscribe`, `es_sync_client`, `es_set_deadline_miss_mode`, and `es_delete_client`.
- `proc_signal_with_audittoken` and `proc_terminate_with_audittoken`.

Resolution establishes symbol availability only. No selected function was invoked, and no loaded-image provenance is claimed.

## One candidate route and its limits

| Required operation | Inspected contract | Remaining limit |
| --- | --- | --- |
| Admission before payload work | `es_new_descendants_client` creates a scoped client; subscription interfaces select and inspect events. | No client was created. No entitled implementation passed admission. |
| Recursive observation | The descendant-client contract includes existing descendants and later recursive forks and executable changes. | The inspected text does not expressly resolve scope retention after reparenting or client failure. |
| Exact process identity | EndpointSecurity events provide process audit tokens. | Executable transitions require current event identities. PID identity alone is insufficient. |
| Individual termination | The SDK declares token signal and termination functions in `libproc.h`. | Their complete supported public lifecycle contract remains unresolved. No signal was sent. |
| Queue synchronization | `es_sync_client` processes a queue marker after preceding messages. | Client destruction also invokes callbacks. Callback arrival alone cannot establish live-client closure. |
| Notification loss | Sequence fields reveal gaps between received messages. | A caller sentinel could expose a previously unseen final gap. Its full causal cut remains unverified. |
| AUTH failure behavior | Fail-closed mode denies specified AUTH operations after missed deadlines or full-queue drops. | This contract does not establish termination of existing descendants after observer failure or lost NOTIFY records. |
| Complete stop and closure | The inspected route supplies observation and individual-operation interfaces. | No supported race-free complete termination protocol has been established by this assessment. |

Apple documents the descendant client's [recursive scope and entitlement requirement](https://developer.apple.com/documentation/endpointsecurity/es_new_descendants_client(_:_:)).
Its [synchronization documentation](https://developer.apple.com/documentation/endpointsecurity/es_sync_client(_:_:)) describes queue ordering and destruction callbacks.
The [deadline miss documentation](https://developer.apple.com/documentation/endpointsecurity/es_set_deadline_miss_mode(_:_:)) defines AUTH failure behavior.
Exact installed-header reads supply the selected sequence, signature, and lifecycle details recorded above.
The unfinished complete protocol is a limit of this assessment. It is not proof that every supported host mechanism fails.

Apple's published libproc wrapper returns zero or an error number for `proc_signal_with_audittoken`.
Published implementation source does not establish the installed OS's complete supported lifecycle contract.
The proposed finite token fixture therefore remained not run.
Its outcome could characterize individual signalling, but could not establish complete termination and closure by itself.

Apple requires applicable authorization for a [restricted EndpointSecurity entitlement](https://developer.apple.com/documentation/xcode/signing-a-daemon-with-a-restricted-entitlement).
An entitlement declaration alone does not establish effective entitlement authority.
An entitled helper alone would also leave the complete lifetime protocol unverified.
No account, certificate store, provisioning profile, or credential was inspected.

## Conditional caller-sentinel composition

The descendant-client contract includes caller NOTIFY events.
The synchronization contract says the associated event is enqueued before a syscall returns to its caller.
These contracts identify a specific composition worth further assessment.

1. Admit the same live client and verify required subscriptions and unmuted scope before payload work.
2. Bind an initial observed sentinel to the exact caller identity, private file object, and client epoch.
3. Track every required lifecycle event and executable-token transition through the same ordered client stream.
4. After provisional owned-set closure, complete a second caller syscall that generates an identifiable NOTIFY event.
5. Require that exact sentinel record and contiguous sequence evidence through it. Refuse missing or contradictory evidence.
6. Require the same live client and successful synchronization outside its handler. Refuse destruction-triggered completion.

If the sentinel is delivered, its sequence can expose a previously dropped final lifecycle notification.
If the sentinel is dropped, its absence must refuse closure.
The absence of a dedicated terminal-watermark function does not disprove this composition.
The callback alone remains insufficient, and a sentinel alone does not establish that every owned process has stopped.

The remaining proof must bind descendant events to the finite cut and establish complete ownership through reparenting.
It must cover concurrent fork and executable transitions, token-specific termination, observer failure, and evidence-write failure.
The initial and final sentinel identities, muting checks, sequence rules, and client epoch require exact acceptance conditions.
No live sentinel experiment or native implementation ran. This section is a conditional protocol analysis, not qualification.
The requirement permits a documented composition. It does not require a single atomic whole-subtree operation.

## Exact next action

Complete the bounded read-only protocol proof for the caller-sentinel composition before proposing a native helper action.
Map each required causal and lifecycle condition to an exact supported contract or an explicit unresolved assumption.
Use the following optional vendor questions only for contract points that remain unresolved. They have not been sent.

1. Does descendant-client scope retain an admitted process after its parent exits or the process is reparented?
2. Which supported operation or composed protocol stops the complete owned population despite concurrent forks and executable transitions?
3. What lifetime restriction remains after client crash, deletion, disconnect, or subscription loss?
4. Which causal conditions let an observed caller sentinel and sequence counters establish complete delivery before its cut?
5. What additional synchronization or loss interface is required, if that composition cannot establish the finite cut?
6. Is `proc_signal_with_audittoken` supported public API here, and what are its return and executable-transition guarantees?

Any necessary answer must identify exact interfaces, OS versions, entitlement requirements, and independently observable completion conditions.
Individual-process signalling, entitlement availability, and queue drain alone do not satisfy the complete requirement.
No helper compilation, signing, installation, privilege change, or native build decision is requested.

## Evidence, verification, and closed gates

The skill-authorized governance context selected `gpt-6.1-sol` through trusted delegation metadata.
The checkout started clean with canonical `origin` and synchronized version `0.27.29`.
RTK reports `1.2.0`. The required installed skills and project instructions were read.
Initial Graph Verify evidence uses generation `2026-11-03T15:37:25Z`.
Publication coverage reports generation `2026-11-27T19:55:25Z`, with changed metadata for HANDOFF and this assessment.
Exact final source reads cover those changes.
Installed contracts lie outside the Crewshal graph and use exact-source fallback.
Graph coverage remains best effort and proves no exhaustive host coverage.
The synthetic Jev check returned probability `0.99`, confidence `0.98`, reported cost `0`, and latency `239` milliseconds.
Actual total billing remains unknown.

Fresh private evidence resides in the separately named `crewshal-controller-20261127-225b6uj3` directory in the owner's private evidence area.
It contains the owner amendment, baseline, command records, copied contracts, signatures, source references, assessment, and unsent clarification.
The private closure record binds the final diff, review, checks, environment, and delivery revision.
Publication checks passed whitespace, all `23` frozen artifacts, synchronized version/import, local links, historical text, and exact seven-file scope.
Scope verification preserves `1,384` tracked files outside publication scope.

No current descendant fixture, EndpointSecurity client, payload, process signal, helper, native configuration, compiler probe, or compilation ran.
No candidate edit, image, guest, Linux, service, credential, model, authenticated-route, or Hermes worker action ran.
Product suites, Ruff, mypy, wheel builds, and package installation remain not run for this documentation checkpoint.
Linux checks remain deferred under ADR 0009.
Complete build controls retain two parallel jobs, `1,800` seconds including cleanup and evidence, and at most `8 GiB` new files.
All source budgets remain consumed. The separate translator budget remains unused.
Current model readiness and loaded model-library identity remain unverified.
All `192` development rows remain planned. All `576` sealed rows remain unexposed.
Product writes, campaigns, evaluation, merge, deployment, and releases remain closed.
Use the [continuation and exact inputs](CREWSHAL-CONTROLLER-CONTRACT-NEXT-SESSION-2026-11-27.md).
