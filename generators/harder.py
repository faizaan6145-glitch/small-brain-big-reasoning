"""The 8 public families above the training difficulty (levels 4-5), with our own wording."""
from datetime import date, timedelta
from fractions import Fraction
from math import isqrt

from .core import FEMALE, MALE, NAMES, NUM, ORD, arrange, explain, join, need, num, numbered, row

DAYS = "Monday Tuesday Wednesday Thursday Friday Saturday Sunday".split()
DIRS = ["North", "North-East", "East", "South-East", "South", "South-West", "West", "North-West"]
WORDS = ("PLANET SILVER GARDEN MARKET BRIDGE CANDLE WINTER ORANGE TEMPLE ROCKET FOREST JUNGLE PENCIL MIRROR CAMERA "
         "DOCTOR FLOWER HAMMER ISLAND KITTEN LADDER MONKEY NUMBER PALACE RABBIT SCHOOL TICKET VIOLET WINDOW YELLOW "
         "CASTLE DRAGON ENGINE FATHER GUITAR HONEST INSECT JACKET").split()


# ---------------------------------------------------------------- seating
def linear_pool(t, n, items):
    pool = []
    for a in items:
        if t[a] in (1, n) or a == items[0]:
            pool.append(("at", a, None, t[a]))
        for b in items:
            if a == b:
                continue
            d = t[b] - t[a]
            if 1 <= d <= 3:
                pool.append(("off", a, b, d))
            if d > 0:
                pool.append(("before", a, b, 0))
                if d > 1:
                    pool.append(("gap", a, b, d))
            if a < b and abs(d) != 1:
                pool.append(("notadj", a, b, 0))
    return pool


def seating(rng, difficulty=4):
    n = rng.choice([8, 8, 9]) if difficulty > 3 else rng.choice([5, 6, 7])
    who = rng.sample(NAMES, n)
    if rng.random() < 0.5:
        t, clues, steps = arrange(rng, [who], n, lambda t: linear_pool(t, n, who))
        face = rng.choice(["north", "south"])
        txt = []
        for kind, a, b, k in clues:
            if kind == "at":
                txt.append(f"{a} is at the {'left' if k == 1 else 'right'} end." if k in (1, n)
                           else f"{a} has the {ORD[k]} seat from the left end.")
            elif kind == "off":
                txt.append(f"{a} is {'immediately' if k == 1 else ORD[k]} to the left of {b}." if rng.random() < .5
                           else f"{b} is {'immediately' if k == 1 else ORD[k]} to the right of {a}.")
            elif kind == "gap":
                txt.append(f"Exactly {NUM[k - 1]} {'person sits' if k == 2 else 'people sit'} between {a} and {b}.")
            elif kind == "before":
                txt.append(f"{a} sits somewhere to the left of {b}.")
            else:
                txt.append(f"{a} and {b} are not next to each other.")
        q = (f"{NUM[n].capitalize()} people, {join(who)}, are seated in one straight row, all facing {face}. Left and "
             f"right are as seen by the seated people.\n{numbered(txt)}\n")
        order = sorted(who, key=t.get)
        s = [f"Number the seats 1 to {n} from the left end."] + explain(steps, "seat")
        s.append("Order from the left: " + ", ".join(order) + ".")
        r = rng.random()
        if r < .4:
            k = rng.randint(2, n - 1)
            side = rng.choice(["left", "right"])
            a = order[k - 1] if side == "left" else order[-k]
            return row(rng, "seating", difficulty, "name", q + f"Who is {ORD[k]} from the {side} end?", a,
                       s + [f"The {ORD[k]} seat from the {side} end has {a}."])
        if r < .7:
            i = rng.randrange(n - 2)
            k = rng.randint(1, min(3, n - 1 - i))
            a, x = order[i + k], order[i]
            return row(rng, "seating", difficulty, "name",
                       q + f"Who sits {'immediately' if k == 1 else ORD[k]} to the right of {x}?", a,
                       s + [f"{x} is in seat {i + 1}, so seat {i + 1 + k} is needed: {a}."])
        i, j = sorted(rng.sample(range(n), 2))
        return row(rng, "seating", difficulty, "integer", q + f"How many people sit between {order[i]} and {order[j]}?",
                   j - i - 1, s + [f"Seats {i + 1} and {j + 1} have {j - i - 1} seats between them."])
    ref = who[0]

    def pool(t):
        out = []
        for a in who:
            for b in who:
                if a != b:
                    d = (t[b] - t[a]) % n
                    if d <= 3:
                        out.append(("off", a, b, d))
                    if a < b and d not in (1, n - 1):
                        out.append(("notadj", a, b, 0))
                    if a < b and min(d, n - d) == 1:
                        out.append(("gap", a, b, 1))
        return out
    t, clues, steps = arrange(rng, [who], n, pool, circ=True, start=ref)
    txt = []
    for kind, a, b, k in clues:  # seats run clockwise; facing the centre, clockwise = to the left
        if kind == "off":
            w = "immediately" if k == 1 else ORD[k]
            txt.append(f"{b} is {w} to the left of {a}." if rng.random() < .5 else f"{a} is {w} to the right of {b}.")
        else:
            txt.append(f"{a} and {b} are {'' if kind == 'gap' else 'not '}neighbours.")
    order = sorted(who, key=t.get)
    q = (f"{NUM[n].capitalize()} people, {join(who)}, sit evenly spaced around a round table, all facing the centre. "
         f"Left and right are from each person's own point of view.\n{numbered(txt)}\n")
    i, k = rng.randrange(n), rng.randint(1, 3)
    side = rng.choice(["left", "right"])
    j = (i + (k if side == "left" else -k)) % n
    s = [f"Put {ref} in seat 1 and number the seats 1 to {n} clockwise. Facing the centre, clockwise is to the left."]
    s += explain(steps, "seat") + ["Clockwise order: " + ", ".join(order) + "."]
    s.append(f"{order[i]} is in seat {i + 1}; {k} to the {side} is seat {j + 1}, which is {order[j]}.")
    return row(rng, "seating", difficulty, "name",
               q + f"Who sits {'immediately' if k == 1 else ORD[k]} to the {side} of {order[i]}?", order[j], s)


