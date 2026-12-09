# R3 completion model and review preflight

Codex ran one metadata diagnostic under the owner's headless instruction.
The prompt asked for `OK` in an empty working directory. Codex supplied no repository data.
The managed ChatGPT endpoint returned `gpt-6.1-sol` in the completed response.
The diagnostic matched its response ID to the owned turn. The app server exited `0` in 40.206 seconds.

The isolated Codex build records only the response ID and the model field from the completed response body.
The existing receipt still supplies the owned thread and turn. Crewshal matches both records by response ID.
If both the header and the body report a model, Crewshal requires agreement.
The diagnostic does not change Codex routing behavior.

## Installed R3 result

The source passed 37 focused tests, Ruff, and mypy.
The `0.31.8` wheel built and installed offline. The installed CLI prepared and ran the staged workflow.
Its wheel SHA-256 is `dae51acb39eca07cc64f9128d3e71cfc5a9375ecb0233ebaf855cd3b3840314a`.
The installed workflow used the fixed 59-file projection and one writable file in the disposable copy.
The trusted baseline failed as expected. Its receipt is `bf79b837332e16b949f12a3bcc6d61d33771a3960de1c2201a5e57ed602f6ed2`.
One admitted implementation completed in 48.941 seconds. Its receipt is `0aaf2253e6500bfb29a0b3ff264f23db05243e833b6e59cab1ba646c27060352`.
All three completed responses reported `gpt-6.1-sol`. Independent readback verified `openai` and the model for the owned turn.
The only changed path is `src/crewshal/review.py`.
The protected snapshot is `d95a50aba8f5cd553e477584938dd0cb016f52bdbfc2472f2f05819bb7fd6795`.
Its trusted check passed. The capture is `ff282c11b1ecd2b3def66ef032b613b1497291d481eb4fbba39924a14eacae87`.

## Claude review boundary

The first review admission used a digest computed from the sorted JSON export. The coordinator refused it before process launch.
Codex used the exact profile digest retained in the plan policy and recorded the separate admission.
The review stage stopped at Claude Code authentication. It submitted no review request.
The retained result is `ae4f29d56d3492983cefc7ee9dfec8b81935386c67b8918050f2158638138942`.
Two metadata checks reproduced the same signed-out state and the same stdout digest. One used the review sandbox.
The required independent review remains pending. Preserve the failed preflight and all native attempts.

The owner must sign in to Claude Code with the managed subscription.
After sign-in, verify the current subscription through native auth status.
Prepare a fresh exact review operation that binds the retained candidate, check, and verified implementation evidence.
Use the existing no-replay rule for the failed preflight. The current CLI refuses a second review attempt on that run.
Continue through a bounded review-only recovery that preserves both attempt records.

Private evidence is under `crewshal-r3-native.rdUCcv/body-model-probe`.
It contains the diagnostic, exact producer patch, installed wheel, stage, operations, and independent readback.
