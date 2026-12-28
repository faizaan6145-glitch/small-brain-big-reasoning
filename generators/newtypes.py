"""Puzzle types that are NOT among the 8 public families. Used for training."""
from fractions import Fraction
from itertools import combinations, permutations, product
from math import gcd

from .core import NAMES, NUM, ORD, arrange, explain, join, need, num, numbered, row
from .harder import linear_pool


# ---------------------------------------------------------------- order and position
def ranking(rng, d=2):
    p, q = rng.sample(NAMES, 2)
    mode = rng.choice(["total", "other", "between", "swap"])
    a, b = rng.randint(4, 30), rng.randint(4, 30)
    where = rng.choice(["a class ranking", "a queue", "a merit list", "a line of children"])
    end = ("top", "bottom") if where in ("a class ranking", "a merit list") else ("front", "back")
    if mode == "total":
        s = [f"{p} is counted from both ends, so subtract 1.", f"{a} + {b} - 1 = {a + b - 1}."]
        return row(rng, "ranking", d, "integer", f"In {where}, {p} is number {a} from the {end[0]} and number {b} from the {end[1]}. "
                   "How many people are there?", a + b - 1, s)
    if mode == "other":
        n = a + b + rng.randint(0, 9)
        s = [f"Position from the {end[1]} = total - position from the {end[0]} + 1.", f"{n} - {a} + 1 = {n - a + 1}."]
        return row(rng, "ranking", d, "integer", f"There are {n} people in {where}. {p} is number {a} from the {end[0]}. What is "
                   f"{p}'s position from the {end[1]}?", n - a + 1, s)
    if mode == "between":
        k = rng.randint(2, 12)
        n = a + k + b
        s = [f"{p} has position {a}. After {k} people comes {q}, at position {a} + {k} + 1 = {a + k + 1}.",
             f"{q} is number {b} from the {end[1]}, so {b - 1} people come after. Total = {a + k + 1} + {b - 1} = {n}."]
        return row(rng, "ranking", d, "integer", f"In {where}, {p} is number {a} from the {end[0]} and {q} is number {b} from the "
                   f"{end[1]}. {p} is nearer the {end[0]} than {q}, and exactly {k} people are between them. How many people are there?", n, s)
    k = rng.randint(2, 12)
    s = [f"After the swap {p} stands where {q} stood. That place is number {b} from the {end[1]} and number {a + k} from the {end[0]}.",
         f"Total = {a + k} + {b} - 1 = {a + k + b - 1}."]
    return row(rng, "ranking", d, "integer", f"In {where}, {p} is number {a} from the {end[0]} and {q} is number {b} from the {end[1]}. "
               f"They exchange places, and {p} is now number {a + k} from the {end[0]}. How many people are there?", a + k + b - 1, s)


def comparison(rng, d=2):
    n = rng.randint(4, 6)
    who = rng.sample(NAMES, n)
    more, less, most = rng.choice([("taller", "shorter", "tall"), ("older", "younger", "old"), ("faster", "slower", "fast"),
                                   ("heavier", "lighter", "heav")])
    sup = {"tall": ("tallest", "shortest"), "old": ("oldest", "youngest"), "fast": ("fastest", "slowest"),
           "heav": ("heaviest", "lightest")}[most]
    ps = list(zip(who, who[1:]))
    rng.shuffle(ps)
    txt = [f"{a} is {more} than {b}." if rng.random() < .5 else f"{b} is {less} than {a}." for a, b in ps]
    k = rng.randint(1, n)
    s = ["Write every clue the same way: " + ", ".join(f"{a} > {b}" for a, b in ps) + ".", "Chain them: " + " > ".join(who) + ".",
         f"Number {k} from the {sup[0]} is {who[k - 1]}."]
    ask = f"Who is the {sup[0]}?" if k == 1 else f"Who is the {sup[1]}?" if k == n else f"Who is the {ORD[k]} {sup[0]}?"
    return row(rng, "comparison", d, "name", " ".join(txt) + " " + ask, who[k - 1], s)


def floors(rng, d=3):
    n = rng.choice([5, 6, 7])
    who = rng.sample(NAMES, n)
    t, clues, steps = arrange(rng, [who], n, lambda t: linear_pool(t, n, who))
    txt = []
    for kind, a, b, k in clues:
        txt.append({"at": lambda: f"{a} lives on floor {k}.", "off": lambda: f"{b} lives {'just' if k == 1 else NUM[k] + ' floors'} above {a}.",
                    "gap": lambda: f"There {'is' if k == 2 else 'are'} exactly {NUM[k - 1]} floor{'s' * (k > 2)} between {a} and {b}.",
                    "before": lambda: f"{a} lives on a lower floor than {b}.",
                    "notadj": lambda: f"{a} and {b} do not live on neighbouring floors."}[kind]())
    at = sorted(who, key=t.get)
    k = rng.randint(1, n)
    s = explain(steps, "floor") + ["From floor 1 up: " + ", ".join(at) + "."]
    q = (f"A building has {n} floors, numbered 1 (lowest) to {n} (highest). One person lives on each floor: {join(who)}.\n"
         f"{numbered(txt)}\n")
    if rng.random() < .5:
        return row(rng, "floors", d, "name", q + f"Who lives on floor {k}?", at[k - 1], s)
    return row(rng, "floors", d, "integer", q + f"On which floor does {at[k - 1]} live?", k, s)