# ---------------------------------------------------------------- scheduling
THEMES = [("speaker", "gives a talk", "topic", "Robotics Genetics Finance Poetry Climate Design Law".split()),
          ("doctor", "is on duty", "ward", "Cardiology Neurology Paediatrics Surgery Dermatology Oncology Radiology".split()),
          ("dancer", "performs", "style", "Kathak Odissi Salsa Ballet Bhangra Garba Tango".split()),
          ("chef", "cooks", "dish", "Biryani Pasta Dosa Ramen Tacos Paella Risotto".split())]


def scheduling(rng, difficulty=4):
    n = rng.choice([6, 7]) if difficulty > 3 else 5
    role, verb, kind2, vals = rng.choice(THEMES)
    who, sub = rng.sample(NAMES, n), rng.sample(vals, n)
    lab = {**{p: p for p in who}, **{s: f"the {s} {kind2}" for s in sub}}

    def pool(t):
        out = linear_pool(t, n, who) + linear_pool(t, n, sub)
        for a in who:
            for b in sub:
                d = t[b] - t[a]
                out += [("same", a, b, 0)] * 2 if d == 0 else []
                if d == 1:
                    out.append(("off", a, b, 1))
                elif d > 1:
                    out.append(("before", a, b, 0))
                if d == -1:
                    out.append(("off", b, a, 1))
        return out
    t, clues, steps = arrange(rng, [who, sub], n, pool)
    cap = lambda s: s[0].upper() + s[1:]
    txt = []
    for kind, a, b, k in clues:
        A, B = lab[a], lab.get(b)
        if kind == "at":
            txt.append(f"{cap(A)} is on {DAYS[k - 1]}.")
        elif kind == "same":
            txt.append(f"{A} has {B}.")
        elif kind == "off":
            txt.append(f"{cap(A)} is {'the day' if k == 1 else NUM[k] + ' days'} before {B}.")
        elif kind == "gap":
            txt.append(f"There {'is' if k == 2 else 'are'} exactly {NUM[k - 1]} day{'s' * (k > 2)} between {A} and {B}.")
        elif kind == "before":
            txt.append(f"{cap(A)} comes on some day before {B}.")
        else:
            txt.append(f"{cap(A)} and {B} are not on consecutive days.")
    q = (f"Each day from Monday to {DAYS[n - 1]}, exactly one {role} {verb}. The {role}s are {join(who)}. Each has a "
         f"different {kind2}: {join(sub)}.\n{numbered(txt)}\n")
    s = ["Number the days: " + ", ".join(f"{d} = {i}" for i, d in enumerate(DAYS[:n], 1)) + "."]
    s += explain(steps, "day", lambda x: cap(lab[x]))
    at = {v: x for x, v in t.items() if x in who}
    atsub = {v: x for x, v in t.items() if x in sub}
    v = rng.randint(1, n)
    r = rng.random()
    s.append(f"Day {v} ({DAYS[v - 1]}) has {at[v]} with the {atsub[v]} {kind2}.")
    if r < .35:
        return row(rng, "scheduling", difficulty, "name", q + f"Who has the {atsub[v]} {kind2}?", at[v], s)
    if r < .7:
        return row(rng, "scheduling", difficulty, "word", q + f"Which {kind2} does {at[v]} have?", atsub[v], s)
    return row(rng, "scheduling", difficulty, "day", q + f"On which day is the {atsub[v]} {kind2}?", DAYS[v - 1], s)


