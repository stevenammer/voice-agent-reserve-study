# Hear what prerendering changes

[Download the 35-second demo](prerendering.mp4?raw=true). Turn on sound to hear the pauses.

The caller asks to move an appointment to Friday. All three clips use the same caller recording and the same answer, “Friday at two is available.” Time starts when the caller stops.

| Jump to | What plays | First agent audio | First useful answer |
| --- | --- | ---: | ---: |
| 0:00 | Generate the full reply after the caller stops | 7.0 s | 7.0 s |
| 0:12 | After checking the final request, play the approved reply saved in advance | 0.5 s | 0.5 s |
| 0:18 | Play a saved “Let me check” while generating the full reply | 0.5 s | 7.0 s |

Making the line ahead of time moves speech generation out of the caller's wait. The system still has to check that the saved line fits what the caller ultimately said and what is still true. If Friday is no longer available, the saved Friday reply has to be discarded. The video explains this rule in the end card.

The video uses synthetic speech and deliberately set delays. The 7 seconds and 0.5 seconds describe the edit, with no live model or call in the loop. FFmpeg silence detection on the encoded video confirmed the 7.0 s and 0.5 s pauses and about 5.83 s of silence after the acknowledgment. The caption and timeline distinguish first audio from the first useful answer.

## Reproduce

- Run `python3 render.py` with Pillow, FFmpeg, Ubuntu fonts and Linux Flite libraries. The caller and agent clips use the RMS and SLT voices from [CMU Flite](https://github.com/festvox/flite).
- Check the timing examples in [DemoTiming.lean](DemoTiming.lean) against the [general Lean model](../first_useful/VoiceTiming.lean). From this directory, run `build_dir=$(mktemp -d)`, then `(cd ../first_useful && lean -o "$build_dir/VoiceTiming.olean" VoiceTiming.lean)`, then `LEAN_PATH="$build_dir" lean DemoTiming.lean`.
- [Read the measured study and timing replay](../first_useful/README.md) for hardware data and its limits.
