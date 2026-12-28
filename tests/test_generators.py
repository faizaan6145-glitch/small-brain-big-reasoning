"""Recompute answers a second way, from the question text where practical."""
import json
import math
import random
import re
import sys
from datetime import date, timedelta
from itertools import permutations
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parents[1]))
from evaluate import extract_answer, normalize_answer  # noqa: E402
from generators import harder, heldout, newtypes  # noqa: E402
from generators.core import NUM, ORD, holds, make, propagate  # noqa: E402

ALL = {**harder.FAMILIES, **newtypes.FAMILIES}


def many(f, n=40, seed=5):
    rng = random.Random(seed)
    return [make(f, rng) for _ in range(n)]


def ints(t):
    return [int(x) for x in re.findall(r"-?\d+", t)]


def test_format_and_length():
    for f in {**ALL, **heldout.FAMILIES}.values():
        for r in many(f):
            assert normalize_answer(r["answer"], r["answer_type"]), r
            assert extract_answer(r["solution"]) == r["answer"]
            assert len(r["solution"]) < 2600


def test_engine_solutions_are_unique():
    rng = random.Random(1)
    from generators.core import arrange
    for _ in range(12):
        n, who = 6, list("abcdef")
        t, clues, _ = make(lambda g: arrange(g, [who], n, lambda t: harder.linear_pool(t, n, who)), rng)
        sols = [p for p in permutations(range(1, n + 1)) if all(holds(c, dict(zip(who, p)), n) for c in clues)]
        assert sols == [tuple(t[x] for x in who)]


def test_floors_from_text():
    for r in many(newtypes.floors, 15):
        q = r["question"]
        who = re.search(r"each floor: (.*)\.\n", q)[1].replace(" and ", ", ").split(", ")
        n, cl = len(who), []
        for l in re.findall(r"^\d+\. (.*)\.$", q, re.M):
            ns = [w for w in re.findall(r"[A-Z][a-z]+", l) if w in who]
            k = next((NUM.index(w) for w in l.split() if w in NUM), 0)
            if "on floor" in l:
                cl.append(lambda p, a=ns[0], v=ints(l)[0]: p[a] == v)
            elif "exactly" in l:
                cl.append(lambda p, a=ns, k=k: abs(p[a[0]] - p[a[1]]) == k + 1)
            elif "lower" in l:
                cl.append(lambda p, a=ns: p[a[0]] < p[a[1]])
            elif "neighbouring" in l:
                cl.append(lambda p, a=ns: abs(p[a[0]] - p[a[1]]) != 1)
            else:
                cl.append(lambda p, a=ns, k=1 if "just above" in l else k: p[a[0]] - p[a[1]] == k)
        sols = [dict(zip(who, p)) for p in permutations(range(1, n + 1)) if all(c(dict(zip(who, p))) for c in cl)]
        assert len(sols) == 1
        s = sols[0]
        m = re.search(r"Who lives on floor (\d)", q)
        want = next(w for w in who if s[w] == int(m[1])) if m else s[re.search(r"does (\w+) live", q)[1]]
        assert str(want) == r["answer"]


def test_round_table_from_text():
    done = 0
    for r in many(harder.seating, 40):
        q = r["question"]
        if "round table" not in q or q.startswith("Nine"):
            continue
        who = re.search(r"people, (.*?), sit", q)[1].replace(" and ", ", ").split(", ")
        n, cl = len(who), []
        dist = lambda t: 1 if "immediately" in t else next(ORD.index(w) for w in t.split() if w in ORD)
        for l in re.findall(r"^\d+\. (.*)\.$", q, re.M):
            a, b = [w for w in re.findall(r"[A-Z][a-z]+", l) if w in who]
            if "neighbours" in l:
                cl.append((a, b, {1, n - 1} if "not" not in l else set(range(2, n - 1))))
            else:  # facing the centre: left = clockwise = +1
                cl.append((b, a, {dist(l) if "left" in l else n - dist(l)}))
        ok = [p for p in permutations(range(1, n)) for pos in [dict(zip(who, (0,) + p))]
              if all((pos[b] - pos[a]) % n in d for a, b, d in cl)]
        assert len(ok) == 1
        pos = dict(zip(who, (0,) + ok[0]))
        ask = q.split("\n")[-1]
        x = re.search(r"of (\w+)\?", ask)[1]
        want = (pos[x] + (dist(ask) if "left" in ask else -dist(ask))) % n
        assert next(w for w in who if pos[w] == want) == r["answer"]
        done += 1
        if done == 6:
            return


