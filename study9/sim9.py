"""Study 9 simulator (copy of study5/sim5.py plus rule R(m), see theory/RESERVATION.md). Original docstring: Study 5 simulator: study 2/3's model with one change. A render's duration is its sentence's own measured solo
render time (median of the two solo passes, same text), times a slowdown for how many renders run at once. The slowdown
was first set from the benchmark (1.0 / 1.085 / 1.50) and then set to 1.0 after the fit check below showed real renders
ran at solo speed with 3 workers (the 3-at-once bench had been slowed by other load on the box).
Graphs, turns and features are unchanged (same seeds give the same conversations as studies 3 and 4)."""
import json, os, statistics, sys
HERE = os.path.dirname(os.path.abspath(__file__))
for p in ("..", "../study2", "../study3", "../study5", "../study7"):
    sys.path.insert(0, os.path.join(HERE, p))
import sim3, sim2  # noqa: E402  (sim3 registers the C<N> families and the extended candidate builder)
import sim7  # noqa: E402  installs the same predictor as the real arm
from sim2 import Result, playback, _cond_remaining_table, DT  # noqa: E402

_solo = [r for r in json.load(open(os.path.join(HERE, "../study2/results/tts_solo.json")))["rows"]]
SOLO = {}
for r in _solo:
    SOLO.setdefault(r["text"], []).append(r["render_s"])
SOLO = {k: statistics.median(v) for k, v in SOLO.items()}
SLOW = {1: 1.0, 2: 1.0, 3: 1.0}
# (SLOW above) fit check: real renders ran at solo speed with 3 workers (study 2 real logs); the 3-at-once bench was slowed by other load


def render_time(g, sgm, workers, t):
    busy = 1 + sum(1 for x in workers if x > t)
    return SOLO[g.text[sgm]] * SLOW[min(3, busy)]


def _candidates(*a):
    return sim2._candidates(*a)


def simulate(ep, policy, oracle=False, *, reserve=0):
    g, fam = ep.graph, ep.fam
    rem_table = _cond_remaining_table(fam["turn_med"], fam["turn_sig"])
    W, n = fam["workers"], len(ep.calls)
    res = Result()
    res.first_gap = []
    res.render_starts = []
    spent = {}
    ph, ti, t_phase = ["wait"] * n, [0] * n, list(ep.starts)
    agent_end = [0.0] * n
    cache = [dict() for _ in range(n)]
    inprog, workers, reactive = {}, [0.0] * W, []
    pending = [None] * n
    used = [set() for _ in range(n)]
    t, horizon = 0.0, max(ep.starts) + 600.0
    while t < horizon and any(p != "done" for p in ph):
        for c in range(n):
            if ph[c] == "wait" and t >= t_phase[c]:
                ph[c], t_phase[c] = "caller", t
            elif ph[c] == "caller":
                turn = ep.calls[c][ti[c]]
                if t - t_phase[c] >= turn.length:
                    end = t_phase[c] + turn.length
                    segs = g.pieces[turn.state][turn.act]
                    dl = end + g.bridge_play[turn.act]
                    for sgm in segs:  # just-in-time, earliest deadline first, shared by every policy
                        if (ti[c], sgm) not in cache[c] and (c, ti[c], sgm) not in inprog:
                            reactive.append((dl, c, ti[c], sgm))
                        dl += g.play[sgm]
                    pending[c] = (end, turn, segs)
                    ph[c], t_phase[c] = "agent", end
            elif ph[c] == "agent" and pending[c] is not None:
                end, turn, segs = pending[c]
                if all((ti[c], sgm) in cache[c] for sgm in segs):
                    lat, dead, reply_end = playback(g, end, turn.act, segs, [cache[c][(ti[c], x)] for x in segs])
                    for sgm in segs:
                        used[c].add((ti[c], sgm))
                    res.latencies.append(lat); res.dead_air.append(dead); res.zero_wait += dead <= 1e-9
                    res.first_gap.append(max(0.0, lat - g.bridge_play[turn.act]) if segs else 0.0)
                    pending[c], agent_end[c] = None, reply_end
                    if g.nxt[turn.state][turn.act] < 0 or ti[c] + 1 >= len(ep.calls[c]):
                        ph[c] = "done_after"
                    else:
                        ti[c] += 1
            if ph[c] == "agent" and pending[c] is None and t >= agent_end[c]:
                ph[c], t_phase[c] = "caller", agent_end[c]
            if ph[c] == "done_after" and t >= agent_end[c]:
                ph[c] = "done"
        for key, fin in list(inprog.items()):
            if fin <= t:
                c, k, sgm = key
                cache[c][(k, sgm)] = fin
                res.rendered += spent[key]
                del inprog[key]
        for w in range(W):
            if workers[w] > t:
                continue
            reactive = [r for r in reactive if (r[2], r[3]) not in cache[r[1]] and (r[1], r[2], r[3]) not in inprog]
            if reactive:
                reactive.sort()
                _, c, k, sgm = reactive.pop(0)
                d = render_time(g, sgm, workers, t); spent[(c, k, sgm)] = d
                inprog[(c, k, sgm)] = t + d; workers[w] = t + d
                res.render_starts.append(("needed", sum(x <= t for x in workers)))
                continue
            if sum(x <= t for x in workers) <= reserve:
                continue  # R(m): after a speculative start, at least m workers remain idle
            best, best_key = 0.0, None
            for c in range(n):
                for key, feats in _candidates(ep, c, ph[c], ti[c], t, t_phase[c], agent_end[c], pending[c], cache[c], inprog, rem_table, oracle):
                    sc = policy(feats)
                    if sc > best:
                        best, best_key = sc, key
            if best_key is not None:
                c, k, sgm = best_key
                d = render_time(g, sgm, workers, t); spent[best_key] = d
                inprog[best_key] = t + d; workers[w] = t + d
                res.render_starts.append(("speculative", sum(x <= t for x in workers)))
        t += DT
    if any(p != "done" for p in ph):
        raise RuntimeError("simulation reached its horizon before every call finished")
    for c in range(n):
        for (k, sgm) in cache[c]:
            if (k, sgm) not in used[c]:
                res.wasted += spent.get((c, k, sgm), g.cost[sgm])
    return res


