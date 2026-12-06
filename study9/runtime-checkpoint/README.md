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