# ---------------------------------------------------------------- blood relations
RELS = ("father mother son daughter brother sister grandfather grandmother grandson granddaughter uncle aunt nephew "
        "niece husband wife cousin father-in-law mother-in-law son-in-law daughter-in-law brother-in-law "
        "sister-in-law").split()


class Family:
    def __init__(self, rng):
        names = {'M': iter(rng.sample(MALE, 30)), 'F': iter(rng.sample(FEMALE, 30))}
        self.sex, self.par, self.sp = {}, {}, {}

        def person(sex, parents=None):
            p = next(names[sex])
            self.sex[p] = sex
            self.par[p] = parents
            return p

        def couple(a):
            b = person("F" if self.sex[a] == "M" else "M")
            self.sp[a], self.sp[b] = b, a
            return (a, b) if self.sex[a] == "M" else (b, a)
        level = [person("M")]
        for _ in range(2):
            nxt = []
            for a in level:
                pair = couple(a)
                nxt += [person(rng.choice("MF"), pair) for _ in range(rng.randint(2, 3))]
            level = nxt
        for a in rng.sample(level, 2):
            couple(a)

    def rel(self, x, y):
        """What x is to y, or None when no listed word fits."""
        m = self.sex[x] == "M"
        P = lambda p: set(self.par[p] or ())
        sib = lambda a, b: a != b and P(a) and P(a) == P(b)
        s = self.sp.get(y)
        if s == x:
            return "husband" if m else "wife"
        if x in P(y):
            return "father" if m else "mother"
        if y in P(x):
            return "son" if m else "daughter"
        if sib(x, y):
            return "brother" if m else "sister"
        if any(x in P(p) for p in P(y)):
            return "grandfather" if m else "grandmother"
        if any(y in P(p) for p in P(x)):
            return "grandson" if m else "granddaughter"
        if any(sib(x, p) or (self.sp.get(x) and sib(self.sp[x], p)) for p in P(y)):
            return "uncle" if m else "aunt"
        if any(sib(y, p) or (s and sib(s, p)) for p in P(x)):
            return "nephew" if m else "niece"
        if any(sib(p, q) for p in P(x) for q in P(y)):
            return "cousin"
        if s and x in P(s):
            return "father-in-law" if m else "mother-in-law"
        if self.sp.get(x) and y in P(self.sp[x]):
            return "son-in-law" if m else "daughter-in-law"
        if (s and sib(x, s)) or (self.sp.get(x) and sib(self.sp[x], y)):
            return "brother-in-law" if m else "sister-in-law"
        return None


