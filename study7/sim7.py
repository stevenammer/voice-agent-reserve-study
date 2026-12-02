"""Study 7 simulator: fixes from reviews 1 and 3, on top of studies 2/3/5.

1. Predictor without the length leak: evidence grows with elapsed SECONDS against the family's median turn length
   (a known distribution), never the true length of this turn. A decoy holds until switch * median seconds, so a short
   turn can end while the evidence still points at the decoy (a real garden path).
2. Render time = the sentence's own measured solo render time (study 5), with the number of renders running at once
   logged at every start (the real harness logs the same).
3. Metric: extra wait beyond the bridge (core start - (turn end + bridge clip)), a continuous quantity, alongside P95.
Everything else (graphs, turns, features, just-in-time rule) is unchanged."""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
for p in ("..", "../study2", "../study3", "../study5"):
    sys.path.insert(0, os.path.join(HERE, p))
import sim as S1  # noqa: E402
import sim2, sim3, sim5  # noqa: E402


def belief7(g, turn, elapsed, fam=None):
    prior = g.prior[turn.state]
    if elapsed <= 0:
        return prior
    # `fam` is supplied by the episode-aware candidate builder.  Keep the
    # optional argument only for callers that inspect a belief at elapsed 0,
    # where the median is not needed; an elapsed belief without a family is
    # otherwise an invalid question, rather than a reason to consult global
    # S3 state.
    if fam is None:
        raise ValueError("belief7 needs the episode family when elapsed > 0")
    med = fam["turn_med"]
    frac = min(1.0, elapsed / med)
    w = turn.quality * frac ** turn.gamma
    early = turn.decoy is not None and elapsed < turn.switch * med
    target = turn.decoy if early else turn.act
    if early:
        w *= 0.8
    b = [(1 - w) * p for p in prior]
    b[target] += w
    return b


def install():
    """Point every module that uses the predictor at the leak-free one."""
    for m in (S1, sim2, sim3):
        m.belief = belief7


install()
NS = sim3.NS
make_episode = sim3.make_episode
summarize_base = sim2.summarize


_GAPS = []
_orig_playback = sim5.playback


def _playback(g, end, act, segs, ready):
    lat, dead, reply_end = _orig_playback(g, end, act, segs, ready)
    _GAPS.append(max(0.0, lat - g.bridge_play[act]) if segs else 0.0)   # extra wait beyond the bridge
    return lat, dead, reply_end


sim5.playback = _playback


def simulate(ep, policy, oracle=False):
    _GAPS.clear()
    res = sim5.simulate(ep, policy, oracle=oracle)
    res.first_gap = list(_GAPS)
    assert len(res.first_gap) == len(res.latencies)
    return res


def summarize(results):
    s = summarize_base(results)
    gaps = sorted(x for r in results for x in r.first_gap)
    n = len(gaps)
    s["extra_mean"] = sum(gaps) / n
    s["extra_p95"] = gaps[int(0.95 * (n - 1))]
    s["extra_p99"] = gaps[int(0.99 * (n - 1))]
    s["share_wait_over_100ms"] = sum(1 for x in gaps if x > 0.1) / n
    return s
