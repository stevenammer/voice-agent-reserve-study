# Voice Agent Reserve Study: a field guide

*Updated December 17, 2026. Written with AI help, in my voice, from my newsletters and the files in this repo: the preregistration, the run log, the raw results and the analysis.*

## The short version

I tested a fix for dead air on a voice agent. The fix did exactly what it was built to do. Callers didn't notice a thing. That's the result, and I'm publishing it anyway.

## Dead air is the enemy

If a voice agent pauses before it answers, it sounds broken. On my cheap laptop, the pause comes from turning text into speech. Three worker processes do that job, and when all three are busy, the caller waits.

The agent also guesses ahead. It renders replies it thinks it'll need, so they're ready the second the caller stops talking. Good guesses hide the wait. Bad guesses tie up workers on audio nobody ever hears.

## The idea: keep one worker free

Always hold one worker in reserve for the reply the caller is actually waiting on. Guesses can never take every worker. The simulator liked it as a safety net, and it predicted a cost of 57 to 85 milliseconds, because fewer guesses get rendered early.

## Rules first

Before the run, I wrote three gates down and froze them:

1. The reserve has to cut the moments when all three workers are busy.
2. Whole replies have to get faster, with a confidence interval below zero.
3. First-sentence replies can't get more than 10% slower.

One run, 80 episodes, no extra seeds, no exclusions except crashes. I paused scheduled jobs and waited until the laptop was quiet.

## What happened

The mechanism worked better than I hoped. Busy collisions dropped from 91% to 18% for whole replies, and from 85% to 44% for first sentence first.

Callers didn't notice. Whole-reply wait moved by +7.5 milliseconds, with an interval from -9 to +24. That's noise. First-sentence results were too close to call.

Here's why. The meltdown the reserve was built to prevent never showed up. Zero blowups in all 80 runs. The simulator imagined a problem my hardware didn't have.

## What I took from it

Measure what the caller feels, not the part you're proud of. A change can pass its mechanism check and still fail the only test that matters.

One lead came out of it. First-sentence replies beat whole replies in every setup. That wasn't a gate here, and an earlier study didn't replicate it, so it waits for its own test.

## The part nobody likes to publish

An earlier attempt that day started at noon by mistake, while the laptop was busy. I stopped it after 20 minutes, set it aside unread and excluded it. The receipt's in the repo anyway. Leaving it out would make the clean run look cleaner than the process was.

## More guides

The [field-guides folder](field-guides/README.md) has short plain-English guides from the rest of my experiments: voice, small local models, checked actions and model surgery.

## Receipts

- [Preregistration](study9/PREREGISTRATION_STUDY9.md)
- [Run log, including the aborted run and the result](study9/CONTINUATION.md)
- [Raw results](study9/results/real9.json) and [analysis](study9/results/real9-analysis.txt)
- [Simulator with the reserve rule](study9/sim9.py), [hardware runner](study9/run9.py), [tests](study9/test_study9.py)