def blood(rng, difficulty=4):
    f = Family(rng)
    near = {"father", "mother", "son", "daughter", "brother", "sister", "husband", "wife"}
    path = [rng.choice(list(f.sex))]
    want = rng.choice([5, 6]) if difficulty > 3 else 3
    while len(path) <= want:
        cur = path[-1]
        opts = [p for p in f.sex if p not in path and f.rel(p, cur) in near and f.rel(p, path[0])]
        need(opts)
        path.append(rng.choice(opts))
    x, y = path[-1], path[0]
    need(f.rel(x, y) not in near)
    facts, sexed = [], set()
    for a, b in zip(path, path[1:]):
        u, v = (a, b) if rng.random() < .5 else (b, a)
        r = f.rel(u, v)
        facts.append(f"{u} is {v}'s {r}." if rng.random() < .5 else f"{u} is the {r} of {v}.")
        sexed.add(u)
        if r in ("husband", "wife"):
            sexed.add(v)
    facts += [f"{p} is {'male' if f.sex[p] == 'M' else 'female'}." for p in path if p not in sexed]
    rng.shuffle(facts)
    q = ("Consider these facts about one family. " + " ".join(facts) + " Assume every marriage is between a man and a "
         "woman, nobody has married more than once, there are no step- or half-relations, and there are no family "
         f"links other than those implied by the statements. How is {x} related to {y}? Complete the sentence "
         f"\"{x} is {y}'s ____.\" Choose one word from: {', '.join(RELS)}.")
    s = ["Chain of links: " + " - ".join(path) + f". Work out each person's relation to {y}."]
    for i, p in enumerate(path[1:], 1):
        r = f.rel(p, y)
        s.append(f"{p} is {y}'s {r}." if i == 1 else
                 f"{p} is {path[i - 1]}'s {f.rel(p, path[i - 1])} and {path[i - 1]} is {y}'s {f.rel(path[i - 1], y)}, "
                 f"so {p} is {y}'s {r}.")
    return row(rng, "blood", difficulty, "word", q, f.rel(x, y), s)


# ---------------------------------------------------------------- direction sense
def direction(rng, difficulty=4):
    who = rng.choice(NAMES)
    n = rng.randint(6, 8) if difficulty > 3 else 4
    x = y = 0
    h = rng.choice([0, 2, 4, 6])
    k = rng.randint(2, 15)
    q = [f"{who} leaves the hostel and walks {k} km {DIRS[h].lower()}."]
    s = ["Put the hostel at (0, 0), East = +x, North = +y."]
    step = {0: (0, 1), 2: (1, 0), 4: (0, -1), 6: (-1, 0)}
    x, y = step[h][0] * k, step[h][1] * k
    s.append(f"{k} km {DIRS[h]}: ({x}, {y}).")
    for _ in range(n - 1):
        t = rng.choice([("turns left", -2), ("turns right", 2), ("turns left", -2), ("turns right", 2), ("turns back", 4)])
        h = (h + t[1]) % 8
        k = rng.randint(2, 15)
        x, y = x + step[h][0] * k, y + step[h][1] * k
        q.append(f"{rng.choice(['Then', 'Next,'])} {who} {t[0]} and walks {k} km.")
        s.append(f"{t[0].capitalize()}, now facing {DIRS[h]}, {k} km: ({x}, {y}).")
    need((x, y) != (0, 0))
    d2 = x * x + y * y
    if rng.random() < .5:
        need(isqrt(d2) ** 2 == d2)
        s.append(f"Distance = sqrt({abs(x)}^2 + {abs(y)}^2) = sqrt({d2}) = {isqrt(d2)}.")
        return row(rng, "direction", difficulty, "integer", " ".join(q) +
                   f" How far (in km) is {who} from the hostel in a straight line?", isqrt(d2), s)
    need(x == 0 or y == 0 or abs(x) == abs(y))
    sg = lambda v: (v > 0) - (v < 0)
    ans = {(0, 1): 0, (1, 1): 1, (1, 0): 2, (1, -1): 3, (0, -1): 4, (-1, -1): 5, (-1, 0): 6, (-1, 1): 7}[sg(x), sg(y)]
    s.append(f"({x}, {y}) lies {DIRS[ans]} of the hostel.")
    return row(rng, "direction", difficulty, "direction", " ".join(q) +
               f" In which direction is {who} from the hostel now?", DIRS[ans], s)


