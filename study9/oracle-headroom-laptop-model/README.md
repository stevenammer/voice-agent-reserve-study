# Headroom on Oracle, model on the laptop

Remote compression shortened two larger synthetic requests before they reached the laptop model. The model returned the same correct answer in both arms for all three examples. The short note kept its original token count and took longer through Oracle.

| Input | Laptop tokens, direct → split | Full response time, direct → split | Answers, direct then split |
| --- | ---: | ---: | --- |
| Repeated log lines | 1218 → 226 | 57.37 → 13.19 s | exact, exact |
| Short prose control | 75 → 75 | 5.13 → 6.53 s | exact, exact |
| JSON records | 1166 → 740 | 57.57 → 38.50 s | exact, exact |

## Method

One Qwen3.5-2B Q4_K_M instance ran through llama.cpp b13006 on two CPU threads on a laptop. Each invented input ran twice, once sent directly to the model and once sent to Headroom 0.45.0 on a separate ARM server for compression before reaching the same laptop model. Both arms used fresh prompt processing, the same generation controls, and one case at a time. The hosted compressor used its offline library. The tokenizer profile named gpt-4o was used only for local compression sizing. All token counts in the table come from the real Qwen runtime. No model generation happened on the ARM server during a split request.

Timing includes the laptop response and, for the split arm, the private SSH round trip with one-shot Python startup and compression. The three synthetic pairs are a demonstration with fixed test answers. A permanently running proxy, real EFFORT traffic, phone behavior and concurrency need their own measurements.

For a split request to save time, the laptop inference time saved has to exceed the remote round-trip cost. The short prose control shows the overhead when there is nothing useful to compress. A speed win still requires the answer to preserve the fact the user asked for.

An initial preflight with the Qwen tokenizer label returned the original text after an optional dependency was missing. The reported run uses the validated offline tokenizer profile. An exploratory long direct prompt was stopped before completion and is excluded. The final fixture sizes fit within the request time budget.

The arithmetic behind that break-even condition checks with Lean 4.36.0 in [BreakEven.lean](BreakEven.lean). The [fixtures](fixtures.json) and [measurement receipt](receipt.json) provide the inputs, answers, timing and prompt counts.
