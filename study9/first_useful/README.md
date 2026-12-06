# Time to the first useful answer

**Measure when the caller gets an answer they can use.** A pre-rendered acknowledgment can start promptly while the actual answer is still several seconds away. When the system already knows the relevant fact, approved audio can carry the answer itself.

## What the voice experiments show

- **Speaking a prepared first sentence earlier helped the tail in one recorded hardware experiment.** In the matched Study 9 reanalysis, first-substantive-sentence p95 moved from about **1.02 s to 0.91 s**. Each policy used 20 matched seeds and 1,717 turns. This was exploratory and used real Piper work with scripted caller timing. [Reanalysis and uncertainty](../FIRST_SENTENCE_FOLLOWUP.md)
- **Keeping a worker free reduced contention in that experiment.** The preregistered test found no demonstrated caller-wait benefit from the reserve. [Study 9 verdict](../../README.md)
- **A generic acknowledgment left a long gap in a separate local-model replay.** Of 36 fictional turns, 25 passed the reply rubric. The fastest model, LFM3-1.7B, passed 9 of 12. Those nine replies still had a median **6.80 s** of modeled silence after a **2.136 s** Piper acknowledgment. The replay used measured text and offline synthesis times. Its clock starts at text dispatch and assumes playback after full-reply synthesis, with no endpointing or device latency. [Local-model experiment](https://github.com/stevenammer/routing-model-surgery/blob/19658146106d1fa32a6b4e8fb73c0893e0a07985/results/local-assistant-voice/README.md)

These experiments have different starting points and workloads. Each result should be interpreted against its own baseline.

## How much work has to happen early?

Start the clock when the caller stops. Suppose a correct answer needs seven seconds of work. A bridge starts at 0.5 s and lasts one second. If none of the answer work is already done, the caller hears **5.5 s of silence after the bridge**. If five seconds of valid work are already done, the answer starts at **2.0 s**, with a **0.5 s gap**. A gap-free join requires **5.5 s** of valid early work. If new information makes a prediction obsolete, that prediction gets zero credit.

The table applies this bridge shape to the measured local-model workloads. It asks how many of the original 12 turns per model would yield correct speech by 2 s **if** the indicated amount of usable work were already done on every turn. Failed answers stay in the denominator.

| Model | 0 s early | 4 s early | 6 s early | 8 s early | 12 s early |
| --- | ---: | ---: | ---: | ---: | ---: |
| LFM2.5-8B-A1B | 0/12 | 0/12 | 0/12 | 3/12 | 6/12 |
| LFM3-1.7B | 0/12 | 0/12 | 2/12 | 6/12 | 9/12 |
| MiniCPM5-15B-A2.5B | 0/12 | 0/12 | 0/12 | 0/12 | 3/12 |

These are counterfactuals. We haven't measured how often preparation gets that much work done before the caller stops, or how often the prepared answer survives a late change. In a strictly sequential path, the original 2.136 s acknowledgment makes a 2 s first-useful-answer deadline impossible even if the answer is already ready.

## What the proof covers

[Lean](VoiceTiming.lean) checks the deadline and gap equations in integer milliseconds. It proves the gap-free condition, shows that longer bridges can cover silence while never advancing the answer, and gives invalidated work zero timing credit. The proof assumes the supplied work and playback times. Calling accuracy, authorization, audibility, and real caller experience need separate tests.

Run the replay with `python3 study9/first_useful/replay.py` and check the proofs with `lean study9/first_useful/VoiceTiming.lean` using Lean 4.36.0. The [timing inputs](synthetic-timings.json) are numbers from fictional scenarios.

## The next experiment that could change the design

Match three paths on the same fresh synthetic calls: approved whole-answer audio, a bridge plus a prepared first clause, and fully reactive synthesis. Freeze the expected facts and actions. Include late changes, resumed speech, and forced cache misses. Count a turn as on time only when the correct approved answer starts by two seconds and the clause completes correctly. Report normal cache coverage, on-time hits, and on-time misses separately. Earlier filler with unchanged time to the correct answer on forced misses would rule out a miss-path speedup on this workload.
