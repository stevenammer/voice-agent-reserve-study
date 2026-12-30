# Study 17: should the next line keep changing while the caller is still talking?

**Yes if the voice is fast or can be stopped. With a slow voice that can't be stopped, the answer depends on whether waiting guesses can be thrown away.**

## What a follow-up attack narrowed (read this with the result)
The first result assumed a half-made line can be dropped free.

| If the voice... | Fast voice (1x): keep vs preparing once | 3x slower voice: keep vs preparing once |
| --- | --- | --- |
| can stop any time | 0.18 to 0.39 s faster | 0.18 to 0.44 s faster |
| must finish the line it's on, but can drop guesses still waiting | 0.16 to 0.35 s faster | 0.09 to 0.18 s faster (the smallest is under the 0.10 s I needed, so that one is "can't tell") |
| must make every guess it was handed | 0.15 to 0.34 s faster | the win is gone (0.04 to 0.11 s slower) |

**Correction.** An earlier write-up of this attack said the slow-voice win is gone if the voice "must finish a sentence it started". The code behind that number also made every guess still waiting in line, which is harsher. Both cases are shown above.

## Main setting (0.5 s of silence counts as the end; 62 pairs, 124 utterances, 20 timing draws; line can be dropped)
| | Wait for the end | Prepare once | Keep changing |
| --- | ---: | ---: | ---: |
| Seconds to first useful word, 1x voice | 1.44 | 1.24 | 0.97 |
| Same, voice 3x slower | 3.54 | 3.27 | 2.99 |
| Wrong lines started per utterance, 1x | 0.19 | 0.28 | 0.28 |

Against waiting for the end, keeping is faster but with the 1x voice starts more wrong lines, so by the rule set in advance that comparison is "can't tell".

## Check it
    python3 check.py

Python standard library only. It recounts all three cases from the event logs in `results/` and checks that the word reader is the frozen one.

## What this page can't show
- Anything about real calls. Typed words with made-up timing, no hearing errors, no audio.
- One AI wrote both the word reader and the 62 pairs (the reader was frozen first). The reader ends up right on 103 of 124 utterances. Time to first useful word only counts those.
- There was no tuning step, so no separate tuning seeds.
- `check.py` recounts saved logs. It doesn't rerun the simulation, and it prints averages, not the uncertainty ranges behind the yes/no calls.
- Being ready early also means talking over pauses more. That isn't solved here.

`RULES.md` is as locked before the pairs were written.
