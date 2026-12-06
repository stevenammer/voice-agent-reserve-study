# Can a prerendered voice reply survive a late change?

In two scripted Chrome scenarios, an authorized reply assembled from cached clips started 238–297 ms after the caller's typed correction. Rendering that recovery reply from scratch took 5.20–6.80 s. The first factual cue in the assembled audio started 2.30–4.30 s after the correction. The greeting and acknowledgment played earlier.

| Late change | Recovery method | Browser playback starts | First factual cue starts |
| --- | --- | ---: | ---: |
| Price → cancellation | Render from scratch | 5.20 s | 7.28 s |
| Price → cancellation | Exact recovery WAV | 0.22 s | 2.30 s |
| Price → cancellation | Assemble cached clips | 0.24 s | 2.30 s |
| Cancellation → price | Render from scratch | 6.80 s | 10.68–10.80 s |
| Cancellation → price | Exact recovery WAV | 0.20 s | 4.08–4.20 s |
| Cancellation → price | Assemble cached clips | 0.30 s | 4.16–4.30 s |
| Cancellation → price | Exact WAV, old permission response delivered late | 0.26 s | 4.14–4.26 s |

## What crossed the browser

Each scenario used a synthetic microphone question and an actual Chrome interruption control after the original WAV was available. A typed correction changed the requested action. Across seven valid runs, the old audio never emitted a browser playback event, the old lease returned HTTP 409 on retry, and the replacement completed. The final row held a successful response from the old authorization request, then released it to Chrome after the interruption. That old clip still never started.

Seeding the ordinary direct-answer WAV did not yield an exact hit for the recovery wording. The assembly trials seeded separate acknowledgment and answer clips and omitted the full recovery WAV. The current response text had to match the ordered fragments, the fragments had to pass the content identity checks, and the joined text went through the existing fact check. The first assembly attempt returned HTTP 422 because the result carried a disk lookup key where the release path expected the renderer identity. The corrected result carries the checked content identity. Restoring the faulty value in an isolated copy made the renderer regression test fail.

## How to read the timings

The clock begins at typed correction submission. Playback start is Chrome's playing event. Factual cue timing adds a recognized word offset from the same WAV, matched by SHA-256 to the completed browser receipt. The two offline decoder variants both located the price cue. The smaller decoder misread a word in the cancellation condition and did not locate the exact cue. The cancellation measurements use the other decoder. The ranges show decoder disagreement. The [machine-readable receipt](receipt.json) also gives cue completion times.

This is a synthetic replay with one measured run per table row, muted browser output, and two question directions. It does not establish a percentile, physical listener latency, performance with spoken corrections, or a live customer result. The next test should compare the current recovery order with a verified fact-first order while keeping the answer, interruption, and measurement clock fixed.

## Verify the receipt

With Python 3 and Lean 4.36.0, run `python3 verify_receipt.py` from this directory. It checks nine statements against the receipt, including zero old playback, the 409 retry outcomes, assembled playback within 300 ms, and measured assembled cues later than two seconds. Changing one old-playback count to one makes Lean reject the receipt. These checks cover arithmetic and recorded outcomes. Chrome supplied the playback observations.

## Application test follow-up

The Node suite passed 846 tests. The first Python voice suite run passed 161 of 162. The one refusal was a price clip whose round-trip transcription missed the required “timeshare presentation” phrase. While investigating, we found that a listener could reuse another decoder beam setting's cache identity when both used the same model file. A focused regression failed on the earlier code and passed with the model path, model name, and beam size in the identity key. The full Python rerun passed all 163 tests, including the earlier price case. The round-trip checks stayed enabled. The browser measurements above preceded this follow-up fix.
