# Measure when the answer actually reaches its first fact

A cached price answer can start playing before two seconds and still delay the price. In this synthetic browser test the original cached reply started at **1.83 s**, but its price cue began at **3.83–3.97 s**. Moving the amount to the front of the same approved sentence brought the cached price cue to **2.09–2.23 s**. Both local decoders recognized the condition for receiving cashback in the rewritten reply.

| Synthetic case | Cache | Browser playback | Factual cue begins | Factual cue completes |
| --- | --- | ---: | ---: | ---: |
| Price, original wording | Hit | 1.83 s | 3.83–3.97 s | 4.59–4.87 s |
| Price, amount first | Hit | 1.77 s | 2.09–2.23 s | 2.89–3.17 s |
| Price, original wording | Miss | 7.60 s | 9.60–9.74 s | 10.36–10.64 s |
| Price, amount first | Miss | 7.38 s | 7.70–7.84 s | 8.50–8.78 s |
| Cancellation | Hit | 1.75 s | 1.97–2.25 s | 4.75–4.93 s |
| Cancellation | Miss | 5.75 s | 5.97–6.25 s | 8.75–8.93 s |

The wording change saved **1.68 s inside the price recording** by both alignments. Cached browser-to-cue time improved by **1.74 s** in these observations. The amount-first price cue was still later than two seconds with both decoders. The cancellation cue straddled the two-second threshold depending on which decoder was used.

The harness ran at normal playback speed, matched the exact browser WAV to its response and SHA-256 digest, and waited for the corresponding completed playback receipt. The cached and uncached captures for each wording had identical WAV digests. Browser timing uses the last energy-detected speech. We added cue offsets from local Whisper base.en and tiny.en using fixed phrases. The ranges show disagreement between those decoders. They are neither confidence intervals nor calibrated physical sound measurements. One invented question was used per case and wording.

The first capture implementation expected the turn ID in the playback header. It recorded no matching WAV, so that run was excluded and the join was fixed to use the audio request. A first wording edit changed an opener outside the measured path and produced identical played bytes. That attempt was excluded. The final synthetic pack changed only the direct price template and kept the cashback condition. Twelve focused capture and alignment tests and 27 focused pack and interruption tests passed.

[Normalized results](receipt.json) · [Recompute timings](verify.py) · [Earlier browser playback checkpoint](../runtime-checkpoint/README.md)
