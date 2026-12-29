# Study 11, round 2: a fair fight
Written December 28, 2026, 11 PM, after round 1 and a second model's review. Round 1 tuned the new way across all speeds but left the other two at their normal-speed settings.

**Changes.** Every way is now tuned at every speed on seeds 11000 to 11039, by lowest silence:
- whole: 3, 5, 7, 9, 12 or 16 likeliest pieces. first, first two (new, always two sentences) and just enough: cutoffs 0, 0.03, 0.06, 0.12, 0.2, 0.3. Just enough keeps margin 0 from round 1.
**Test:** fresh seeds 11200 to 11279, 80 of them, once. Speeds 1 to 5 as before.
**The new way holds up if,** at speeds 3, 4 and 5, it beats each of the other three with the 95% range below zero after allowing for 9 comparisons (99.4% ranges), and at speeds 1 and 2 it's no more than 20 ms worse than any.
**If "first two" ties it,** the plain fixed rule is the better advice and I say so.
**Guess:** it holds at 3 and 4 against all. At 5, "whole" or "first two" gets close.