# ---------------------------------------------------------------- coding-decoding
def _sh(w, ks):
    return "".join(chr((ord(c) - 65 + ks[i % len(ks)]) % 26 + 65) for i, c in enumerate(w))


def coding(rng, difficulty=4):
    a, b, c = rng.sample(WORDS, 3)
    k1, k2 = rng.choice([i for i in range(-6, 7) if i]), rng.choice([i for i in range(-6, 7) if i])
    need(k1 != k2)
    mode = rng.choice(["rev", "atbash", "swap", "pos"])
    if mode == "pos":
        ks, desc = [k1 + i for i in range(6)], f"letter number i moves by {k1:+d} + (i - 1)"
        pre, pdesc = (lambda w: w), ""
    else:
        ks, desc = [k1, k2], f"the letters move alternately by {k1:+d} and {k2:+d}"
        pre = {"rev": lambda w: w[::-1], "atbash": lambda w: "".join(chr(155 - ord(z)) for z in w),
               "swap": lambda w: "".join(w[i + 1] + w[i] for i in range(0, len(w), 2))}[mode]
        pdesc = {"rev": "write the word backwards", "atbash": "swap each letter for its opposite (A-Z, B-Y, ...)",
                 "swap": "swap the letters in each pair (1-2, 3-4, 5-6)"}[mode]
    enc = lambda w: _sh(pre(w), ks)
    s = [f"Compare {a} with {enc(a)}." + (f" First {pdesc}: {pre(a)}." if pdesc else "")]
    det = lambda w: ", ".join(f"{p}{ks[i % len(ks)]:+d}={e}" for i, (p, e) in enumerate(zip(pre(w), enc(w))))
    s += [f"Then {desc}: {det(a)}. This matches.", f"Check {b}: {det(b)}, giving {enc(b)}. This matches."]
    q = (f"One fixed letter rule turns {a} into {enc(a)} and {b} into {enc(b)}. The alphabet wraps around (A follows Z). ")
    if rng.random() < .6:
        s += ([f"{c}: {pdesc}: {pre(c)}."] if pdesc else []) + [f"Shift: {det(c)}, giving {enc(c)}."]
        return row(rng, "coding", difficulty, "sequence", q + f"What does {c} become?", enc(c), s)
    back = ", ".join(f"{e}{-ks[i % len(ks)]:+d}={p}" for i, (p, e) in enumerate(zip(pre(c), enc(c))))
    s.append(f"Decode {enc(c)} by undoing the shifts: {back}, giving {pre(c)}.")
    if pdesc:
        s.append(f"Undo the first step on {pre(c)}: {c}.")
    return row(rng, "coding", difficulty, "sequence", q + f"Which word becomes {enc(c)}?", c, s)


