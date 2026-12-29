"""Study 10 with replies that have no real sentence left out (found Dec 29, after scoring). Extra wait for those is always 0."""
import json, sys
sys.path.insert(0, sys.argv[1] + "/study9"); import rt9
for m in "ab":
    R = json.load(open(f"out-{m}/study10-machine-{m}.json"))["rows"]
    for arm in ("whole", "first"):
        x = [r for r in R if r["arm"] == arm]; n = real = 0
        for r in x:
            ep = rt9.sim7.make_episode(r["seed"], 10); g = ep.graph; k = 0
            for call in ep.calls:
                for i, t in enumerate(call):
                    k += 1; real += bool(g.pieces[t.state][t.act])
                    if g.nxt[t.state][t.act] < 0: break
            assert k == len(r["lat"]), (r["seed"], k, len(r["lat"])); n += k
        e = 1000 * sum(sum(r["extra"]) for r in x); print(m, arm, "replies", n, "with real content", real, "| extra wait: all %.2f ms, real only %.2f ms" % (e / n, e / real))