def boxes(rng, d=3):
    n = rng.choice([5, 6])
    col = rng.sample("red blue green yellow white black pink orange grey".split(), n)
    t, clues, steps = arrange(rng, [col], n, lambda t: linear_pool(t, n, col))
    B = lambda c: f"the {c} box"
    txt = []
    for kind, a, b, k in clues:
        x = {"at": lambda: f"{B(a)} is {'at the bottom' if k == 1 else 'on top' if k == n else 'number ' + str(k) + ' from the bottom'}.",
             "off": lambda: f"{B(a)} is {'directly' if k == 1 else NUM[k] + ' places'} below {B(b)}.",
             "gap": lambda: f"exactly {NUM[k - 1]} box{'es' * (k > 2)} {'are' if k > 2 else 'is'} between {B(a)} and {B(b)}.",
             "before": lambda: f"{B(a)} is somewhere below {B(b)}.", "notadj": lambda: f"{B(a)} does not touch {B(b)}."}[kind]()
        txt.append(x[0].upper() + x[1:])
    at = sorted(col, key=t.get)
    k = rng.randint(1, n)
    s = ["Number the places from the bottom."] + explain(steps, "place", lambda c: c.capitalize()) + ["From the bottom: " + ", ".join(at) + "."]
    end = rng.choice(["bottom", "top"])
    a = at[k - 1] if end == "bottom" else at[-k]
    return row(rng, "boxes", d, "word", f"{NUM[n].capitalize()} boxes are stacked in one pile: {join(col)}.\n{numbered(txt)}\nWhat is the colour "
               f"of the {'' if k == 1 else ORD[k] + ' '}box {'at' if k == 1 else 'from'} the {end}?", a, s)


def logic_grid(rng, d=3):
    n = rng.choice([3, 4])
    who = rng.sample(NAMES, n)
    k1, v1, k2, v2 = rng.choice([("pet", "cat dog parrot rabbit".split(), "drink", "tea coffee milk juice".split()),
                                 ("sport", "cricket hockey tennis chess".split(), "city", "Pune Delhi Kochi Surat".split()),
                                 ("instrument", "sitar flute violin drums".split(), "colour", "red blue green yellow".split())])
    A, B = v1[:n], v2[:n]
    a, b = dict(zip(who, rng.sample(A, n))), dict(zip(who, rng.sample(B, n)))
    pool = []
    for p in who:
        for v in A:
            pool.append((f"{p}'s {k1} is {'' if a[p] == v else 'not '}{v}.", lambda x, y, p=p, v=v, e=a[p] == v: (x[p] == v) == e))
        for v in B:
            pool.append((f"{p}'s {k2} is {'' if b[p] == v else 'not '}{v}.", lambda x, y, p=p, v=v, e=b[p] == v: (y[p] == v) == e))
        pool.append((f"The person whose {k1} is {a[p]} has {b[p]} as {k2}.",
                     lambda x, y, u=a[p], v=b[p]: all((x[q] == u) == (y[q] == v) for q in who)))
        w = rng.choice([v for v in B if v != b[p]])
        pool.append((f"The person whose {k1} is {a[p]} does not have {w} as {k2}.",
                     lambda x, y, u=a[p], v=w: all(not (x[q] == u and y[q] == v) for q in who)))
    rng.shuffle(pool)
    pool.sort(key=lambda c: "not" not in c[0] and "whose" not in c[0])
    worlds = [(dict(zip(who, x)), dict(zip(who, y))) for x in permutations(A) for y in permutations(B)]
    clues, left = [], worlds
    for c in pool:
        nl = [w for w in left if c[1](*w)]
        if len(nl) < len(left):
            clues.append(c)
            left = nl
        if len(left) == 1:
            break
    for c in list(clues):
        rest = [x for x in clues if x is not c]
        if sum(all(z[1](*w) for z in rest) for w in worlds) == 1:
            clues = rest
    # solution: what stays possible for each person after each clue
    s, left, known = [], worlds, set()
    for i, c in enumerate(clues, 1):
        left = [w for w in left if c[1](*w)]
        new = []
        for p in who:
            for nm, idx in ((k1, 0), (k2, 1)):
                vals = {w[idx][p] for w in left}
                if len(vals) == 1 and (p, nm) not in known:
                    known.add((p, nm))
                    new.append(f"{p}'s {nm} is {vals.pop()}")
        opts = "" if new else "; nothing is certain yet"
        s.append(f"- Clue {i}: {c[0][:-1]}{opts}." + (f" With the clues so far, {join(new)}." if new else ""))
    s.append("Result: " + "; ".join(f"{p}: {a[p]}, {b[p]}" for p in who) + ".")
    p = rng.choice(who)
    q = (f"{NUM[n].capitalize()} friends, {join(who)}, each have a different {k1} ({join(A)}) and a different {k2} ({join(B)}).\n"
         f"{numbered([c[0] for c in clues])}\n")
    r = rng.random()
    if r < .4:
        return row(rng, "logic_grid", d, "word", q + f"What is {p}'s {k1}?", a[p], s)
    if r < .7:
        return row(rng, "logic_grid", d, "word", q + f"What is {p}'s {k2}?", b[p], s)
    return row(rng, "logic_grid", d, "name", q + f"Whose {k2} is {b[p]}?", p, s)