# ---------------------------------------------------------------- series
def series(rng, difficulty=4):
    mode = rng.choice(["cubic", "muladd", "fib", "inter", "diffgeo", "poly", "wrong"])
    n = 7
    if mode in ("cubic", "wrong"):
        a, d, dd, ddd = rng.randint(1, 30), rng.randint(1, 9), rng.randint(1, 6), rng.randint(1, 4)
        t, e, g = [a], d, dd
        for _ in range(n):
            t.append(t[-1] + e)
            e, g = e + g, g + ddd
        D = [v - u for u, v in zip(t, t[1:])]
        E = [v - u for u, v in zip(D, D[1:])]
        if mode == "wrong":
            i = rng.randint(2, n - 2)
            bad = t[i] + rng.choice([-3, -2, -1, 1, 2, 3])
            sh = t[:i] + [bad] + t[i + 1:]
            s = [f"The correct pattern has differences {', '.join(map(str, D))}.",
                 f"Those differences grow by {', '.join(map(str, E))}, which rises by {ddd} each time.",
                 f"With this pattern the {ORD[i + 1]} term must be {t[i - 1]} + {D[i - 1]} = {t[i]}, but {bad} is given. "
                 "All other terms fit."]
            return row(rng, "series", difficulty, "integer", "One number breaks the pattern in this series: " +
                       ", ".join(map(str, sh)) + ". Which number is wrong?", bad, s)
        s = [f"Differences: {', '.join(map(str, D[:-1]))}.", f"Second differences: {', '.join(map(str, E[:-1]))}, "
             f"rising by {ddd}.", f"Next second difference: {E[-1]}. Next difference: {D[-2]} + {E[-1]} = {D[-1]}.",
             f"Next term: {t[-2]} + {D[-1]} = {t[-1]}."]
    elif mode == "muladd":
        a, m, c = rng.randint(1, 9), rng.randint(2, 3), rng.choice([-3, -2, -1, 1, 2, 3, 4, 5])
        t = [a]
        for _ in range(6):
            t.append(t[-1] * m + c)
        need(t[1] > t[0])
        s = [f"Test 'x {m} then {c:+d}': " + ", ".join(f"{u} x {m} {c:+d} = {v}" for u, v in zip(t[:3], t[1:4])) + ".",
             f"Next term: {t[-2]} x {m} {c:+d} = {t[-1]}."]
    elif mode == "fib":
        a, b, c = rng.randint(1, 12), rng.randint(1, 12), rng.choice([0, 1, 2, 3])
        t = [a, b]
        for _ in range(6):
            t.append(t[-1] + t[-2] + c)
        x = f" + {c}" if c else ""
        s = [f"Each term is the sum of the two before it{x}: " +
             ", ".join(f"{t[i]} + {t[i + 1]}{x} = {t[i + 2]}" for i in range(3)) + ".",
             f"Next term: {t[-3]} + {t[-2]}{x} = {t[-1]}."]
    elif mode == "inter":
        a, m, b, d = rng.randint(1, 6), rng.randint(2, 3), rng.randint(5, 60), rng.choice([-7, -5, -4, 4, 6, 9])
        u, v = [a * m ** i for i in range(5)], [b + d * i for i in range(5)]
        t = [z for p in zip(u, v) for z in p][:rng.choice([9, 10])]
        s = [f"Two series alternate. Odd places: {', '.join(map(str, t[:-1][::2]))} (x {m}). "
             f"Even places: {', '.join(map(str, t[:-1][1::2]))} ({d:+d}).",
             f"The next term follows {t[-3]}: " + (f"{t[-3]} x {m}" if len(t) % 2 else f"{t[-3]} {d:+d}") + f" = {t[-1]}."]
    elif mode == "diffgeo":
        a, d, m = rng.randint(1, 20), rng.randint(1, 5), rng.randint(2, 3)
        D = [d * m ** i for i in range(6)]
        t = [a]
        for z in D:
            t.append(t[-1] + z)
        s = [f"Differences: {', '.join(map(str, D[:-1]))}. Each is {m} times the one before.",
             f"Next difference: {D[-1]}. Next term: {t[-2]} + {D[-1]} = {t[-1]}."]
    else:
        p, c, st = rng.choice([2, 3]), rng.choice([-2, -1, 1, 2]), rng.randint(1, 4)
        t = [i ** p + c * i for i in range(st, st + 7)]
        need(len(set(t)) == 7)
        s = [f"Each term is k^{p} {c:+d}k: " + ", ".join(f"k={k}: {k}^{p} {c * k:+d} = {k ** p + c * k}"
                                                       for k in range(st, st + 3)) + ".",
             f"Next, k={st + 6}: {(st + 6) ** p} {c * (st + 6):+d} = {t[-1]}."]
    return row(rng, "series", difficulty, "integer",
               rng.choice(["Continue the series: ", "Find the number that comes next: ", "Which number follows? "]) +
               ", ".join(map(str, t[:-1])) + ", ?", t[-1], s)


