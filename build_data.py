"""Build the training puzzles and our local test. Fixed seeds: the same command gives the same files.

python build_data.py                 -> data/gen_train.jsonl, data/local_test.jsonl, data/local_test_inputs.jsonl
"""
import argparse
import json
import random
from collections import defaultdict

from generators import harder, newtypes
from generators.core import make, write_jsonl

# types with few distinct questions get fewer rows
CAP = {"painted_cube": 40, "handshakes": 60, "two_digit": 75, "analogy": 300}


def read(path):
    return [json.loads(l) for l in open(path, encoding="utf-8")]


def sample(fn, rng, n, seen):
    out = []
    for _ in range(n * 20):
        r = make(fn, rng)
        if r["id"] not in seen:
            seen.add(r["id"])
            out.append(r)
        if len(out) == n:
            break
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--per-new", type=int, default=700)
    ap.add_argument("--per-harder", type=int, default=900)
    ap.add_argument("--per-test", type=int, default=25)
    args = ap.parse_args()

    # local test first, so that training can never contain one of its questions
    from generators import heldout  # only used for the test
    seen, test, rng = set(), [], random.Random(2027)
    by = defaultdict(list)
    for r in read("data/dev.jsonl"):
        by[r["family"]].append(r)
    for fam in sorted(by):
        test += [{**r, "split": "seen"} for r in rng.sample(by[fam], args.per_test)]
    for f in harder.FAMILIES.values():
        test += [{**r, "split": "harder"} for r in sample(f, rng, args.per_test, seen)]
    for f in heldout.FAMILIES.values():
        test += [{**r, "solution": "", "split": "unseen"} for r in sample(f, rng, args.per_test, seen)]
    write_jsonl("data/local_test.jsonl", test)
    write_jsonl("data/local_test_inputs.jsonl", [{"id": r["id"], "question": r["question"]} for r in test])

    rng, train = random.Random(7), []
    for name, f in newtypes.FAMILIES.items():
        train += sample(f, rng, min(args.per_new, CAP.get(name, args.per_new)), seen)
    for f in harder.FAMILIES.values():
        train += sample(f, rng, args.per_harder, seen)
    assert not {r["family"] for r in train} & set(heldout.FAMILIES)
    write_jsonl("data/gen_train.jsonl", train)
    print(f"local test {len(test)}, generated training puzzles {len(train)}")


if __name__ == "__main__":
    main()
