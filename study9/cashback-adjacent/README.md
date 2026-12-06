# Keep the price and its condition together

Across three paired synthetic Chrome runs, moving the cashback clause directly after the price shortened median time to the end of the condition by **2.10 to 2.38 seconds**. Both offline decoders put all three new playback receipts under the seven-second descriptive target. Price onset remained under one second in all six observations.

| From typed correction | Price first, package details before condition | Price and condition together |
| --- | ---: | ---: |
| Median playback start | 0.22 s | 0.22 s |
| Median price onset, two decoder estimates | 0.54 to 0.68 s | 0.48 to 0.68 s |
| Median complete cashback condition, two decoder estimates | 8.20 to 8.58 s | 6.10 to 6.20 s |
| Required condition completed within seven seconds, both decoders | 0/3 | 3/3 |

The comparison moved the complete cashback sentence ahead of the package description. It preserved the price, conditional cashback, required presentation, package, and inclusions. The normal offline fact check approved the new clip before the browser run. Every replacement was an exact cache hit. All six old WAVs stayed silent after Chrome received a late HTTP 200 permission response for them. All six old leases returned 409 on retry, and all six replacements completed.

Runs used one fixed synthetic caller question and typed correction, with an alternating pair order of control-first, candidate-first, control-first. Each policy reused a single verified WAV across its three runs. These observations repeat the browser execution of two assets. Decoder ranges are alignment disagreements, and the sample supplies no production percentile, naturalness or physical-listener latency estimate. The research candidate remains isolated in the synthetic pack.

The [receipt](receipt.json) has all six browser observations and both decoder estimates. Run `python3 verify_receipt.py` with Lean 4.36.0 to check the recorded arithmetic and suppression values. A stale-playback mutation flipped verification to failure. The focused Node suite passed 32 tests.
