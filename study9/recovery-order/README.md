# After an interruption, lead with what the caller asked for

In a five-run synthetic Chrome pilot, playback started in about a quarter of a second after a typed correction. Moving the answer ahead of the acknowledgment changed when the first useful information arrived. The cancellation answer started in 0.46–0.74 seconds. The price amount started in 0.52–0.66 seconds when the amount was also moved to the front of the answer. The full cashback condition still took 8.18–8.56 seconds to finish in that price variant.

| Replacement answer | Order | Playback | First factual phrase starts | Required condition finishes |
| --- | --- | ---: | ---: | ---: |
| Cancellation | Acknowledgment then answer | 0.26 s | 2.32 s | 5.08 s |
| Cancellation | Answer alone | 0.24 s | 0.46–0.74 s | 3.24–3.42 s |
| Price | Acknowledgment then answer | 0.30 s | 4.16–4.30 s | 9.52–9.86 s |
| Price | Answer alone | 0.23 s | 2.23–2.37 s | 7.57–7.99 s |
| Price | Answer alone, amount first | 0.20 s | 0.52–0.66 s | 8.18–8.56 s |

For cancellation, the condition is the complete no-charge window. For price, it is the cashback and its required presentation. All timestamps start at the typed correction. Decimal ranges represent disagreement between two offline decoders, with one observation per row. The smaller decoder did not locate the exact cancellation condition in the acknowledgment control. Its result is missing for that row.

## Why the stale clip stayed silent

Each run held a successful authorization response for the old clip until after an actual Chrome interruption, then delivered it. The old clip never started in any run. All five old leases returned HTTP 409 when retried, and all replacement clips completed. Playback and alignment used the exact SHA-256-matched WAV received by Chrome for the replacement. The assembled control joined the acknowledgment and approved answer. The first four rows used the same approved answers and cache seed within each direction. The fifth row changes the price wording order and uses the cached approved asset for that wording.

The amount-first variant saved about 1.71 seconds to the price compared with the answer-alone wording. The same variant took 0.57–0.61 seconds longer to complete the cashback condition. First sound, first fact, and completed terms are three distinct measurements.

## Scope and verification

These are muted-browser software measurements on synthetic callers and typed corrections. They do not measure what a real caller hears, comprehension, or production tail latency. The isolated policy is off by default and applies to the synthetic pack only. Forty-eight focused Node tests passed, including checks for exact approved text, pending call state, the synthetic boundary, and hard-stop behavior.

The pilot lost two setup attempts. The first selected a missing bundled browser. The next passed the replacement action to a harness check expecting the original action. Both attempts have no usable timing rows. The reported runs use the installed Chrome and the corrected labels.

The [receipt](receipt.json) records the clock, WAV hashes, timing, and stale-playback outcomes. With Python 3 and Lean 4.36.0, run `python3 verify_receipt.py`. Lean checks the suppression values recorded by Chrome, the supported timing comparisons, and both the faster price onset and later cashback completion. Mutating an old-playback count made verification fail.