# ---------------------------------------------------------------- clocks and calendars
def calendar(rng, difficulty=4):
    mode = rng.choice(["count", "chain", "gain", "span"])
    if mode == "count":
        y, d = rng.randint(1990, 2040), rng.randrange(7)
        leap = y % 4 == 0
        first = date(y, 1, 1).weekday()
        c = sum((date(y, 1, 1) + timedelta(i)).weekday() == d for i in range(366 if leap else 365))
        s = [f"{y} is {'a leap year with 366 days = 52 weeks + 2 days' if leap else 'an ordinary year with 365 days = 52 weeks + 1 day'}.",
             "Every weekday occurs 52 times; the extra day" + ("s are the first two weekdays" if leap else " is the first weekday") +
             f" of the year: {join([DAYS[(first + i) % 7] for i in range(1 + leap)])}.",
             f"So {DAYS[d]} occurs {c} times."]
        return row(rng, "calendar", difficulty, "integer",
                   f"1 January {y} is a {DAYS[first]}. How many {DAYS[d]}s are there in the year {y}?", c, s)
    if mode == "chain":
        a, b, c = rng.randint(2, 6), rng.randint(10, 300), rng.randint(10, 300)
        t0 = rng.randrange(7)
        net = b - c - a
        s = [f"'{a} days ago it was {DAYS[(t0 - a) % 7]}' means today is {DAYS[t0]}.",
             f"Net move: {b} - {c} = {b - c} days from today. {b - c} mod 7 = {(b - c) % 7}.",
             f"{DAYS[t0]} + {(b - c) % 7} days = {DAYS[(t0 + b - c) % 7]}."]
        return row(rng, "calendar", difficulty, "day",
                   f"{NUM[a].capitalize()} days ago it was {DAYS[(t0 - a) % 7]}. What day of the week was it {c} days before "
                   f"the day that comes {b} days after today?", DAYS[(t0 + b - c) % 7], s)
    h, m = rng.randint(5, 10), rng.choice([0, 15, 30, 45])
    st = h * 60 + m
    if mode == "gain":
        g, r, H = rng.randint(2, 9), rng.choice(["gains", "loses"]), rng.randint(6, 30)
        sg = 1 if r == "gains" else -1
        T = (st + H * 60 + sg * g * H) % 1440
        s = [f"In {H} hours the clock {r} {H} x {g} = {g * H} minutes.",
             f"True time {H} hours after {h:02d}:{m:02d} is {(st + H * 60) % 1440 // 60:02d}:{m:02d}.",
             f"The clock shows {g * H} minutes {'more' if sg > 0 else 'less'}: {T // 60:02d}:{T % 60:02d}."]
        return row(rng, "calendar", difficulty, "time",
                   f"A 24-hour clock is set right at {h:02d}:{m:02d}. It {r} {g} minutes in every true hour. What does it "
                   f"show {H} true hours later?", f"{T // 60:02d}:{T % 60:02d}", s)
    parts = [(rng.choice(["a lecture", "a film", "a train ride", "a match", "a workshop"]), rng.randint(35, 190)) for _ in range(3)]
    brk = rng.randint(5, 45)
    s, T = [f"Start: {h:02d}:{m:02d}."], st
    for i, (p, d) in enumerate(parts):
        T += d
        s.append(f"+ {d} min ({p}) = {T // 60 % 24:02d}:{T % 60:02d}.")
        if i < 2:
            T += brk
            s.append(f"+ {brk} min break = {T // 60 % 24:02d}:{T % 60:02d}.")
    T %= 1440
    return row(rng, "calendar", difficulty, "time",
               f"A day's plan starts at {h:02d}:{m:02d} with " + ", then ".join(f"{p} of {d} minutes" for p, d in parts) +
               f". There is a break of {brk} minutes between consecutive items. When does the last item end?",
               f"{T // 60:02d}:{T % 60:02d}", s)


