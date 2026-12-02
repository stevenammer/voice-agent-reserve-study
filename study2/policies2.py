"""Study 2 policies. The formula language and search operators are study 1's (../policies.py), with is_head added."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import policies as P1  # noqa: E402
import sim2  # noqa: E402

P1.FEATURES = sim2.FEATURES          # the search may use is_head
import policies  # noqa: E402,F401  (same module object)

reactive, top_k, oracle = P1.reactive, P1.top_k, P1.oracle


def cores_only(theta):
    return lambda f: f["p"] * f["is_core"] - theta


def first_sentence_only(theta):
    return lambda f: f["p"] * f["is_head"] - theta


THETAS = (0.0, 0.03, 0.06, 0.12, 0.2, 0.3)