# ---------------------------------------------------------------- pure logic
def syllogism(rng, d=2):
    X = rng.sample("poets singers farmers pilots drivers doctors painters runners writers bakers sailors lawyers".split(), 3)
    A, B, C = X
    forms = {"all": lambda s, p, w: all(p in m for m in w if s in m), "no": lambda s, p, w: all(p not in m for m in w if s in m),
             "some": lambda s, p, w: any(p in m for m in w if s in m), "somenot": lambda s, p, w: any(p not in m for m in w if s in m)}
    say = {"all": "All {} are {}.", "no": "No {} are {}.", "some": "Some {} are {}.", "somenot": "Some {} are not {}."}
    regions = [frozenset(c) for r in range(4) for c in combinations(X, r)]
    worlds = [w for m in range(1, 256) for w in [[regions[i] for i in range(8) if m >> i & 1]] if all(any(x in r for r in w) for x in X)]
    f1, f2 = rng.choice(["all", "no", "some", "all"]), rng.choice(["all", "no", "some", "all"])
    p1 = (f1, *rng.choice([(A, B), (B, A)]))
    p2 = (f2, *rng.choice([(B, C), (C, B)]))
    left = [w for w in worlds if forms[f1](*p1[1:], w) and forms[f2](*p2[1:], w)]
    c = (rng.choice(["all", "no", "some", "somenot"]), *rng.choice([(A, C), (C, A)]))
    vals = {forms[c[0]](*c[1:], w) for w in left}
    ans = "uncertain" if len(vals) == 2 else "true" if vals == {True} else "false"
    if ans == "uncertain":
        need(rng.random() < .35)
    T = lambda f: say[f[0]].format(f[1], f[2])
    s = [f"Middle group: {B}. The statements link {A} to {B} and {C} to {B}."]

    def show(w):
        return "; ".join("someone who is " + (" and ".join(x[:-1] for x in X if x in r) + " only" if r else "none of these") for r in w if r)
    if ans == "uncertain":
        yes = min((w for w in left if forms[c[0]](*c[1:], w)), key=len)
        no = min((w for w in left if not forms[c[0]](*c[1:], w)), key=len)
        s += [f"Possible case 1: {show(yes)}. Both statements hold and the claim is true.",
              f"Possible case 2: {show(no)}. Both statements hold and the claim is false.", "Both cases are allowed, so the claim is uncertain."]
    else:
        facts = [f for f in ("all", "no", "some", "somenot") for f in [(f, A, C), (f, C, A)] if all(forms[f[0]](*f[1:], w) for w in left)]
        s += ["In every possible case these must hold: " + " ".join(T(f) for f in facts), f"So the claim '{T(c)}' is {ans}."]
    return row(rng, "syllogism", d, "word", f"Assume these statements are true, and that each group has at least one member. {T(p1)} {T(p2)} "
               f"Claim: {T(c)} Is the claim true, false or uncertain?", ans, s,
               "Answer with just one word: true, false or uncertain.")


def truth_tellers(rng, d=3):
    n = rng.choice([2, 3, 3])
    who = rng.sample(NAMES, n)
    stm = []
    for p in who:
        q, r = rng.choice([x for x in who if x != p]), rng.choice(who)
        i, j = who.index(q), who.index(r)
        me = who.index(p)
        opts = [(f"{q} is a knight", lambda w, i=i: w[i]), (f"{q} is a knave", lambda w, i=i: not w[i]),
                (f"{q} and I are of the same kind", lambda w, i=i, me=me: w[i] == w[me]),
                (f"{q} and I are of different kinds", lambda w, i=i, me=me: w[i] != w[me]),
                ("at least one of us is a knave", lambda w: not all(w))]
        for k in range(n):
            opts.append((f"exactly {NUM[k + 1]} of us {'is a knight' if k == 0 else 'are knights'}", lambda w, k=k: sum(w) == k + 1))
        stm.append(rng.choice(opts))
    worlds = list(product([True, False], repeat=n))
    ok = [w for w in worlds if all(w[i] == stm[i][1](w) for i in range(n))]
    need(len(ok) == 1)
    w0 = ok[0]
    K = lambda b: "knight" if b else "knave"
    s = ["Test every combination. A knight's statement must be true and a knave's must be false."]
    for w in worlds:
        head = ", ".join(f"{p} {K(b)}" for p, b in zip(who, w))
        bad = next((i for i in range(n) if w[i] != stm[i][1](w)), None)
        s.append(f"- {head}: " + ("every statement fits." if bad is None else
                 f"{who[bad]}'s statement is {str(stm[bad][1](w)).lower()}, but {who[bad]} is a {K(w[bad])}. Impossible."))
    q = ("On an island, knights always tell the truth and knaves always lie. " + " ".join(f'{p} says: "{t[0][0].upper() + t[0][1:]}."' for p, t in zip(who, stm)))
    if rng.random() < .5 or sum(w0) != 1:
        k = rng.randrange(n)
        return row(rng, "truth_tellers", d, "word", q + f" What is {who[k]}?", K(w0[k]), s, "Answer with just one word: knight or knave.")
    return row(rng, "truth_tellers", d, "name", q + " Exactly one of them is a knight. Who is it?", who[w0.index(True)], s) \
        if len([w for w in ok if sum(w) == 1]) == 1 else need(False)


