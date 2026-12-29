# Study 14: does "just enough" beat "always two sentences" with a real slow voice?
Written December 29, 2026, before any real run.

**Why.** Study 12 found that preparing just enough sentences beats preparing the first one or the whole reply. It never tried the plainest rival, always two. In Study 11's simulator that rival tied at one speed.

**Setup.** Same voice, library versions and public code (1ddb630) as Study 12. 3 one-thread workers, 1 invented caller. Three ways: first sentence, always two, just enough. Every seed runs all three, order rotated. Four free Kaggle processor machines:
- **Plain speed:** machine A seeds 14300 to 14359, machine B 14400 to 14459. Study 12's machines took about 1.2 seconds to make a second of speech.
- **Slowed:** machine C seeds 14500 to 14559, machine D 14600 to 14659. The three speech workers share one processor core and the caller script stays off it. That should take about 2.4 seconds.
Each machine first times every sentence once, with all three workers kept busy until the last one is done. Just enough uses those times. Nothing else is tuned on real runs. Cutoffs come from the simulator with Study 12's measured times, tuned for each way at each speed on seeds 14000 to 14039: first 0.03, two 0.06, enough 0.06 at plain speed, and 0.2, 0.3, 0.2 slowed.

**Measure.** Silence the caller hears per reply beyond the opening clip, before the first sentence and between sentences. Whole seeds resampled 10,000 times inside each machine, the two machines of a speed pooled.
- **Main question, asked at each speed:** just enough minus always two. Because it's asked twice, 97.5% ranges. **Yes** if the range is below zero, **no, it loses** if above zero, **close enough to tie** if the whole range is within 25 ms of zero, otherwise **can't tell**.
- **Advice rule:** "use just enough" only if it's yes at both speeds. If it's yes at one, I name that speed. Otherwise always two is the better advice, because it's simpler. If a speed ends up with no machine to score, I give no advice and call that speed untested.
- **Second question:** just enough minus first sentence, same ranges, as a repeat of Study 12.
- A slowed machine that takes less than 1.8 seconds per second of speech, or a plain one that takes 1.8 or more, isn't the test I planned and is left out.

**Simulator's guess, 120 seeds:** plain speed -35 ms (95% range -55 to -19). Slowed -199 ms (-307 to -91).
**Also reported:** each machine alone, wait before the first sentence, silence inside replies, slowest 5%, speech made, sentences called for.
**Limits known now.** Every invented reply is exactly three pieces, apart from a few (about 3%) that are only the opening clip and count as they come out. So "always two" and "just enough" can only differ by one piece either way. Longer replies aren't tested. Just enough knows how long each sentence takes to make and the other two don't. That's the idea being tested. Sharing one core slows a voice, but it isn't the same as a bigger voice.
The times come from three sentences being made at once, but the count assumes one after another, so it can prepare a little more than it needs.
**Checked before the run.** A second model read the code. It found that a cut-off run could lose its results file, a left-out machine could nudge the pooled range, the last sentences were timed on a quieter machine, the caller script could compete for the slowed core, and the scorer gave advice with a speed missing. All were fixed before any real run.
**Stop rules.** One run each, no added or dropped seeds. No new seed starts after 10.5 hours. A machine cut short is scored on its complete seeds if it has at least 40, and I say so. A machine that fails before its first finished episode may be restarted, with the reason written here.
