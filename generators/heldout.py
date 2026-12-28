"""Puzzle types used ONLY in our local test (split 'unseen'). build_data.py must never import this file."""
from itertools import combinations, permutations

from .core import NAMES, NUM, join, need, num, row
from fractions import Fraction


def committee(rng, d=3):
    n = 6
    who = sorted(rng.sample(NAMES, n))
    k = rng.choice([3, 4])
    rules = []
    for _ in range(5):
        a, b = rng.sample(who, 2)
        rules.append(rng.choice([
            (f"If {a} is chosen, {b} must be chosen.", lambda s, a=a, b=b: a not in s or b in s),
            (f"{a} and {b} cannot both be chosen.", lambda s, a=a, b=b: not (a in s and b in s)),
            (f"At least one of {a} and {b} must be chosen.", lambda s, a=a, b=b: a in s or b in s)]))
    teams = [s for s in combinations(who, k) if all(r[1](s) for r in rules)]
    need(len(teams) == 1)
    out = [p for p in who if p not in teams[0]]
    base = f"A team of {NUM[k]} must be chosen from {join(who)}. " + " ".join(r[0] for r in rules)
    if k == 4:
        p = rng.choice(out)
        opts = sorted([p] + rng.sample(teams[0], 2))
        return row(rng, "committee", d, "name", base + f" Which one of {join(opts)} is not in the team?", p, ["-"])
    p = rng.choice(teams[0])
    opts = sorted([p] + rng.sample(out, 2))
    return row(rng, "committee", d, "name", base + f" Which one of {join(opts)} is in the team?", p, ["-"])


def swaps(rng, d=3):
    who = rng.sample(NAMES, rng.randint(3, 5))
    items = rng.sample("ball book kite lamp cup pen hat".split(), len(who))
    h = dict(zip(who, items))
    q = [", ".join(f"{p} has a {i}" for p, i in h.items()) + "."]
    for _ in range(rng.randint(4, 7)):
        a, b = rng.sample(who, 2)
        h[a], h[b] = h[b], h[a]
        q.append(f"{a} and {b} swap what they hold.")
    p = rng.choice(who)
    return row(rng, "swaps", d, "word", " ".join(q) + f" What does {p} hold at the end?", h[p], ["-"])


def culprit(rng, d=3):
    who = rng.sample(NAMES, rng.choice([3, 4]))
    st = []
    for p in who:
        q = rng.choice(who)
        st.append(rng.choice([(f"{q if q != p else 'I'} did it", lambda c, q=q: c == q),
                              (f"{q if q != p else 'I'} did not do it", lambda c, q=q: c != q)]))
    k = rng.choice([1, len(who) - 1])
    ok = [c for c in who if sum(s[1](c) for s in st) == k]
    need(len(ok) == 1)
    return row(rng, "culprit", d, "name", f"One of {join(who)} broke the window. " + " ".join(f'{p} says: "{s[0]}."' for p, s in zip(who, st)) +
               f" Exactly {NUM[k]} of these statements {'is' if k == 1 else 'are'} true. Who broke the window?", ok[0], ["-"])


def cryptarithm(rng, d=3):
    a, b = rng.randint(12, 98), rng.randint(12, 98)
    c = a + b
    ds = sorted(set(f"{a}{b}{c}"))
    need(3 <= len(ds) <= 5)
    L = dict(zip(ds, rng.sample("ABCDEFGH", len(ds))))
    enc = lambda n: "".join(L[x] for x in str(n))
    ls = list(L.values())
    sols = []
    for p in permutations(range(10), len(ls)):
        m = dict(zip(ls, p))
        v = lambda w: int("".join(str(m[x]) for x in w))
        if all(m[enc(n)[0]] for n in (a, b, c)) and v(enc(a)) + v(enc(b)) == v(enc(c)):
            sols.append(m)
            need(len(sols) == 1)
    x = rng.choice(ls)
    return row(rng, "cryptarithm", d, "integer", f"In the sum {enc(a)} + {enc(b)} = {enc(c)}, each letter stands for a different digit and no number starts with 0. "
               f"Which digit does {x} stand for?", sols[0][x], ["-"])


def grid_paths(rng, d=3):
    r, c = rng.randint(2, 5), rng.randint(2, 5)
    b = (rng.randint(0, r), rng.randint(0, c)) if rng.random() < .6 else None
    need(b not in ((0, 0), (r, c)))
    w = {}
    for i in range(r + 1):
        for j in range(c + 1):
            w[i, j] = 0 if (i, j) == b else 1 if i == j == 0 else w.get((i - 1, j), 0) + w.get((i, j - 1), 0)
    need(w[r, c] > 0)
    x = f" The crossing {b[1]} east and {b[0]} north of the start is closed and cannot be used." if b else ""
    return row(rng, "grid_paths", d, "integer", f"In a town with square blocks, Meera walks from home to a shop {c} blocks east and {r} blocks north. She only walks east or north "
               f"along the streets.{x} How many different routes can she take?", w[r, c], ["-"])


def boats(rng, d=2):
    b, s, t = rng.randint(6, 20), rng.randint(1, 5), rng.randint(2, 6)
    if rng.random() < .5:
        return row(rng, "boats", d, "decimal", f"A boat covers {(b + s) * t} km downstream in {t} hours and {(b - s) * t} km upstream in the same time. What is the speed of the "
                   f"stream in km/h?", s, ["-"])
    D = (b * b - s * s) // rng.choice([1, 2])
    return row(rng, "boats", d, "decimal", f"A boat moves at {b} km/h in still water and the stream flows at {s} km/h. How many hours does it take to go {D} km downstream and come "
               "back?", num(Fraction(D, b + s) + Fraction(D, b - s)), ["-"])


def digit_count(rng, d=2):
    n, k = rng.randint(30, 400), rng.randint(1, 9)
    if rng.random() < .5:
        return row(rng, "digit_count", d, "integer", f"The pages of a book are numbered from 1 to {n}. How many digits are printed in all the page numbers together?",
                   sum(len(str(i)) for i in range(1, n + 1)), ["-"])
    return row(rng, "digit_count", d, "integer", f"The whole numbers from 1 to {n} are written down. How many times is the digit {k} written?",
               sum(str(i).count(str(k)) for i in range(1, n + 1)), ["-"])


def switches(rng, d=3):
    n, m = rng.randint(10, 40), rng.randint(3, 5)
    c = sum(sum(i % k == 0 for k in range(2, m + 1)) % 2 for i in range(1, n + 1))
    return row(rng, "switches", d, "integer", f"{n} lamps, numbered 1 to {n}, are all off. " + " ".join(f"Then every lamp whose number is a multiple of {k} is switched to its other "
               "state." for k in range(2, m + 1)) + " How many lamps are on at the end?", c, ["-"])


FAMILIES = {f.__name__: f for f in (committee, swaps, culprit, cryptarithm, grid_paths, boats, digit_count, switches)}