def inequality(rng, d=2):
    n = rng.randint(5, 6)
    L = rng.sample("ABDEHKLMNPRST", n)
    ops = [rng.choice([">", ">=", "=", ">", ">="]) if rng.random() < .75 else rng.choice(["<", "<="]) for _ in range(n - 1)]
    i, j = sorted(rng.sample(range(n), 2))
    need(j - i >= 2)
    seg = ops[i:j]
    up, dn = any(o in (">", ">=") for o in seg), any(o in ("<", "<=") for o in seg)
    x, y = L[i], L[j]
    chain = L[i] + "".join(f" {o} {l}" for o, l in zip(seg, L[i + 1:j + 1]))
    if up and dn:
        rel, why = "none", "The signs point both ways, so the two cannot be compared."
    elif not up and not dn:
        rel, why = "=", "All signs are '='."
    else:
        strict = ">" in seg or "<" in seg
        rel = (">" if up else "<") + ("" if strict else "=")
        why = "All signs point the same way" + (" and at least one is strict." if strict else ", but none is strict.")
    c = rng.choice([">", "<", ">=", "<=", "="])
    good = {">": {">"}, ">=": {">", ">=", "="}, "<": {"<"}, "<=": {"<", "<=", "="}, "=": {"="}}[c]
    ans = "yes" if rel in good else "no"
    if ans == "no":
        need(rng.random() < .6)
    s = [f"Part of the chain from {x} to {y}: {chain}.", why, f"So the definite relation is: " + ("none." if rel == "none" else f"{x} {rel} {y}."),
         f"'{x} {c} {y}' {'must' if ans == 'yes' else 'need not'} be true."]
    return row(rng, "inequality", d, "word", f"Given: {L[0]}" + "".join(f" {o} {l}" for o, l in zip(ops, L[1:])) +
               f". Does it definitely follow that {x} {c} {y}?", ans, s, "Answer with just one word: yes or no.")


def conditionals(rng, d=2):
    n = rng.randint(4, 6)
    E = rng.sample(["the bell rings", "the gate opens", "the lamp glows", "the fan spins", "the alarm sounds", "the door locks",
                    "the pump starts", "the screen lights up"], n)
    neg = {"the bell rings": "the bell does not ring", "the gate opens": "the gate does not open", "the lamp glows": "the lamp does not glow",
           "the fan spins": "the fan does not spin", "the alarm sounds": "the alarm does not sound", "the door locks": "the door does not lock",
           "the pump starts": "the pump does not start", "the screen lights up": "the screen does not light up"}
    rules = list(zip(E, E[1:]))
    i, k = rng.randrange(n), rng.randrange(n)
    need(i != k)
    pos = rng.random() < .5
    if pos:
        ans = "yes" if k > i else "uncertain"
    else:
        ans = "no" if k < i else "uncertain"
    cap = lambda s: s[0].upper() + s[1:]
    sh = rules[:]
    rng.shuffle(sh)
    fact = E[i] if pos else neg[E[i]]
    s = [f"Fact: {fact}."]
    if pos:
        s += [f"If {a}, {b}. So {b}." for a, b in rules[i:]]
        s.append(f"'{cap(E[k])}' " + ("is reached, so yes." if k > i else "comes earlier in the chain. A rule cannot be used backwards from its result, so this is uncertain."))
    else:
        s += [f"If {a}, {b}. But {neg[b]}, so {neg[a]}." for a, b in reversed(rules[:i])]
        s.append(f"'{cap(E[k])}' " + ("is ruled out, so no." if k < i else "comes later in the chain. It could still happen for another reason, so this is uncertain."))
    return row(rng, "conditionals", d, "word", "These rules always hold. " + " ".join(f"If {a}, then {b}." for a, b in sh) +
               f" Today, {fact}. Is it true that {E[k]} today?", ans, s, "Answer with just one word: yes, no or uncertain.")


# ---------------------------------------------------------------- numbers
def ages(rng, d=2):
    p, q = rng.sample(NAMES, 2)
    m, y, t = rng.randint(2, 6), rng.randint(3, 20), rng.randint(2, 15)
    mode = rng.choice(["ratio", "sum", "past"])
    if mode == "ratio":
        x, z = m * y + t, y + t
        g = gcd(x, z)
        need(g > 1)
        a, b = x // g, z // g
        need(a - m * b != 0)
        s = [f"Let {q} be y now, so {p} is {m}y.", f"After {t} years: {b}({m}y + {t}) = {a}(y + {t}).",
             f"{b * m}y + {b * t} = {a}y + {a * t}, so {b * m - a}y = {a * t - b * t} and y = {y}.", f"{p} is {m} x {y} = {m * y}."]
        return row(rng, "ages", d, "integer", f"{p} is {m} times as old as {q}. In {t} years their ages will be in the ratio {a} : {b}. "
                   f"How old is {p} now?", m * y, s)
    if mode == "sum":
        s = [f"In {t} years both gain {t}, so the present sum is {m * y + y + 2 * t} - {2 * t} = {m * y + y}.",
             f"{p} = {m} parts, {q} = 1 part: {m + 1} parts = {m * y + y}, one part = {y}.", f"{q} is {y}."]
        return row(rng, "ages", d, "integer", f"{p} is {m} times as old as {q}. In {t} years the sum of their ages will be {m * y + y + 2 * t}. "
                   f"How old is {q} now?", y, s)
    now_q, now_p = y + t, m * y + t
    s = [f"{t} years ago let {q} be y, so {p} was {m}y.", f"The difference never changes: {m}y - y = {now_p - now_q}, so {m - 1}y = {now_p - now_q} and y = {y}.",
         f"{q} is now {y} + {t} = {now_q}."]
    return row(rng, "ages", d, "integer", f"{p} is {now_p - now_q} years older than {q}. {t} years ago {p} was {m} times as old as {q}. How old is {q} now?", now_q, s)


