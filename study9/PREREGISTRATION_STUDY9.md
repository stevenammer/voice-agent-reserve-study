# Preregistration, study 9: does keeping one worker free stop the meltdowns? (real N100)

Written November 28, 2026 (see commit time), BEFORE study 8's verdict is read and before any study-9 run.
Hypothesis and theorems: theory/RESERVATION.md (interference mechanism, rule R(m)).

## Why real hardware only

The simulator renders every sentence at its measured solo speed (study 5 fit), so it has no interference: in it, R(1)
can only remove useful speculation. The mechanism under test exists only on the real CPU. The simulator arm is
reported as the expected COST of R(1), not as a test.

## Design (fixed now)

Real N100, real Piper, 3 one-thread workers, study 7's leak-free predictor and harness logic (study9/rt9.py = study 7's
run_episode plus rule R(m)), N = 10 calls, study 7's tuned settings (whole replies top-k 9, first sentence theta 0.06).
Four arms: whole R(0), whole R(1), first R(0), first R(1). Fresh seeds 6100-6119 (20 episodes per arm). Order rotates
per seed through the four arms (Latin square). Nothing else heavy runs on the box; anything that does is logged.

## Gates

- H1 (the mechanism exists): with R(1), the share of render starts with all 3 workers busy is lower than with R(0),
  for both policies. (A manipulation check; if this fails the run says nothing about the mechanism.)
- H2 (reservation helps the policy that melts down): whole R(1) has lower mean extra wait than whole R(0), paired
  bootstrap (2000) 95% interval below zero.
- H3 (it doesn't cost first-sentence): first R(1)'s mean extra wait is not more than 10% above first R(0)'s
  (upper end of the paired 95% interval below +10%).
- Reported, no gate: blowups (episode mean extra > 0.5 s) per arm, P95/P99 latency, dead air, real render seconds,
  median render time per arm (the interference itself), and the simulator's predicted cost of R(1).

## Stop rules

One run. No added seeds, no exclusions; crashed episodes reported, not rerun.
