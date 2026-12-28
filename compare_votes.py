"""Compare voting rules on saved generations (made with SOLVE_AGREE=1.01, so every puzzle has all votes of both modes).

python compare_votes.py out/main/generations.jsonl data/local_test.jsonl
"""
import json
import sys
from collections import defaultdict

from evaluate import score
from solve import vote


def load(path):
    g = defaultdict(lambda: {"trained": [], "base": []})
    for l in open(path, encoding="utf-8"):
        x = json.loads(l)
        g[x["id"]][x["mode"]].append(x)
    return g


def run(g, labels, t, b, agree, w=1.0):
    """t trained votes, b base votes, agreement needed to skip base mode, weight of a base vote."""
    pred, tok, sent = {}, 0, 0
    for i, m in g.items():
        T, B = m["trained"][:t], []
        if t == 0 or vote([x["text"] for x in T])[1] < agree:
            B, sent = m["base"][:b], sent + bool(b)
        pred[i], _ = vote([x["text"] for x in T + B], [1.0] * len(T) + [w] * len(B))
        tok += sum(x["n_tokens"] for x in T + B)
    obj, split, _ = score(pred, labels)
    return obj, split, tok / len(g), sent / len(g)


if __name__ == "__main__":
    g, labels = load(sys.argv[1]), [json.loads(l) for l in open(sys.argv[2], encoding="utf-8")]
    n, k = max(len(m["trained"]) for m in g.values()), max(len(m["base"]) for m in g.values())
    rules = [("untrained, 1 answer", 0, 1, 0, 1), (f"untrained, {k} votes", 0, k, 0, 1),
             ("trained, 1 answer", 1, 0, 0, 1), (f"trained, {n} votes", n, 0, 0, 1)]
    rules += [(f"two minds, agree {a}, base weight {w}", n, k, a, w) for a in (0.41, 0.61, 0.81, 1.01) for w in (0.5, 1.0, 2.0)]
    print(f"{'rule':42} total   seen  harder unseen  tokens  to base")
    for name, t, b, a, w in rules:
        o, s, tok, sent = run(g, labels, t, b, a, w)
        print(f"{name:42} {o:.3f}  " + "  ".join(f"{s.get(x, 0):.3f}" for x in ("seen", "harder", "unseen")) + f"  {tok:6.0f}  {sent:.0%}")