def sets(rng, d=2):
    a, b, both, no = rng.randint(5, 40), rng.randint(5, 40), rng.randint(2, 25), rng.randint(0, 15)
    x, y = rng.sample(["tea", "coffee", "cricket", "chess", "music", "painting", "Hindi", "Tamil"], 2)
    N, A, B = a + b + both + no, a + both, b + both
    mode = rng.choice(["both", "neither", "only", "three"])
    if mode == "three":
        z = "dance"
        o = [rng.randint(2, 20) for _ in range(3)]
        p = [rng.randint(1, 10) for _ in range(3)]  # exactly two: xy, yz, xz
        t = rng.randint(1, 8)
        S = [o[0] + p[0] + p[2] + t, o[1] + p[0] + p[1] + t, o[2] + p[1] + p[2] + t]
        P = [v + t for v in p]
        tot = sum(o) + sum(p) + t
        s = ["At least one = singles - pairs + all three.", f"{S[0]} + {S[1]} + {S[2]} = {sum(S)}. Pairs: {P[0]} + {P[1]} + {P[2]} = {sum(P)}.",
             f"{sum(S)} - {sum(P)} + {t} = {tot}."]
        return row(rng, "sets", d + 1, "integer", f"In a club, {S[0]} members like {x}, {S[1]} like {y} and {S[2]} like {z}. {P[0]} like both {x} and {y}, "
                   f"{P[1]} like both {y} and {z}, and {P[2]} like both {x} and {z}. {t} like all three. How many members like at least one of them?", tot, s)
    base = f"In a group of {N} people, {A} like {x} and {B} like {y}. "
    if mode == "both":
        s = [f"At least one: {N} - {no} = {N - no}.", f"Both = {A} + {B} - {N - no} = {both}."]
        return row(rng, "sets", d, "integer", base + f"{no} like neither. How many like both?", both, s)
    if mode == "neither":
        s = [f"At least one = {A} + {B} - {both} = {N - no}.", f"Neither = {N} - {N - no} = {no}."]
        return row(rng, "sets", d, "integer", base + f"{both} like both. How many like neither?", no, s)
    s = [f"Only {x} = {A} - {both} = {a}.", f"Only {y} = {B} - {both} = {b}.", f"Exactly one = {a} + {b} = {a + b}."]
    return row(rng, "sets", d, "integer", base + f"{both} like both. How many like exactly one of the two?", a + b, s)


def symbol_maths(rng, d=2):
    if rng.random() < .5:
        real = rng.sample("+-*", 3)
        names = rng.sample(["@", "#", "$", "&", "%"], 3)
        words = {"+": "plus", "-": "minus", "*": "times"}
        v = [rng.randint(2, 15) for _ in range(4)]
        ops = [rng.choice(range(3)) for _ in range(3)]
        need(any(real[o] == "*" for o in ops))
        need(sum(real[o] == "*" for o in ops) < 3)
        shown = f"{v[0]}" + "".join(f" {names[o]} {x}" for o, x in zip(ops, v[1:]))
        e = f"{v[0]}" + "".join(f" {real[o]} {x}" for o, x in zip(ops, v[1:]))
        parts, cur = [], [v[0]]
        sg = "+"
        for o, x in zip(ops, v[1:]):
            if real[o] == "*":
                cur.append(x)
            else:
                parts.append((sg, cur))
                sg, cur = real[o], [x]
        parts.append((sg, cur))
        val, line, red = 0, [], ""
        for sg, c in parts:
            z = 1
            for x in c:
                z *= x
            if len(c) > 1:
                line.append(" x ".join(map(str, c)) + f" = {z}")
            red += (f" {sg} " if red else "") + str(z)
            val += z if sg == "+" else -z
        s = [f"Replace the symbols: {e.replace('*', 'x')}.", "Multiply first: " + ", ".join(line) + ".", f"{red} = {val}."]
        return row(rng, "symbol_maths", d, "integer", "In a puzzle, " + ", ".join(f"'{n}' means {words[r]}" for n, r in zip(names, real)) +
                   f". Using the usual order of operations, what is {shown}?", val, s)
    p, q, c = rng.randint(1, 4), rng.randint(1, 4), rng.randint(-5, 5)
    f = lambda a, b: p * a + q * b + c
    a, b, e = rng.randint(1, 9), rng.randint(1, 9), rng.randint(1, 9)
    tail = f" {'+' if c >= 0 else '-'} {abs(c)}" if c else ""
    i = f(a, b)
    s = [f"Inside: {a} ~ {b} = {p} x {a} + {q} x {b}{tail} = {i}.", f"Then {i} ~ {e} = {p} x {i} + {q} x {e}{tail} = {f(i, e)}."]
    s = [x.replace("+ -", "- ") for x in s]
    return row(rng, "symbol_maths", d, "integer", f"A new operation is defined by x ~ y = {p}x + {q}y{tail}. Find ({a} ~ {b}) ~ {e}.", f(i, e), s)


RULES = [("the square", lambda x: x * x, "{x}^2"), ("the square plus 1", lambda x: x * x + 1, "{x}^2 + 1"),
         ("the cube", lambda x: x ** 3, "{x}^3"), ("the square plus the number", lambda x: x * x + x, "{x}^2 + {x}"),
         ("twice the number plus 3", lambda x: 2 * x + 3, "2 x {x} + 3"), ("three times the number minus 1", lambda x: 3 * x - 1, "3 x {x} - 1"),
         ("five times the number", lambda x: 5 * x, "5 x {x}"), ("the cube minus the number", lambda x: x ** 3 - x, "{x}^3 - {x}"),
         ("the square minus 2", lambda x: x * x - 2, "{x}^2 - 2")]


