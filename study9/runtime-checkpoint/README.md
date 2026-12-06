# Prerendered audio through the normal browser path

The synthetic microphone reached the normal Chromium voice flow with local Piper speech and local recognition. The first cold miss took **9.40 seconds** from the last detected speech to the browser's playback event. With the same turn in two isolated copies of a seeded cache, playback started in **1.86 seconds** on the normal path and **1.99 seconds** with the latency-demo settings.

| Single-turn smoke check | Audio source | Detected speech end to browser playback |
| --- | --- | ---: |
| Normal path, empty cache | Live render | 9.40 s |
| Normal path, seeded cache | Verified cache hit | 1.86 s |
| Latency-demo path, same cache seed | Verified cache hit | 1.99 s |

These are three observations of the same invented input. The test measures the browser playback event and uses a software speech-end estimate. It does not score the first useful clause, acoustic timing, or accuracy across callers. The two warm samples do not measure a repeatable difference between modes.

A separate test through the actual HTTP route changed the synthetic offer identity at three points. The application refused stale audio during compilation, during fetch, and after issuing a playback lease. Removing the offer identity from the binding caused the test to fail with a successful stale response. This test uses a deterministic stub compiler so it can place the change in the exact window. The browser measurements above use the real local voice service.

The run also found an error in its rehearsal runner. An unsuccessful run with no measured turns could report a pass. The runner now fails when measurements are missing and reports an opening-audio refusal directly. All 58 focused Node tests and seven Python harness tests passed.

[Normalized receipt](receipt.json) · [Illustrated voice demo](../voice_demo/README.md) · [Prior transfer proof](https://github.com/stevenammer/routing-model-surgery/blob/b45107f48b3db5baf36dc1dbac858bdbfb15cf17/results/commit-boundaries/README.md)

## Fresh billing and cancellation smoke checks

The browser harness now checks that the turn that reached playback has the expected reply type. New stock-voice synthetic questions asked for the price and the cancellation terms. The genuine browser generated the expected reply type in all six runs. The first four runs alternated which miss condition came first across cases. Both miss conditions used the same seed for unrelated opening clips, with a separate cache copy per run. The final two runs used an independently copied cache seeded with the exact reply for the case.

| Invented question | Normal cache miss | Latency-demo cache miss | Normal exact cache hit |
| --- | ---: | ---: | ---: |
| Price | 7.51 s | 7.94 s | 1.82 s |
| Cancellation terms | 6.34 s | 6.44 s | 1.78 s |

These timings use one observation per cell. The two exact hits reached browser playback before two seconds. Neither miss condition did. Reply-type verification ties the played turn to the expected action. It leaves the time to the first factual clause, the listener's perception, and words actually heard for a separate acceptance test. The full Node test glob passed 845 tests, and the updated Python harness passed eight tests. [Case-level receipt](typed-reply-receipt.json)
