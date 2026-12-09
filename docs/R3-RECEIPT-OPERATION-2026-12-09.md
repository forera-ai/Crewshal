# R3 live receipt operation

Codex executed the receipt-enabled R3 plan under the owner's headless instruction on December 9, 2026.
The installed Crewshal `0.31.6` wheel used the fixed 59-file projection and one writable file in a disposable copy.
The bounded launch used the isolated Codex `0.167.0` build and its verified sibling Code Mode host.
Codex recorded separate exact task, launch, and candidate decisions under the owner's delegation.

| Evidence | Result |
|---|---|
| Trusted baseline | Expected failure captured, `c857bd862eafcd6731e8a9f30800c02503de18f9d37892185e8df7d28ad0b42f` |
| Native implementation | One completed turn, `00e13e960e025520c22175467b3dd3357bc75450b0ebbd29361bd47ccf19b327` |
| Protected candidate | `d95a50aba8f5cd553e477584938dd0cb016f52bdbfc2472f2f05819bb7fd6795` |
| Trusted candidate check | Exit `0` in 0.270 seconds, `feca95ef04d85300f16f03060a779ebf14e8795ee19ce1c95417f509dc4f00aa` |
| Formal Claude review | Pending. The implementation identity gate stayed closed. |

The app server completed in 52.685 seconds with complete stdout and stderr.
Independent comparison found one changed path, `src/crewshal/review.py`.
The protected snapshot digest matches the December 8 candidate.
The first shell wrapper stopped before launch because it used a read-only shell variable. The corrected wrapper submitted one turn.

Independent readback verified both retained stream digests.
Stderr contains one startup PATH warning and three structured response receipts. Each receipt records a missing model.
The same-process backend usage reply contains explicit null thread usage.
The observed model, provider, subscription accounting, billing, and descendant ownership remain unknown.
The coordinator retains one implementation attempt and zero review attempts. No Claude authentication or review ran.

## Continuation

Preserve the exact candidate and check. Preserve all consumed attempts and their receipts.
Use saved evidence to investigate a supported value that binds the reported model to a completed response.
The public Responses API defines a response model field. Its availability on the managed ChatGPT route remains unverified.
The pinned Codex parser reads response model headers. This run supplied no usable header value.
Verify any new model evidence path before preparing another live operation.
[Public response schema](https://developers.openai.com/api/reference/cli/resources/responses/methods/create) · [Pinned Codex parser](https://github.com/openai/codex/blob/086ccc833bc9cf01024ad2dd6af7dbd421b6bf9a/codex-rs/codex-api/src/sse/responses.rs#L198-L211)

Use the [current handoff](HANDOFF.md) and [ordered plan](DEVELOPMENT-PLAN.md#ordered-delivery-and-acceptance).
The local `crewshal-r3-coordinator.LEugdQ` directory retains the stage, decisions, receipts, and final inspection.