def analogy(rng, d=2):
    nm, f, sh = rng.choice(RULES)
    a, b, c = rng.sample(range(3, 13), 3)
    fits = [r for r in RULES if r[1](a) == f(a) and r[1](b) == f(b)]
    need(len(fits) == 1)
    s = [f"Rule: the second number is {nm} of the first." if "number" not in nm else f"Rule: the second number is {nm} (using the first number).",
         ", ".join(f"{sh.format(x=x)} = {f(x)}" for x in (a, b)) + ". Both fit.", f"{sh.format(x=c)} = {f(c)}."]
    return row(rng, "analogy", d, "integer", f"{a} is to {f(a)} and {b} is to {f(b)} in the same way as {c} is to which number?", f(c), s)


def odd_one_out(rng, d=2):
    prime = lambda n: n > 1 and all(n % i for i in range(2, int(n ** .5) + 1))
    K = [("a prime number", prime), ("a perfect square", lambda n: int(n ** .5 + .5) ** 2 == n), ("a multiple of 7", lambda n: n % 7 == 0),
         ("a perfect cube", lambda n: round(n ** (1 / 3)) ** 3 == n), ("a multiple of 11", lambda n: n % 11 == 0),
         ("a number whose digits add up to 9", lambda n: sum(map(int, str(n))) == 9)]
    nm, f = rng.choice(K)
    yes, no = [n for n in range(2, 400) if f(n)], [n for n in range(10, 200) if not f(n)]
    need(len(yes) >= 5)
    xs = rng.sample(yes[:30], min(4, len(yes)))
    odd = rng.choice(no)
    al = xs + [odd]
    # no other listed property may single out a different number, and parity must not either
    for g in [x[1] for x in K] + [lambda n: n % 2 == 0, lambda n: n % 3 == 0, lambda n: n % 5 == 0, lambda n: n < 10, lambda n: n > 99]:
        v = [bool(g(x)) for x in al]
        for z in (True, False):
            if v.count(z) == 1:
                need(al[v.index(z)] == odd)
    rng.shuffle(al)
    s = [f"Look for a shared property: each number except one is {nm}."] + [f"{x}: {'yes' if f(x) else 'no'}." for x in al] + [f"{odd} is the odd one."]
    return row(rng, "odd_one_out", d, "integer", "Four of these five numbers share a property and one does not: " + ", ".join(map(str, al)) +
               ". Which number does not belong?", odd, s)


def number_grid(rng, d=2):
    R = [("first x second", lambda a, b: a * b, "{a} x {b}"), ("first + second", lambda a, b: a + b, "{a} + {b}"),
         ("first squared + second", lambda a, b: a * a + b, "{a}^2 + {b}"), ("(first + second) x 2", lambda a, b: 2 * (a + b), "({a} + {b}) x 2"),
         ("first x second - first", lambda a, b: a * b - a, "{a} x {b} - {a}"), ("first x second + 1", lambda a, b: a * b + 1, "{a} x {b} + 1"),
         ("first squared - second", lambda a, b: a * a - b, "{a}^2 - {b}"), ("3 x first + second", lambda a, b: 3 * a + b, "3 x {a} + {b}")]
    nm, f, sh = rng.choice(R)
    p = [(rng.randint(3, 12), rng.randint(2, 9)) for _ in range(3)]
    need(len({x for x, _ in p}) == 3)
    need(sum(all(r[1](*x) == f(*x) for x in p[:2]) for r in R) == 1)
    s = [f"Try: third = {nm}."] + [f"Row {i}: {sh.format(a=a, b=b)} = {f(a, b)}. Fits." for i, (a, b) in enumerate(p[:2], 1)]
    s.append(f"Row 3: {sh.format(a=p[2][0], b=p[2][1])} = {f(*p[2])}.")
    g = [f"{a}, {b}, {f(a, b)}" for a, b in p[:2]] + [f"{p[2][0]}, {p[2][1]}, ?"]
    return row(rng, "number_grid", d, "integer", "In each row, the third number is made from the first two by the same rule.\nRow 1: " +
               "\nRow 2: ".join(g[:2]) + f"\nRow 3: {g[2]}\nWhat replaces the question mark?", f(*p[2]), s)


def work(rng, d=2):
    a, b, c = rng.sample([4, 5, 6, 8, 10, 12, 15, 18, 20, 24, 30, 36], 3)
    p, q = rng.sample(NAMES, 2)
    if rng.random() < .5:
        r = Fraction(1, a) + Fraction(1, b) - Fraction(1, c)
        need(r > 0)
        s = [f"Rate in: 1/{a} + 1/{b} = {Fraction(1, a) + Fraction(1, b)}. Rate out: 1/{c}.", f"Net rate = {r} of the tank per hour.", f"Time = 1 / ({r}) = {num(1 / r)} hours."]
        return row(rng, "work", d, "decimal", f"Two pipes fill a tank in {a} hours and {b} hours. A drain empties the full tank in {c} hours. "
                   "All three are opened together on an empty tank. In how many hours is it full?", num(1 / r), s)
    t = rng.randint(1, min(a, b) - 1)
    r = Fraction(1, a) + Fraction(1, b)
    left = 1 - t * r
    need(left > 0)
    s = [f"Together they do 1/{a} + 1/{b} = {r} of the job per day.", f"In {t} day{'s' * (t > 1)}: {t} x {r} = {t * r}. Left: {left}.",
         f"{q} alone does 1/{b} per day: {left} x {b} = {num(left * b)} days."]
    return row(rng, "work", d, "decimal", f"{p} can finish a job in {a} days and {q} in {b} days. They work together for {t} day{'s' * (t > 1)}, "
               f"then {p} leaves. How many more days does {q} need to finish?", num(left * b), s)


