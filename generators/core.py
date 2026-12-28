"""Shared helpers and the arrangement engine.

The engine makes puzzles that pure step-by-step elimination can solve. Every elimination step is sound, so a
puzzle it solves has exactly one solution. The steps double as the worked solution.
"""
import hashlib
import json

MALE = ("Aarav Aditya Alok Amit Anil Arjun Dev Farhan Gaurav Harsh Imran Ishaan Kabir Karan Manav Mohan Nikhil Omkar "
        "Pranav Rahul Ravi Rohan Sahil Sameer Suresh Tarun Varun Vikram Yash Zubin").split()
FEMALE = ("Aditi Ananya Anjali Asha Bhavna Charu Deepa Divya Esha Fatima Gauri Isha Jaya Kavya Lakshmi Leela Meera "
          "Nadia Neha Nisha Pooja Priya Riya Sana Shreya Sneha Swati Tanvi Tara Zoya").split()
NAMES = sorted(MALE + FEMALE)
ORD = ["zeroth", "first", "second", "third", "fourth", "fifth", "sixth", "seventh", "eighth", "ninth", "tenth"]
NUM = ["zero", "one", "two", "three", "four", "five", "six", "seven", "eight", "nine", "ten"]
FMT = {
    "integer": ["Answer with just the integer.", "Give only the number."],
    "decimal": ["Answer with just the number, rounded to 2 decimal places if needed."],
    "name": ["Answer with just the name.", "Give only the name."],
    "word": ["Answer with just the word."],
    "direction": ["Answer with just the direction (e.g. North, South-West)."],
    "day": ["Answer with just the day of the week."],
    "time": ["Answer in 24-hour HH:MM format."],
    "sequence": ["Answer with just the term, no spaces."],
}


class Retry(Exception):
    """This random draw does not give a good puzzle; draw again."""


def need(ok):
    if not ok:
        raise Retry


def num(x):
    """Exact number -> text, at most 2 decimals (half-up, as the official scorer rounds)."""
    from decimal import ROUND_HALF_UP, Decimal
    from fractions import Fraction
    f = Fraction(x)
    q = (Decimal(f.numerator) / Decimal(f.denominator)).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
    s = f"{q:.2f}".rstrip("0").rstrip(".")
    return "0" if s == "-0" else s


def join(xs):
    xs = list(xs)
    return xs[0] if len(xs) == 1 else ", ".join(xs[:-1]) + " and " + xs[-1]


def row(rng, family, difficulty, answer_type, question, answer, steps, fmt=None):
    question = question.strip() + " " + (fmt or rng.choice(FMT[answer_type]))
    solution = "\n".join(steps) + f"\nANSWER: {answer}"
    rid = family + "-" + hashlib.sha256(question.encode()).hexdigest()[:12]
    return {"id": rid, "family": family, "difficulty": difficulty, "answer_type": answer_type,
            "question": question, "answer": str(answer), "solution": solution}


def make(fn, rng, *a, **k):
    for _ in range(5000):
        try:
            return fn(rng, *a, **k)
        except Retry:
            pass
    raise RuntimeError(f"{fn.__name__}: no puzzle after 5000 draws")


def write_jsonl(path, rows):
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        for r in rows:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")


# ---------------------------------------------------------------- arrangement engine
def holds(c, p, n, circ=False):
    """Does clue c = (kind, a, b, k) hold for positions p (item -> 1..n)?"""
    kind, a, b, k = c
    if kind == "at":
        return p[a] == k
    if kind == "notat":
        return p[a] != k
    d = p[b] - p[a]
    if circ:
        d %= n
        return {"off": d == k % n, "gap": d in (k % n, -k % n), "notadj": d not in (1, n - 1)}[kind]
    return {"off": d == k, "gap": abs(d) == k, "before": d > 0, "notadj": abs(d) != 1, "same": d == 0}[kind]


def propagate(groups, clues, n, circ=False, start=None):
    """Eliminate positions until nothing changes. Returns (domains, steps); steps = [(why, item, domain)]."""
    dom = {x: set(range(1, n + 1)) for g in groups for x in g}
    steps = []
    if start:
        dom[start] = {1}

    def cut(x, new, why):
        if new != dom[x]:
            need(new)
            dom[x] = new
            steps.append((why, x, frozenset(new)))
            return True
        return False

    def spread():
        """Each position holds one item per group; a position only one item can take belongs to it."""
        ch = False
        for g in groups:
            fixed = {next(iter(dom[x])) for x in g if len(dom[x]) == 1}
            for x in g:
                if len(dom[x]) > 1:
                    ch |= cut(x, dom[x] - fixed, "taken")
            for v in range(1, n + 1):
                c = [x for x in g if v in dom[x]]
                need(c)
                if len(c) == 1 and len(dom[c[0]]) > 1:
                    ch |= cut(c[0], {v}, "only")
        return ch

    order = sorted(range(len(clues)), key=lambda i: clues[i][0] != "at")
    changed = True
    while changed:
        changed = False
        for i in order:
            kind, a, b, k = c = clues[i]
            if b is None:
                changed |= cut(a, {v for v in dom[a] if holds(c, {a: v}, n, circ)}, i)
                continue
            diff = any(a in g and b in g for g in groups)
            ok = [(u, v) for u in dom[a] for v in dom[b] if not (diff and u == v) and holds(c, {a: u, b: v}, n, circ)]
            changed |= cut(a, {u for u, _ in ok}, i)
            changed |= cut(b, {v for _, v in ok}, i)
        while spread():
            changed = True
    return dom, steps


def arrange(rng, groups, n, candidates, circ=False, start=None, max_steps=34):
    """candidates(truth) -> true clues. Returns (truth, minimal shuffled clues, steps)."""
    truth = {}
    for g in groups:
        for x, v in zip(g, rng.sample(range(1, n + 1), n)):
            truth[x] = v
    if start:  # rotate so that the reference person sits in seat 1
        s = truth[start]
        truth = {x: (v - s) % n + 1 for x, v in truth.items()}
    pool = candidates(truth)
    rng.shuffle(pool)
    pool = pool[:5 * n]
    clues = []
    solved = False
    for c in pool:
        clues.append(c)
        dom, _ = propagate(groups, clues, n, circ, start)
        if all(len(d) == 1 for d in dom.values()):
            solved = True
            break
    need(solved)
    for c in list(clues):
        rest = [x for x in clues if x is not c]
        dom, _ = propagate(groups, rest, n, circ, start)
        if all(len(d) == 1 for d in dom.values()):
            clues = rest
    rng.shuffle(clues)
    dom, steps = propagate(groups, clues, n, circ, start)
    need({x: next(iter(d)) for x, d in dom.items()} == truth)
    need(len(steps) <= max_steps)
    return truth, clues, steps


def explain(steps, unit, label=lambda x: x):
    """Steps -> lines. 'taken' cuts are only written when they fix the item."""
    out = []
    on = "on" if unit in ("floor", "day") else "in"
    for why, x, d in steps:
        vals = sorted(d)
        if len(vals) > (1 if why == "taken" else 4):
            continue
        where = f"{label(x)} is {on} {unit} {vals[0]}" if len(vals) == 1 else \
            f"{label(x)} can only be {on} {unit}s {', '.join(map(str, vals))}"
        if why == "taken":
            out.append(f"- The other {unit}s are taken, so {where}.")
        elif why == "only":
            out.append(f"- Nothing else can go {on} {unit} {vals[0]}, so {where}.")
        else:
            out.append(f"- Clue {why + 1}: {where}.")
    return out


def numbered(lines):
    return "\n".join(f"{i}. {t}" for i, t in enumerate(lines, 1))
