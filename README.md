# Voice agent reserve study

**Newest:** [Study 16](study16/README.md) says keeping a voice worker free doesn't help in a rush, in a simulator. [Study 17](study17/README.md) says letting the next line keep changing while the caller talks is faster, unless a slow voice has to make every guess it was handed. Both use made-up callers.

**Before that:** [Study 14](study14/README.md) found that just enough lost to both always two and first sentence only with a real slow voice. Its plain-speed result rests on one machine, and first sentence only was no worse. [Study 15](study15/README.md) tested a higher bar only in a simulator, whose slow-voice direction Study 14 didn't confirm. [Study 12](study12/README.md) tested just enough on a real voice. [Study 13](study13/README.md) couldn't tell whether first sentence only cuts slow waits. [Study 11](study11/README.md) contains earlier simulator advice that doesn't hold for the real slow voice.


New here? The [field guide](FIELD_GUIDE.md) tells the story in plain English: what I built, what broke, and where to check me.

Does keeping one speech worker in reserve make a voice AI answer callers faster on a cheap laptop? We wrote the pass and fail rules down first, then ran it on real hardware.

[Hear what prerendering changes](study9/voice_demo/README.md) in a 35-second audio demo.

[Time to the first useful answer](study9/first_useful/README.md) connects the voice experiments, adds a reproducible timing replay, and checks the bridge math in Lean.

## The answer, at a glance

![Reserve worker results: collisions dropped from 91% to 18%, but caller wait didn't improve](docs/results-at-a-glance.png)

- **The reserve did what it says.** Replies that started with all 3 speech workers busy dropped from 91% to 18% (whole replies) and from 85% to 44% (first sentence first).
- **Callers didn't wait less.** For whole replies the extra wait moved +7.5 ms (95% interval -9 to +24 ms): noise. For first-sentence replies it was too close to call (+6%, interval -25% to +73%).
- **Why:** the meltdown the reserve was built to prevent showed up in the simulator but never on real hardware: 0 blowups in all 80 runs.
- **Verdict:** don't adopt it. The mechanism worked; the thing the caller feels didn't move.

## What was tested

A voice agent turns each reply into speech with three one-thread Piper workers on an Intel N100 laptop. It can start speaking whole replies or just the first sentence while the rest renders. The idea under test, `R(1)`: always keep one worker free for the reply the caller is waiting on, instead of letting predicted-but-unneeded renders take every worker.

- **Callers and dialogue:** synthetic. A fictional public library help line ("Color is fifty cents a page"). No real calls, people or recordings.
- **Hardware:** real. Real Piper text-to-speech (the public `en_US-lessac-medium` voice) rendering on the laptop's CPU while scripted callers talk on a timer.
- **Design:** four setups (whole or first sentence, with or without the reserve), 20 fresh seeds each, 10 calls per run, order rotated per seed (Latin square). 80 runs total. Nothing else heavy ran on the machine: scheduled jobs were paused, and a preflight required the 1- and 5-minute load to be at or below 1 before starting.

Update, December 29, 2026: The preregistration cites `theory/RESERVATION.md`, which is in the [scheduling repository](https://github.com/stevenammer/scheduling-experiments/blob/main/speculative-preparation/theory/RESERVATION.md).

## The rules, written before the run

From [the preregistration](study9/PREREGISTRATION_STUDY9.md):

| Gate | Rule | Result |
| --- | --- | --- |
| H1, mechanism | With the reserve, fewer renders start with all 3 workers busy, for both policies | **Pass** (91% to 18%; 85% to 44%) |
| H2, benefit | Whole replies with the reserve have lower mean extra wait (paired bootstrap 95% interval below zero) | **Fail** (+7.5 ms, interval -9 to +24 ms) |
| H3, no cost | First-sentence replies with the reserve are not more than 10% worse (interval upper end below +10%) | **Fail, inconclusive** (+6%, interval -25% to +73%) |

Reported, not gated: the simulator predicted the reserve would cost 57 to 85 ms; the measured differences were +1 to +7 ms. First-sentence replies beat whole replies in both setups (extra wait 19 to 21 ms vs 45 to 52 ms; P95 latency 0.91 s vs 1.02 s), but that comparison wasn't a gate here and an earlier study didn't replicate it, so it's a lead for a future preregistered study, not a finding.

## Honest limits

- An [exploratory follow-up](study9/FIRST_SENTENCE_FOLLOWUP.md) checks how consistently the first-sentence latency advantage appears across the recorded seeds.
- One laptop, one voice, one synthetic domain, one run. Small absolute numbers (tens of milliseconds).
- An earlier attempt the same day started by mistake at noon under heavy load (a scheduling bug in the operator's wrapper). It was stopped, set aside unread and excluded under the preregistration's interruption rule. Its receipt is kept in [study9/results/aborted/](study9/results/aborted/) for transparency. The full account is in [study9/CONTINUATION.md](study9/CONTINUATION.md).
- The code is published exactly as it ran, including its hard-coded path to the voice model.

## Reproduce

Re-analyze the published raw results (Python 3.10+, standard library only):

```sh
cd study9 && python3 run9.py --analyze results/real9.json
```

Run the tests (needs `pytest`):

```sh
python3 -m pytest -q study9/test_study9.py
```

Run the hardware study yourself: install `piper-tts` and `onnxruntime`, download the public Piper voice `en_US-lessac-medium` (`.onnx` and `.onnx.json`), point `MODEL` in `study9/run9.py` and `study9/rt9.py` at it, then `python3 study9/run9.py --preflight` and `python3 study9/run9.py --run-hardware`. Expect about 3 hours on an N100-class machine.

## Files

- [study16/](study16/README.md): the simulator test of keeping a worker free in a rush.
- [study17/](study17/README.md): the simulator test of letting the next line keep changing.
- [study14/](study14/README.md): the real voice test of just enough against always two.
- [study15/](study15/README.md): the fresh simulator test of a higher bar for later sentences.
- [study11/](study11/README.md): the slower voice simulator study, proof, results and checks.
- `study9/`: the preregistration, the run log, the hardware runner (`run9.py`, `rt9.py`), the simulator with the reserve rule (`sim9.py`), tests, raw results (`results/real9.json`, numbers only) and the analysis output.
- `sim.py`, `policies.py`, `study2/`, `study3/`, `study5/`, `study7/`: the earlier simulator and policy code this study builds on, plus the measured speech-timing tables for the synthetic library replies.

MIT licensed. Built with AI coding agents under rules written before the run, and checked by an independent re-analysis.

## More of my work

This is one of ten public projects. The [field guide to my profile](https://github.com/stevenammer/stevenammer/blob/main/FIELD_GUIDE.md) shows how they fit together.