def trains(rng, d=2):
    v, w = rng.choice([36, 54, 72, 90, 108]), rng.choice([18, 36, 54, 72])
    L, M = rng.randint(10, 30) * 10, rng.randint(10, 40) * 10
    mode = rng.choice(["platform", "opp", "same", "chase"])
    ms = lambda k: k * 5 // 18
    if mode == "platform":
        s = [f"Speed = {v} x 5/18 = {ms(v)} m/s.", f"Distance = {L} + {M} = {L + M} m.", f"Time = {L + M} / {ms(v)} = {num(Fraction(L + M, ms(v)))} s."]
        return row(rng, "trains", d, "decimal", f"A train {L} m long runs at {v} km/h. How many seconds does it take to pass completely over a bridge {M} m long?",
                   num(Fraction(L + M, ms(v))), s)
    if mode == "chase":
        h = rng.randint(1, 4)
        need(v > w)
        s = [f"Head start = {w} x {h} = {w * h} km.", f"The gap closes at {v} - {w} = {v - w} km/h.", f"Time = {w * h} / {v - w} = {num(Fraction(w * h, v - w))} hours."]
        return row(rng, "trains", d, "decimal", f"A bus leaves a town at {w} km/h. A car leaves the same place {h} hour{'s' * (h > 1)} later at {v} km/h on the same road. "
                   "How many hours after the car starts does it catch the bus?", num(Fraction(w * h, v - w)), s)
    r = v + w if mode == "opp" else v - w
    need(r > 0)
    s = [f"Relative speed = {v} {'+' if mode == 'opp' else '-'} {w} = {r} km/h = {ms(r)} m/s.", f"Distance = {L} + {M} = {L + M} m.",
         f"Time = {L + M} / {ms(r)} = {num(Fraction(L + M, ms(r)))} s."]
    return row(rng, "trains", d, "decimal", f"Two trains, {L} m and {M} m long, run at {v} km/h and {w} km/h on parallel tracks in "
               f"{'opposite directions' if mode == 'opp' else 'the same direction'}. How many seconds does {'it take them' if mode == 'opp' else 'the faster train take'} to pass "
               f"{'each other' if mode == 'opp' else 'the slower one'} completely?", num(Fraction(L + M, ms(r))), s)


def two_digit(rng, d=2):
    a, b = rng.sample(range(1, 10), 2)
    n, m = 10 * a + b, 10 * b + a
    s = [f"Let the digits be t and u. t + u = {a + b}.", f"Reversing changes the number by 9 x (t - u) = {n - m}, so t - u = {(n - m) // 9}.",
         f"t = ({a + b} {(n - m) // 9:+d}) / 2 = {a}, u = {b}. The number is {n}."]
    return row(rng, "two_digit", d, "integer", f"The digits of a two-digit number add up to {a + b}. When the digits are reversed, the number becomes "
               f"{abs(n - m)} {'smaller' if n > m else 'larger'}. What is the original number?", n, s)


def heads_legs(rng, d=2):
    x, y, a, b, u = rng.choice([("hens", "goats", 2, 4, "legs"), ("bicycles", "cars", 2, 4, "wheels"), ("tricycles", "cars", 3, 4, "wheels"),
                                ("spiders", "beetles", 8, 6, "legs"), ("2-rupee coins", "5-rupee coins", 2, 5, "rupees")])
    p, q = rng.randint(3, 40), rng.randint(3, 40)
    n, t = p + q, a * p + b * q
    ask = rng.choice([0, 1])
    s = [f"If all {n} were {x}: {n} x {a} = {n * a} {u}.", f"The real total is {t}, a difference of {abs(t - n * a)}.",
         f"Each of the {y} changes the total by {abs(b - a)}: {abs(t - n * a)} / {abs(b - a)} = {q} {y}.", f"{x.capitalize()}: {n} - {q} = {p}."]
    return row(rng, "heads_legs", d, "integer", f"There are {n} {x} and {y} altogether, with {t} {u} in total. (Each of the {x} counts {a} and each of the {y} counts {b}.) "
               f"How many {[x, y][ask]} are there?", [p, q][ask], s)


# ---------------------------------------------------------------- objects and words
def dice(rng, d=2):
    f = rng.sample(range(1, 7), 6)
    opp = {f[0]: f[1], f[1]: f[0], f[2]: f[3], f[3]: f[2], f[4]: f[5], f[5]: f[4]}
    x = f[0]
    around = [f[2], f[3], f[4], f[5]]
    v1 = [x, f[2], f[4]]
    v2 = [x, f[3], f[5]]
    rng.shuffle(v1), rng.shuffle(v2)
    s = [f"{x} appears in both views.", f"Next to {x} are {join(sorted(map(str, around)))}.", f"The only number left is {opp[x]}, so it is opposite {x}."]
    return row(rng, "dice", d, "integer", f"A die has the numbers 1 to 6 on its faces, not in the usual arrangement. In one view the three visible faces show {join(map(str, v1))}. "
               f"In another view they show {join(map(str, v2))}. Which number is opposite {x}?", opp[x], s)


def painted_cube(rng, d=2):
    n = rng.randint(3, 10)
    k = rng.randint(0, 3)
    v = [(n - 2) ** 3, 6 * (n - 2) ** 2, 12 * (n - 2), 8][k]
    s = [f"Each edge is cut into {n} parts, giving {n}^3 = {n ** 3} small cubes.",
         [f"No paint: the inner block, ({n} - 2)^3 = {v}.", f"One face: the middle of each of the 6 faces, 6 x ({n} - 2)^2 = {v}.",
          f"Two faces: along the 12 edges without corners, 12 x ({n} - 2) = {v}.", "Three faces: the 8 corners."][k]]
    return row(rng, "painted_cube", d, "integer", f"A wooden cube is painted on all its faces and then cut into {n ** 3} equal small cubes. How many small cubes have paint on "
               f"{['no face', 'exactly one face', 'exactly two faces', 'exactly three faces'][k]}?", v, s)


