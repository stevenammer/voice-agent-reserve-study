# Study 14: a real voice test

My advice failed on a real slow voice. Just enough produced **+374 ms more silence per reply** than always two (97.5% range +259 to +513), across 120 seeds on two machines. It also lost to first sentence only: +423 ms (+264 to +600). My simulator predicted 199 ms less silence than always two.

At plain speed, just enough beat always two by 53 ms (-104 to -3), but that was one machine and 60 seeds. The locked rule left out the second machine: it took 1.88 seconds to make a second of speech, against a limit of 1.8. It pointed the same way: -44 ms (-114 to +26).

First sentence only had the least silence at plain speed: 289 ms, against 362 for just enough and 415 for always two. But the difference between just enough and first includes zero: +73 ms (-4 to +160). I can't tell. My [Study 12](../study12/README.md) win over first didn't repeat.

The locked advice rule says **just enough only at plain speed**. I wouldn't build on it: that's one machine, and first sentence only was no worse.

| Machine | Seconds per second of speech | Seeds | First ms | Two ms | Enough ms | Enough minus two ms, range | Counted? |
| --- | ---: | ---: | ---: | ---: | ---: | --- | --- |
| A | 1.61 | 60 | 289 | 415 | 362 | -53 (-104 to -3) | Yes |
| B | 1.88 | 60 | 309 | 422 | 378 | -44 (-114 to +26) | No |
| C | 2.66 | 60 | 1418 | 1609 | 1827 | +217 (+97 to +342) | Yes |
| D | 3.01 | 60 | 2066 | 1968 | 2504 | +537 (+351 to +780) | Yes |

My simulator got the slow voice's direction wrong. Studies [11](../study11/README.md) and [15](../study15/README.md) are simulator only, so their slow-voice advice isn't settled. Study 15's higher bar hasn't been tried on a real machine.

My untested guess: on a shared core, each extra sentence slows the one the caller awaits. The simulator gave each worker a fixed speed. When slowed, just enough made 16082 to 16959 seconds of speech, against 11461 to 11649 for always two.

The machines were slower than planned: 1.61 and 1.88 seconds against about 1.2 at plain speed, 2.66 and 3.01 against about 2.4 slowed. Settings tuned for planned speeds were a bit off for all three ways. I used invented callers, one caller at a time, three-piece replies, one voice, and sharing a core to slow it. AI agents ran it.

[Rules](PREREGISTRATION.md) | [Run code](run14.py) | [Scoring code](score14.py) | [Results](result.txt) | [Recount code](recount.py) | [Recount](recount.txt) | Rows: [A](machine-a.json.gz), [B](machine-b.json.gz), [C](machine-c.json.gz), [D](machine-d.json.gz) | [Hashes](FROZEN.sha256) | [Check](check.py)
