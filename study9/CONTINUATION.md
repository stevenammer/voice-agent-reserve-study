# Study 9 readiness and Astra review

Nov 29, 2026. Astra reviewed the plan against the frozen studies and the two local review branches.

## What the evidence supports

Study 8's real N100 replication failed both gates. Mean extra wait was 18.70% higher for first-sentence-only, with a paired 95% interval from 39.31% lower to 113.78% higher. Whole had three blowups and first had two. The result leaves the shared-CPU advantage unsupported. The single-reply playback proof addresses a separate question.

The simulator repair from `0adec68` passes the time-scaling and counterexample regressions on this validation branch. The original failed run remains part of the record. The reservation Lean files at `0f15048` compiled in Lean 4.36.0 with standard axioms. The reachable-state invariant bounds how many workers are speculating. The blocking lemma bounds the residual duration of an identified speculative blocker. In a counterfactual comparing a tagged job with and without speculation, EDF can reorder later needed jobs. For example, with one worker busy for two more ticks, an earlier-deadline job arriving a tick later can start ahead of the waiting tagged job when the worker frees. Its full duration can then add to the tagged job's delay. Keep the formal branch in review until the prose and intended theorem agree.

Update, December 29, 2026: The [reservation model and proof](https://github.com/stevenammer/scheduling-experiments/blob/main/speculative-preparation/theory/RESERVATION_LEAN.md) are in the scheduling repository.

## Freeze before a measurement

The [preregistration](PREREGISTRATION_STUDY9.md) remains the controlling design. The driver fixes twenty seeds and rotates the four policies equally across run positions. It uses the tuned values and the three-worker real harness. The analyzer refuses incomplete, duplicate, interrupted, or simulator receipts. H1 compares the full-occupancy share for both policies. H2 uses the upper end of the paired 95% interval for absolute mean extra wait in seconds. H3 uses the upper end for the relative change and records an undefined result if a bootstrap draw or baseline has zero wait. Both intervals use 2,000 paired draws with a fixed analysis seed. No runs or samples are replaced. The simulator uses solo render times and estimates the cost of having less speculation. It cannot test the real interference mechanism.

## Run order

1. From the repository root, run `python -m pytest -q` with the existing test interpreter. The tests cover standalone R(0) parity against Study 7, needed-work admission under R(1), virtual-clock real-loop metrics, the fixed schedule, and synthetic analysis cases. Validation seeds are outside the registered set.
2. Run `python study9/run9.py --simulate` to reproduce the cost-only JSON. This does zero synthesis.
3. With the installed Piper interpreter, run `study9/run9.py --preflight` at the start of a quiet N100 window. The check requires the matching CPU, its four cores, installed Piper and model files, and one- and five-minute load at or below 1. Also check that owner work and other heavy jobs are clear. The early preflight found the dependencies and the CPU, with competing load above the quiet threshold. The real study takes several hours per the existing handoff.
4. Run `study9/run9.py --run-hardware` in that window. The driver creates an exclusive receipt before synthesis, keeps a machine lock, records load before each episode, and saves each finished row. An interruption leaves its receipt for inspection. Analyze a complete run with `study9/run9.py --analyze study9/results/real9.json`.

The compute-placement test can run offline in parallel with plan preparation. Keep the compute-lab N100 model-baseline proposal separate from Study 9. It needs the already documented runtime-build authorization, and schema validity across 30 fixtures and exact performance against 15 held-out fixtures are distinct denominators.

Once the voice agent works end to end, review which validated changes belong in NextCall, Interview Coach and FloorCoach. A simulator result or a scheduling proof by itself leaves that product milestone open.

## Offline result for the registered seed set

The frozen harness in `d4f4a26` produced [sim9-cost.json](results/sim9-cost.json), with 1,717 turns per arm.

| Policy | R(0) mean extra wait | R(1) mean extra wait | Modeled cost of reservation |
|---|---:|---:|---:|
| Whole reply | 113.62 ms | 199.04 ms | +85.42 ms |
| First sentence | 70.29 ms | 127.05 ms | +56.76 ms |

All 24 Python tests passed. The modeled cost provides the comparison for the real N100 test. The real test has no result yet. The 11:19 a.m. Eastern preflight had one- and five-minute load of 1.60 and 2.15 against the quiet limit of 1.

Update, December 29, 2026: The hardware run finished December 2. Its [analysis](results/real9-analysis.txt) and the results are below.

The separate 30-job placement run recorded 1,777 predicted seconds for the exact two-lane schedule against 1,964 for the fastest-valid greedy baseline. It validated both optimizer objectives and the layer DP against exhaustive small cases, with seven tests passing. The fixture leaves Oracle unavailable. Neither experiment establishes a change to voice-agent production or any physical pooled-compute capacity.

## Aborted run, December 1, 2026 (excluded, kept for the record)

A scheduling bug in the operator's overnight wrapper started the hardware run at 12:15 PM instead of after midnight: the wrapper's wait condition let a mid-morning start through. The preflight passed in a brief quiet moment, then load rose to about 10 on 4 cores (operator test suites, browser, agents) during the run. The run was stopped at 12:35 PM after partial episodes. Its receipt is preserved unread for analysis at study9/results/aborted/real9-aborted-2026-12-01-daytime.json and is excluded under the preregistration's interruption rule. The full run is rescheduled for a quiet window starting 00:15 on December 2 with no seeds replaced.

## Hardware result, December 2, 2026 (run 9:24 PM Dec 1 to 12:05 AM Dec 2)
One run, 80/80 episodes, no crashes or interruptions; preflight load 0.97/0.89/0.89; cron jobs and the night shift were paused for the whole run. Per the preregistration:
- **H1 (mechanism) PASS.** Reserving one worker cut render starts with all 3 workers busy from 91% to 18% (whole replies) and from 85% to 44% (first sentence). Median render time also fell (0.74 to 0.64 s whole; 0.75 to 0.68 s first).
- **H2 (reservation helps whole replies) FAIL.** Whole R(1) mean extra wait 52 ms vs R(0) 45 ms; paired difference +7.5 ms, 95% CI [-9.4, +23.9] ms. No benefit. Also, whole replies never melted down on real hardware (0 blowups in any arm), so the problem reservation was meant to fix didn't show up.
- **H3 (no cost to first sentence) FAIL (inconclusive).** First R(1) vs R(0): +6% point estimate, 95% CI [-25%, +73%]. The upper end isn't below +10%, so a cost can't be ruled out. Absolute values are tiny (19 vs 21 ms).
- **Reported, not gated:** the simulator predicted reservation would cost 57-85 ms; observed differences were +7 ms (whole) and +1 ms (first), so the simulator overstated the cost. Descriptively, first-sentence beat whole replies in both arms (extra wait 19-21 ms vs 45-52 ms; P95 latency 0.91 s vs 1.02 s). That comparison wasn't a preregistered gate here, and Study 8 did not replicate a first-sentence advantage, so it is a lead for a future preregistered study, not a finding.
- **Conclusion:** reservation does what it mechanically says (fewer collisions, faster individual renders) but doesn't reduce what a caller waits on this hardware. Don't adopt R(1). Receipt: study9/results/real9.json; analysis: study9/results/real9-analysis.txt.