# ---------------------------------------------------------------- arithmetic
def arith(rng, difficulty=4):
    mode = rng.choice(["markup", "avg", "ratio", "invest", "successive"])
    p = rng.choice(NAMES)
    if mode == "markup":
        c, m, d1, d2 = rng.randint(4, 60) * 100, rng.choice([20, 25, 40, 50, 60, 80]), rng.choice([5, 10, 20]), rng.choice([5, 10, 15])
        mp = Fraction(c * (100 + m), 100)
        s1 = mp * (100 - d1) / 100
        s2 = s1 * (100 - d2) / 100
        s = [f"Marked price = {c} x {100 + m}/100 = {num(mp)}.", f"After {d1}% off: {num(s1)}.", f"After a further {d2}% off: {num(s2)}.",
             f"Profit = {num(s2)} - {c} = {num(s2 - c)}."]
        return row(rng, "arith", difficulty, "decimal",
                   f"{p} buys a cycle for Rs {c}, marks it up by {m}% and then sells it with successive discounts of {d1}% and "
                   f"{d2}%. What is the profit in rupees (use a minus sign for a loss)?", num(s2 - c), s)
    if mode == "avg":
        n, a, b, k = rng.randint(5, 12), rng.randint(20, 60), rng.randint(30, 90), rng.randint(2, 4)
        tot = n * a + k * b
        s = [f"First total = {n} x {a} = {n * a}.", f"New total = {k} x {b} = {k * b}.",
             f"Average = ({n * a} + {k * b}) / {n + k} = {tot}/{n + k} = {num(Fraction(tot, n + k))}."]
        return row(rng, "arith", difficulty, "decimal", f"The average weight of {n} boxes is {a} kg. {NUM[k].capitalize()} more boxes with an "
                   f"average weight of {b} kg are added. What is the average weight of all the boxes in kg?", num(Fraction(tot, n + k)), s)
    if mode == "ratio":
        a, b, c = rng.sample(range(2, 9), 3)
        u = rng.randint(3, 40) * 10
        x, y, z = rng.sample(NAMES, 3)
        need(a > b)
        s = [f"The parts are {a}, {b} and {c}. {x} gets {a} - {b} = {a - b} part{'s' * (a - b > 1)} more than {y}, which is Rs {(a - b) * u}.",
             f"One part = {(a - b) * u} / {a - b} = {u}.", f"Total = ({a} + {b} + {c}) x {u} = {(a + b + c) * u}."]
        return row(rng, "arith", difficulty, "integer", f"{x}, {y} and {z} share some money in the ratio {a} : {b} : {c}. {x} gets Rs "
                   f"{(a - b) * u} more than {y}. How many rupees do they share in total?", (a + b + c) * u, s)
    if mode == "invest":
        P, r1, r2, t = rng.randint(2, 30) * 1000, rng.randint(4, 9), rng.randint(10, 15), rng.randint(2, 5)
        x = rng.randint(1, P // 1000 - 1) * 1000
        I = (x * r1 + (P - x) * r2) * t // 100
        s = [f"Let Rs x be at {r1}%. Interest: x*{r1}*{t}/100 + ({P} - x)*{r2}*{t}/100 = {I}.",
             f"Multiply by 100/{t}: {r1}x + {P * r2} - {r2}x = {I * 100 // t}.",
             f"{r2 - r1}x = {P * r2 - I * 100 // t}, so x = {x}."]
        return row(rng, "arith", difficulty, "integer", f"{p} invests Rs {P} in two parts at simple interest, one at {r1}% and the other at "
                   f"{r2}% per annum. The total interest after {t} years is Rs {I}. How many rupees are invested at {r1}%?", x, s)
    v = rng.randint(4, 40) * 1000
    ch = [rng.choice([-20, -10, 10, 20, 25, 50]) for _ in range(3)]
    s, cur = [f"Start: {v}."], Fraction(v)
    for c in ch:
        cur = cur * (100 + c) / 100
        s.append(f"{c:+d}%: x {num(Fraction(100 + c, 100))} = {num(cur)}.")
    w = [f"{'rises' if c > 0 else 'falls'} by {abs(c)}%" for c in ch]
    return row(rng, "arith", difficulty, "decimal", f"A town has {v} residents. Its population {w[0]} in the first year, {w[1]} in the "
               f"second and {w[2]} in the third. What is the population after three years?", num(cur), s)


FAMILIES = {f.__name__: f for f in (seating, scheduling, blood, direction, coding, series, calendar, arith)}