def test_direction_from_text():
    for r in many(harder.direction):
        q = r["question"]
        z, d = 0, {"north": 1j, "south": -1j, "east": 1, "west": -1}[re.search(r"km (\w+)\.", q)[1]]
        turns = [1] + [{"left": 1j, "right": -1j, "back": -1}[t] for t in re.findall(r"turns (\w+)", q)]
        for t, k in zip(turns, re.findall(r"(\d+) km", q)):
            d *= t
            z += d * int(k)
        if r["answer_type"] == "integer":
            assert abs(abs(z) - int(r["answer"])) < 1e-9
        else:
            a = round(math.degrees(math.atan2(z.imag, z.real)) / 45) % 8
            assert r["answer"] == ["East", "North-East", "North", "North-West", "West", "South-West", "South", "South-East"][a]


def test_calendar_chain_and_count():
    D = harder.DAYS
    for r in many(harder.calendar, 80):
        q = r["question"]
        if "How many" in q:
            d, y = re.search(r"How many (\w+)s are there in the year (\d+)", q).groups()
            x = date(int(y), 1, 1)
            assert D[x.weekday()] in q
            assert int(r["answer"]) == sum((x + timedelta(i)).weekday() == D.index(d) for i in range(366) if (x + timedelta(i)).year == int(y))
        elif "days ago" in q:
            a = next(NUM.index(w.lower()) for w in q.split() if w.lower() in NUM)
            c, b = ints(q)
            assert D[(D.index(re.search(r"it was (\w+)", q)[1]) + a + b - c) % 7] == r["answer"]


def test_symbol_maths():
    for r in many(newtypes.symbol_maths):
        q = r["question"]
        if "In a puzzle" in q:
            e = re.search(r"what is (.*?)\?", q)[1]
            for s, w in re.findall(r"'(.)' means (\w+)", q):
                e = e.replace(s, {"plus": "+", "minus": "-", "times": "*"}[w])
            assert eval(e) == int(r["answer"])


def test_word_problems():
    for r in many(newtypes.two_digit):
        s, d = ints(r["question"])
        d = -d if "smaller" in r["question"] else d
        assert [n for n in range(10, 100) if n // 10 + n % 10 == s and int(str(n)[::-1]) - n == d] == [int(r["answer"])]
    for r in many(newtypes.ages):
        q, a = r["question"], int(r["answer"])
        n = ints(q)
        if "ratio" in q:
            m, t, x, y = n
            assert [k for k in range(1, 200) if (m * k + t) * y == (k + t) * x] == [a // m]
        elif "sum" in q:
            m, t, s = n
            assert m * a + t + a + t == s
        else:
            diff, t, m = n
            assert a + diff - t == m * (a - t)


def test_blood_against_graph():
    """The relation named by the last step must follow from the stated facts in a freshly built family."""
    comp = {("mother", "father"): "grandmother", ("father", "father"): "grandfather", ("brother", "father"): "uncle",
            ("sister", "mother"): "aunt", ("wife", "son"): "daughter-in-law", ("son", "brother"): "nephew"}
    for r in many(harder.blood, 200):
        for a, b, out in re.findall(r"is \w+'s ([\w-]+) and \w+ is \w+'s ([\w-]+), so \w+ is \w+'s ([\w-]+)\.", r["solution"]):
            if (a, b) in comp:
                assert comp[a, b] == out


def test_training_never_contains_heldout():
    p = Path(__file__).parents[1] / "data"
    if not (p / "gen_train.jsonl").exists():
        return
    rd = lambda f: [json.loads(l) for l in open(p / f, encoding="utf-8")]
    train, test = rd("gen_train.jsonl") + rd("self_solutions.jsonl"), rd("local_test.jsonl")
    assert not {r["family"] for r in train} & set(heldout.FAMILIES)
    assert not {r["question"] for r in train + rd("train.jsonl")} & {r["question"] for r in test}


def test_solve_reads_odd_outputs():
    import pytest
    pytest.importorskip("torch")
    from solve import extract_answer as ex, vote
    assert ex("ANSWER: \x1c") == "" and ex("") == "" and ex("no line") == ""
    assert ex("ANSWER: 3\nANSWER: **7**") == "**7**"
    assert vote(["ANSWER: 5", "ANSWER: 6", "ANSWER: 6."]) == ("6", 2 / 3)
    assert vote(["ANSWER: 5", "ANSWER: 6"])[0] == "5" and vote(["", ""]) == ("", 0.0)
    assert vote(["ANSWER: 5", "", "ANSWER: 6"], [1, 1, 3]) == ("6", 0.6)


def test_wrong_steps_are_caught():
    from self_solve import steps_ok
    a = "\nANSWER: 1"
    assert steps_ok("3 + 4 = 7, 1 + 2 + 3 = 6, 7 / 2 = 3.5, 06:30 + 28 min = 06:58" + a)
    assert not steps_ok("3 + 4 = 8" + a) and not steps_ok("06:30 + 28 min = 07:08" + a) and not steps_ok("3 x 4 = 11" + a)
    assert not steps_ok("no answer line")