W = ("TRIANGLE COMPUTER DAUGHTER MOUNTAIN HOSPITAL ELEPHANT NOTEBOOK UMBRELLA KEYBOARD CALENDAR DINOSAUR FOOTBALL HARMONY JOURNEY KITCHEN LIBRARY PICTURE "
     "RAINBOW STATION THUNDER VILLAGE WEATHER BLANKET CHAPTER DIAMOND").split()


def letters(rng, d=2):
    w = rng.choice(W)
    mode = rng.choice(["fixed", "vowels", "kth", "pairs"])
    if mode == "fixed":
        o = "".join(sorted(w))
        n = sum(a == b for a, b in zip(w, o))
        s = [f"Word: {' '.join(w)}.", f"Sorted: {' '.join(o)}.", "Compare place by place: " + ", ".join(f"{a}/{b}{' same' * (a == b)}" for a, b in zip(w, o)) + ".", f"Same in {n} places."]
        return row(rng, "letters", d, "integer", f"The letters of the word {w} are put in alphabetical order. How many letters stay in the same place?", n, s)
    if mode == "vowels":
        o = "".join(chr(ord(c) + (1 if c in "AEIOU" else -1)) for c in w)
        s = ["Vowels go one letter forward, consonants one letter back.", ", ".join(f"{a}->{b}" for a, b in zip(w, o)) + ".", f"New word: {o}."]
        return row(rng, "letters", d, "sequence", f"In the word {w}, each vowel is replaced by the next letter of the alphabet and each consonant by the previous letter. What is the result?", o, s)
    if mode == "kth":
        r = w[::-1]
        k = rng.randint(2, len(w) - 1)
        s = [f"Backwards: {' '.join(r)}.", ", ".join(f"{i}={c}" for i, c in enumerate(r, 1)) + ".", f"Number {k} is {r[k - 1]}."]
        return row(rng, "letters", d, "word", f"The word {w} is written backwards. Which letter is now {ORD[k]} from the left?", r[k - 1], s, "Answer with just the letter.")
    P = lambda c: ord(c) - 64
    hits = [(i, j) for i, j in combinations(range(len(w)), 2) if P(w[j]) - P(w[i]) == j - i]
    s = ["Positions in the alphabet: " + ", ".join(f"{c}={P(c)}" for c in w) + ".",
         "A pair counts when the alphabet gap equals the gap in the word, in the forward direction.",
         ("Pairs: " + ", ".join(f"{w[i]}-{w[j]} (gap {j - i})" for i, j in hits) if hits else "No pair fits") + ".", f"Total: {len(hits)}."]
    return row(rng, "letters", d + 1, "integer", f"In the word {w}, how many pairs of letters have exactly as many letters between them in the word as in the alphabet, with the earlier "
               "letter of the alphabet coming first in the word?", len(hits), s)


def machine(rng, d=2):
    xs = rng.sample(range(10, 99), rng.randint(5, 6))
    cur, st = xs[:], []
    for i in range(len(xs)):
        j = cur.index(min(cur[i:]))
        if j != i:
            cur[i], cur[j] = cur[j], cur[i]
            st.append(cur[:])
    need(len(st) >= 3)
    k = rng.randint(2, len(st) - 1)
    pos = rng.randint(1, len(xs))
    s = [f"Input: {' '.join(map(str, xs))}."] + [f"Step {i}: {' '.join(map(str, t))}." for i, t in enumerate(st[:k], 1)] + [f"Number {pos} from the left after step {k} is {st[k - 1][pos - 1]}."]
    return row(rng, "machine", d, "integer", f"A machine sorts numbers in increasing order. In each step it finds the first place from the left that holds the wrong number and swaps that number with the one that "
               f"belongs there. Places that are already right are skipped without using a step. Input: {' '.join(map(str, xs))}. Which number is {ORD[pos]} from the left after step {k}?", st[k - 1][pos - 1], s)


def handshakes(rng, d=2):
    n = rng.randint(5, 25)
    if rng.random() < .5:
        t = n * (n - 1) // 2
        s = ["Each pair shakes hands once: n(n - 1)/2.", f"n(n - 1) = {2 * t}, and {n} x {n - 1} = {2 * t}, so n = {n}."]
        return row(rng, "handshakes", d, "integer", f"At a meeting everyone shook hands with everyone else exactly once, making {t} handshakes. How many people were there?", n, s)
    c = rng.randint(3, 10)
    t = 2 * c * (c - 1)
    s = [f"There are {2 * c} people, so {2 * c} x {2 * c - 1} / 2 = {c * (2 * c - 1)} pairs.", f"Remove the {c} couples: {c * (2 * c - 1)} - {c} = {t}."]
    return row(rng, "handshakes", d, "integer", f"{c} married couples meet. Each person shakes hands once with everyone except their own spouse. How many handshakes are there?", t, s)


FAMILIES = {f.__name__: f for f in (ranking, comparison, floors, boxes, logic_grid, syllogism, truth_tellers, inequality, conditionals, ages, sets, symbol_maths, analogy, odd_one_out,
                                    number_grid, work, trains, two_digit, heads_legs, dice, painted_cube, letters, machine, handshakes)}
