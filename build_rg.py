"""Extra puzzle variety from Reasoning Gym (open source). It gives answers but no worked solutions,
so these rows are only used through self_solve.py.

python build_rg.py   -> data/rg_train.jsonl
"""
import re
import sys
import types

sys.modules.setdefault("pycosat", types.ModuleType("pycosat"))  # only its zebra task needs it; we do not use that task
import reasoning_gym  # noqa: E402

from generators.core import row, write_jsonl  # noqa: E402

TASKS = ("aiw basic_arithmetic chain_sum simple_equations coin_flip family_relationships leg_counting letter_counting "
         "number_sequence number_sorting spell_backward syllogism time_intervals gcd lcm fraction_simplification "
         "base_conversion course_schedule gsm_symbolic self_reference calendar_arithmetic needle_haystack "
         "word_sequence_reversal binary_alternation").split()
PER = 250


class NoRng:  # row() only needs a format sentence
    def choice(self, xs):
        return xs[0]


if __name__ == "__main__":
    out = []
    for t in TASKS:
        try:
            ds = reasoning_gym.create_dataset(t, size=PER, seed=11)
            got = []
            for x in ds:
                a = str(x["answer"]).strip()
                if not a or len(a) > 40 or "\n" in a or len(x["question"]) > 1500:
                    continue
                typ = "integer" if re.fullmatch(r"-?\d+", a) else "decimal" if re.fullmatch(r"-?\d+\.\d{1,2}", a) else "word"
                got.append(row(NoRng(), "rg_" + t, 2, typ, x["question"], a, [], "Put the final answer on the last line."))
            print(t, len(got), "|", got[0]["question"][:110].replace("\n", " ") if got else "", "=>", got[0]["answer"] if got else "")
            out += got
        except Exception as e:
            print("skipped", t, type(e).__name__, str(e)[:80])
    write_jsonl("data/rg_train.jsonl", out)
    print(len(out), "rows")
