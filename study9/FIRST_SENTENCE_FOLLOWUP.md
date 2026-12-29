# Do first-sentence replies improve slow responses?

December 29, 2026: The planned test has now been run and [couldn't tell](../study13/README.md).

In the recorded Study 9 hardware runs, the 95th-percentile time to the first substantive sentence fell by about 117 ms with first-sentence speculation, with or without a reserved worker. The pooled result held after dropping any one seed pair. First-sentence speculation had a lower episode-level 95th percentile in 15 of the 20 seed pairs under each worker policy.

| Reserved worker | Whole reply p95 | First sentence p95 | Change | Paired 95% bootstrap interval | Change across single-seed omissions |
| --- | ---: | ---: | ---: | ---: | ---: |
| No | 1,023 ms | 906 ms | −118 ms | −269 to −36 ms | −129 to −70 ms |
| Yes | 1,022 ms | 906 ms | −117 ms | −180 to −28 ms | −125 to −80 ms |

Each comparison uses the same 20 seeds and 1,717 turns per policy. Latency starts when the caller stops speaking and includes the opening bridge. The script pools turns to compute each policy's p95 and resamples whole matched seed pairs 2,000 times. Negative changes favor first-sentence speculation. The changes are calculated before rounding the displayed endpoints, using the values in the [analysis](results/real9-analysis.txt).

This is an exploratory reanalysis of the existing receipt. The Study 9 summary already reported the pooled p95 comparison. This follow-up adds paired uncertainty and checks how sensitive the result is to individual seeds. Study 8's preregistered mean extra-wait comparison was inconclusive. A fresh hardware run with p95 chosen in advance would test whether the tail-latency result repeats.

## How much time does a pre-rendered bridge buy?

Use caller speech end as time zero. Let `W` be the work on the critical path to a correct, approved first substantive clause, `L` the amount of that work already completed and still usable when the caller finishes, `A` the time until the first bridge audio, and `B` the playable bridge duration. In a bridge-then-answer path, with playback startup included in the timing:

```text
answer ready      = max(0, W − L)
answer audible    = max(A + B, answer ready)
post-bridge gap   = max(0, answer ready − A − B)
```

Here `L` is usable work in time units. If the final utterance invalidates a predicted branch, discard its work from `L`. A timely, approved full-turn cache hit can play the actual answer directly, bypassing the bridge. A longer bridge can shrink silence while also delaying an already-ready answer. Count time to relevant speech alongside continuity.

For an illustrative seven-second path, put the bridge at 0.5 seconds and give it one second of audio. The join happens without a gap only if at least **5.5 seconds** of valid work is complete before the caller stops. To deliver the substantive answer by two seconds in this example, at least **five seconds** must already be done.

| Valid work done early | First substantive audio | Silence after bridge |
| ---: | ---: | ---: |
| 0 s | 7 s | 5.5 s |
| 2 s | 5 s | 3.5 s |
| 4 s | 3 s | 1.5 s |
| 5 s | 2 s | 0.5 s |
| 5.5 s | 1.5 s | 0 s |
| 6 s | 1.5 s | 0 s |

The seven seconds, bridge timing, and two-second target are scenario inputs. Study 9 measured Piper scheduling on scripted calls. It did not measure an integrated speech recognizer, cloud planner, policy gate, or caller experience.

The overall deadline hit rate is `h × c + (1 − h) × m`, where `h` is the share of turns served by approved prepared audio, `c` is its on-time rate, and `m` is the on-time rate for the other turns. For example, if 75% of turns use prepared audio and all of those meet the deadline, 80% of the remaining turns still have to meet it to reach 95% overall. This makes the miss path a separate engineering target even with high cache coverage.

## Test the full call path

Replay the same fresh synthetic calls with (1) selected whole-turn audio prepared ahead, (2) a contextual bridge plus prepared first clause, and (3) reactive synthesis. Include branch changes, resumed speech, and deliberately forced cache misses. Hold action and wording checks constant. Time caller speech end, first audible audio, first relevant clause, and the largest silence after audio starts. Report p50, p95, and the share over the chosen latency threshold by audio source, then aggregate using the observed mix. Count approved, correct clauses ready by the deadline divided by all turns, including prediction misses, invalidations, and timeouts. Pair or resample by call. Separately blind-rate whether the bridge fits what the caller said and the join sounds natural. A fast acknowledgment alone does not pass a first-relevant-clause deadline.

Reproduce from the repository root with Python 3.10 or newer.

```sh
python3 study9/first_sentence_followup.py
```
