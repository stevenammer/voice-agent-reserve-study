"""Does the Python rule used in both studies match the proved one? Random replies in whole milliseconds."""
import os, random, subprocess, sys, tempfile; sys.argv = ["x", "none"]; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import slow
H = os.path.dirname(os.path.abspath(__file__)); r = random.Random(7); C = []
class G: pass
for _ in range(20000):
    k = r.randint(1, 6); f = r.choice([.3, .8, 1, 1.3, 2]); p = [r.randint(100, 4000) for _ in range(k)]; c = [max(1, int(x * f * r.uniform(.6, 1.4))) for x in p]; C.append((r.randint(0, 1500), c, p))
def py(b, c, p):
    g = G(); g.text = {i: ("t", i) for i in range(len(c))}; g.play = dict(enumerate(p)); slow.sim9.SOLO.update({("t", i): x for i, x in enumerate(c)}); return slow.opening(g, list(range(len(c))), b, 1, 0)
def bad(b, c, p): return next((m for m in range(1, len(c)) if sum(c[m:]) <= b + sum(p[:-1])), len(c))  # planted bug: totals only
P = [py(*x) for x in C]; B = [bad(*x) for x in C]
src = open(H + "/Opening.lean").read().split("#print")[0] + '''
def main : IO Unit := do
  let s ← (← IO.getStdin).readToEnd
  for l in s.splitOn "\\n" do
    let v := (l.splitOn " ").filterMap String.toInt?
    match v with
    | b :: _ :: p :: rest =>
      let rec go : List Int → List (Int × Int)
        | r :: q :: t => (r, q) :: go t
        | _ => []
      IO.println (toString (1 + Stream.fewest (b + p) (go rest)))
    | _ => pure ()
'''
with tempfile.TemporaryDirectory() as tmp:
    check = os.path.join(tmp, "Check.lean")
    with open(check, "w") as f: f.write(src)
    out = subprocess.run(["lean", "--run", check], input="\n".join(f"{b} " + " ".join(f"{x} {y}" for x, y in zip(c, p)) for b, c, p in C), capture_output=True, text=True, check=True)
    L = [int(x) for x in out.stdout.split()]
    if len(L) != len(C): raise RuntimeError("Lean returned an unexpected number of replies")
print(out.stderr[:500]); print("replies", len(L), "| Python and the proved rule disagree on", sum(a != b for a, b in zip(P, L)), "| a planted bug is caught on", sum(a != b for a, b in zip(B, L)), "| answers seen", sorted(set(L)))
