"""Self-made solutions: the untrained model solves training puzzles several times; keep one short correct answer each.

python self_solve.py --model models/Qwen3-1.7B --train data/gen_train.jsonl data/rg_train.jsonl --out data/self_solutions.jsonl

The kept text is the model's own reasoning, so training on it teaches answers without replacing its way of thinking.
"""
import argparse
import json
import random
import re
import time

from evaluate import normalize_answer

SUM = re.compile(r"(?<![\d.)/^=*x×+\-−÷] )(?<![\d.,:/^)])(-?\d+(?:\.\d+)?) *([-+*x×−÷/]) *(-?\d+(?:\.\d+)?) *= *(-?\d+(?:\.\d+)?)(?![\d.,:/%]*[\d/%])")
CLOCK = re.compile(r"(\d\d):(\d\d) *\+ *(\d+) *min\w* *= *\**(\d\d):(\d\d)")


def steps_ok(text):
    """False when a simple 'a + b = c' or 'HH:MM + n min = HH:MM' step in the text is wrong, or ANSWER is not written once."""
    text = text.replace("$", "").replace("\\times", "x").replace("**", "")
    for a, op, b, c in SUM.findall(text):
        a, b, c = float(a), float(b), float(c)
        if op in "÷/" and b == 0:
            return False
        v = a + b if op == "+" else a - b if op in "-−" else a / b if op in "÷/" else a * b
        if abs(v - c) > 0.011 * max(1, abs(v) if op in "÷/" else 1):
            return False
    for h, m, n, h2, m2 in CLOCK.findall(text):
        if (int(h) * 60 + int(m) + int(n) - int(h2) * 60 - int(m2)) % 1440:
            return False
    return text.count("ANSWER") == 1


if __name__ == "__main__":
    from solve import extract_answer, prompt  # first: it sets the vLLM environment switches
    from transformers import AutoTokenizer
    from vllm import LLM, SamplingParams
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", required=True)
    ap.add_argument("--train", required=True, nargs="+")
    ap.add_argument("--out", required=True)
    ap.add_argument("--n", type=int, default=0, help="rows per file (0 = all)")
    ap.add_argument("--k", type=int, default=4)
    ap.add_argument("--max-tokens", type=int, default=700)
    ap.add_argument("--minutes", type=float, default=60)
    ap.add_argument("--gpu-mem", type=float, default=0.85)
    a = ap.parse_args()
    t0, rows = time.time(), []
    for p in a.train:
        r = [json.loads(l) for l in open(p, encoding="utf-8")]
        random.Random(1).shuffle(r)
        rows += r[: a.n or None]
    random.Random(2).shuffle(rows)
    tok = AutoTokenizer.from_pretrained(a.model)
    llm = LLM(a.model, max_model_len=2048, max_num_seqs=128, gpu_memory_utilization=a.gpu_mem, seed=0)
    kept = done = 0
    with open(a.out, "w", encoding="utf-8", newline="\n") as f:
        for b in range(0, len(rows), 500):
            if time.time() - t0 > a.minutes * 60:
                break
            part = rows[b:b + 500]
            outs = llm.generate([prompt(tok, r["question"]) for r in part],
                                SamplingParams(n=a.k, temperature=0.8, top_p=0.95, max_tokens=a.max_tokens, seed=b), use_tqdm=False)
            for r, o in zip(part, outs):
                gold = normalize_answer(r["answer"], r["answer_type"])
                ok = [c for c in o.outputs if c.finish_reason == "stop"
                      and normalize_answer(extract_answer(c.text), r["answer_type"]) == gold
                      and steps_ok(c.text)]
                if ok:
                    c = min(ok, key=lambda c: len(c.token_ids))
                    kept += 1
                    f.write(json.dumps({**r, "id": r["id"] + "-self", "solution": c.text.strip(),
                                        "pass_rate": len(ok) / a.k}, ensure_ascii=False) + "\n")
            done += len(part)
            f.flush()
            print(f"{done}/{len(rows)} puzzles, kept {kept}, {time.time() - t0:.0f}s", flush=True)
