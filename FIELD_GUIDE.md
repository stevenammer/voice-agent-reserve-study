# Voice Agent Reserve Study

## A field guide to a fix that worked and still didn't help

*AI-assisted editorial draft for Steven Ammer's public GitHub field-guide collection. Reporting cutoff is the first public commit of this repository, December 2, 2026. Everything here is built from the files in this repo: the preregistration, the run log, the raw results and the analysis.*

## 1. Dead air is the enemy

A voice agent that pauses before it answers sounds broken. On a cheap laptop, the pause comes from speech rendering: three worker processes turn text into audio, and when all three are busy, the caller waits.

The agent also guesses ahead. It renders replies it predicts it'll need, so they're ready the moment the caller stops talking. Good guesses hide the wait. Bad guesses tie up workers on audio nobody hears.

## 2. The idea: keep one worker free

The fix under test sounds obvious. Always keep one worker in reserve for the reply the caller is actually waiting on, so guesses can never take every worker.

The simulator liked it as a safety net. It also predicted a cost, 57 to 85 milliseconds, because fewer guesses get rendered early.

## 3. Rules first

Before the run, three gates went into writing. H1: the reserve has to cut the moments when all three workers are busy. H2: whole replies have to get faster, with a confidence interval below zero. H3: first-sentence replies can't get more than 10% slower.

One run, 80 episodes, no extra seeds, no exclusions except crashes. Scheduled jobs were paused, and the run waited until the laptop was quiet.

## 4. What happened

The mechanism worked better than hoped. Busy-collisions dropped from 91% to 18% for whole replies and from 85% to 44% for first sentence first. Individual renders got faster too.

Callers didn't notice. Whole-reply wait moved by +7.5 milliseconds, with an interval from -9 to +24. That's noise. First-sentence results were too close to call.

The reason is the most useful line in the study: the meltdown the reserve was designed to prevent never showed up. Zero blowups in all 80 runs. The simulator had imagined a problem the real hardware didn't have.

## 5. What to take from it

Measure what the user feels, not the part you're proud of. A change can pass its mechanism check and still fail the only test that matters.

The simulator was also too pessimistic about cost. Real hardware beat the model in both directions, which is a reason to keep checking the model against the machine.

One lead came out of it. First-sentence replies beat whole replies in every setup. That wasn't a gate here, and an earlier study didn't replicate it, so it waits for its own preregistered test.

## 6. The part nobody likes to publish

An earlier attempt that day started at noon by mistake, while the laptop was busy. It got stopped after 20 minutes, set aside unread and excluded. The receipt is in the repo anyway. Leaving it out would make the clean run look cleaner than the process was.

### Receipts

- [Preregistration](study9/PREREGISTRATION_STUDY9.md)
- [Run log, including the aborted run and the result](study9/CONTINUATION.md)
- [Raw results, numbers only](study9/results/real9.json) and [analysis](study9/results/real9-analysis.txt)
- [Simulator with the reserve rule](study9/sim9.py), [hardware runner](study9/run9.py), [tests](study9/test_study9.py)
