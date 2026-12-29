# Field guides from the experiments

A caller can hear your bot in a quarter of a second and still spend eight seconds waiting for the terms. I was watching the wrong clock. That turned out to be a pretty good description of the rest of this work, too. A smaller prompt, a neatly formatted answer, and a clean patch each tell you one thing. You still have to check what happens next.

| If you're working on | Start here |
| --- | --- |
| A caller who interrupts while your answer is getting ready | [Get to the answer](voice.md) |
| A local thinking partner or a patch-writing model | [Give the small model a job it can finish](local-models.md) |
| Turning a suggestion into something someone can act on | [Check it again at the last step](checked-actions.md) |
| Claims about copying decisions between models | [Change the answer labels and run it again](model-surgery.md) |

## What we can show

- **Voice and prerendering.** Cached recovery began in roughly a quarter of a second. Answer-first recovery brought cancellation and the price amount under one second in a small synthetic pilot. Putting the cashback condition next to the amount moved median completion from 8.20 to 8.58 seconds down to 6.10 to 6.20. All six late permission retries in that paired trial were rejected, with no stale playback. [Recovery order](../study9/recovery-order/README.md) · [Full disclosure timing](../study9/cashback-adjacent/README.md) · [Voice demo](../study9/voice_demo/README.md)
- **Headroom on Oracle and Qwen on the laptop.** Large synthetic logs fell from 57.37 to 13.19 seconds. JSON fell from 57.57 to 38.50 seconds. A short note went from 5.13 to 6.53. In EFFORT-shaped tests, the smaller prompt preserved the governing facts and the model still recommended acting after a denial and spending over budget. [Two-box benchmark](../study9/oracle-headroom-laptop-model/README.md) · [EFFORT attachment test](../study9/effort-attachment-compression/README.md)
- **Local assistant and coder.** Streaming exposed words earlier, while just one of six baseline replies had a useful opening and a grounded full answer. The deep-review and code lanes were tested separately. On the first coding pass, MiniCPM fixed two of three small Python tasks. One bounded repair passed the third task’s original tests, and the applied fixture patch passed 360 additional seeded checks. [Streaming](https://github.com/stevenammer/routing-model-surgery/tree/main/results/local-assistant-stream) · [Deep review](https://github.com/stevenammer/routing-model-surgery/tree/main/results/local-assistant-deep-review) · [Coder](https://github.com/stevenammer/routing-model-surgery/tree/main/results/local-coder-feedback)
- **EFFORT and See / Spec / Send.** The staged EFFORT thread has a local approval or budget check before promotion to NOW. It passed 542 app tests and a simulated screen flow with SQLite. The public reviews are open. They cover native EFFORT evidence and the See / Spec / Send offline quickstart and dependency audit. [Native check](../study9/effort-native-checked-actions/README.md) · [EFFORT review](https://github.com/stevenammer/effort-demo/pull/2) · [See / Spec / Send review](https://github.com/stevenammer/see-spec-send/pull/33)
- **Model surgery and Lean.** Final-token patches moved answers in the tested Qwen checkpoint, where crossed controls showed a strong answer-letter effect. A small trained scheduler transferred a decision while preserving the recipient’s appointment in 347/360 generated cases across three model pairs in one replication. A held-out encoder transfer failed to beat editing the recipient’s own representation. Lean checked specific rules and receipt arithmetic. [Research index](https://github.com/stevenammer/routing-model-surgery/tree/main/results) · [Transfer and rechecks](https://github.com/stevenammer/routing-model-surgery/tree/main/results/commit-boundaries)

The measurements are synthetic. The voice work still needs spoken corrections and physical listening. The staged phone work still needs on-device acceptance. These results don’t give the voice or local coder permission to act on a live call or repository.

## Independent review

AGY’s read-only review drew the same practical connection between checked facts and a final freshness check. It pointed to the six browser runs for scoring, which are now scored and posted above. Its follow-up math research stopped at a quota error. The proof and deployment claims in this index come from the linked source receipts.
