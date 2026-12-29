# %% [markdown]
# # Small Brain, Big Reasoning — submission template
# Develop and test this on Kaggle. For the final run the organisers execute it as a script,
# **offline**, on their GPU server (1x NVIDIA RTX 4000 Ada, 20 GB):
#
#     python solve.py --input test_inputs.jsonl --output-dir out/ --weights-dir weights/
#
# `weights/` is your weights download (Kaggle Dataset/Model or Hugging Face repo, as given in the submission
# form). This template expects `weights/base/` (base model) and, optionally, `weights/adapter/` (LoRA).
# The whole run, model loading included, must finish within 120 minutes.
#
# * Total <= 2.0B parameters (base model + any unmerged adapter).
# * Only the first 1,024 generated tokens per puzzle are read; the last `ANSWER: ...` line is used.
# * No solvers, parsers, tools or internet at inference — the model must produce the answer.
# * Answers must be a single line of <= 64 characters (see `validate.py`).

# Method ("two minds"): the same weights answer in two modes, with the LoRA adapter (trained) and without it
# (untrained). The trained mode answers every puzzle several times. If its answers agree, we keep the majority. If they
# do not, the puzzle is probably unfamiliar, so the untrained mode answers too and all votes are counted together.
# Only the model's own answers decide this; no code looks at the puzzle. The unmerged adapter counts in the 2.0B limit.
# If vLLM fails to start, the kit's transformers loop runs instead (trained mode, greedy only).

# %%
import csv, glob, hashlib, json, os, platform, re, struct, time
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
os.environ.setdefault("VLLM_USE_FLASHINFER_SAMPLER", "0")  # the built-in sampler needs no CUDA compiler (nvcc)
os.environ.setdefault("VLLM_NO_USAGE_STATS", "1")
import torch
import transformers
from transformers import AutoModelForCausalLM, AutoTokenizer, StoppingCriteria, StoppingCriteriaList

BASE_MODEL = "/kaggle/input/YOUR-BASE-MODEL"     # e.g. an attached copy of Qwen/Qwen3-1.7B
ADAPTER = "/kaggle/input/YOUR-ADAPTER"           # set to None for zero-shot
OUTPUT = "/kaggle/working/predictions.csv"
MAX_NEW_TOKENS = 1024                            # tokens beyond 1,024 are never read by the scorer
BATCH = 48                                       # halved automatically on CUDA out-of-memory
TIME_LIMIT_S = 95 * 60                           # stop starting new batches after this (limit 120 min); files are still written
TRAINED_VOTES = int(os.environ.get("SOLVE_TRAINED_VOTES", 5))  # answers per puzzle in trained mode: 1 greedy + sampled
BASE_VOTES = int(os.environ.get("SOLVE_BASE_VOTES", 5))        # answers in untrained mode, only for wavering puzzles
AGREE = float(os.environ.get("SOLVE_AGREE", 0.61))  # share of trained answers that must match to skip the untrained mode
BASE_WEIGHT = float(os.environ.get("SOLVE_BASE_WEIGHT", 0.5))  # weight of one untrained vote against one trained vote
CHUNK = 250                                      # puzzles per vLLM call; the clock is checked between calls
TEMPERATURE, TOP_P = 0.7, 0.95
REPLICAS = None                                  # None = one model copy per visible GPU
LOOP_REPEATS = 4                                 # stop a sequence once one reasoning line repeats this often (0 = off)
SYSTEM = ("You are an expert at logic and aptitude puzzles. Solve the puzzle step by step, "
          "concisely. Finish with a final line of the form 'ANSWER: <answer>'.")
# Same rule as the official scorer (evaluate.py): the text after the LAST "ANSWER:".
ANSWER_RE = re.compile(r"ANSWER[*_`]*\s*[:：]\s*(.+)", re.IGNORECASE)
NESTED_RE = re.compile(r"[*_`#\s]*(?:final\s+)?ANSWER[*_`]*\s*[:：]\s*(.+)", re.IGNORECASE)


def extract_answer(text):
    m = ANSWER_RE.findall(text or "")
    ans = (m[-1].strip().splitlines() or [""])[0].strip() if m else ""  # "or": the text may be only blanks
    n = NESTED_RE.match(ans)
    while n:  # "Final Answer:\nANSWER: X" -> X
        ans = n.group(1).strip()
        n = NESTED_RE.match(ans)
    return ans[:64]  # the validator rejects answers longer than 64 characters


def weight_hashes():
    """SHA-256 of every weight file used (base model + adapter). Must match the hashes in your submission form."""
    out = {}
    for root in [BASE_MODEL] + ([ADAPTER] if ADAPTER else []):
        for p in sorted(glob.glob(os.path.join(root, "**", "*"), recursive=True)):
            if p.endswith((".safetensors", ".bin", ".pt", ".gguf")):
                h = hashlib.sha256()
                with open(p, "rb") as f:
                    for chunk in iter(lambda: f.read(1 << 24), b""):
                        h.update(chunk)
                out[os.path.relpath(p, "/kaggle/input") if p.startswith("/kaggle/input") else p] = h.hexdigest()
    return out


def load_model(device=0):
    tok = AutoTokenizer.from_pretrained(BASE_MODEL)
    tok.padding_side = "left"
    if tok.pad_token is None:
        tok.pad_token = tok.eos_token
    # transformers >= 4.56 takes `dtype`; older versions only know `torch_dtype` (and would silently load fp32)
    major, minor = (int(x) for x in transformers.__version__.split(".")[:2])
    dtype_kw = "dtype" if (major, minor) >= (4, 56) else "torch_dtype"
    model = AutoModelForCausalLM.from_pretrained(BASE_MODEL, device_map={"": device}, **{dtype_kw: torch.float16})
    if ADAPTER:
        from peft import PeftModel
        model = PeftModel.from_pretrained(model, ADAPTER).merge_and_unload()
    return tok, model.eval()


def n_params_on_disk():
    """Unique parameters in the weight files. A tied output layer saved as a copy is the same tensor: count once."""
    tied = json.load(open(os.path.join(BASE_MODEL, "config.json"))).get("tie_word_embeddings", False)
    n = 0
    for p in glob.glob(os.path.join(BASE_MODEL, "*.safetensors")) + glob.glob(os.path.join(ADAPTER or "-", "*.safetensors")):
        with open(p, "rb") as f:
            head = json.loads(f.read(struct.unpack("<Q", f.read(8))[0]))
        for k, v in head.items():
            if k != "__metadata__" and not (tied and k == "lm_head.weight"):
                size = 1
                for d in v["shape"]:
                    size *= d
                n += size
    return n


def n_params(model):
    """Unique parameters, the count used by the 2.0B rule (tied embeddings count once)."""
    return sum(p.numel() for p in model.parameters())


def prompt(tok, q):
    msgs = [{"role": "system", "content": SYSTEM}, {"role": "user", "content": q}]
    try:  # Qwen3: non-thinking mode (thinking traces rarely fit in 1,024 tokens)
        return tok.apply_chat_template(msgs, tokenize=False, add_generation_prompt=True, enable_thinking=False)
    except TypeError:
        return tok.apply_chat_template(msgs, tokenize=False, add_generation_prompt=True)


class LoopStop(StoppingCriteria):
    """Ends a sequence that is stuck in a loop (the same line >= LOOP_REPEATS times). Such outputs almost never
    reach an ANSWER line within 1,024 tokens, but they keep the whole batch running to the token cap."""

    def __init__(self, tok, prompt_len, every=32):
        self.tok, self.prompt_len, self.every = tok, prompt_len, every

    def __call__(self, input_ids, scores, **kwargs):
        done = torch.zeros(input_ids.shape[0], dtype=torch.bool, device=input_ids.device)
        n = input_ids.shape[1] - self.prompt_len
        if n < 128 or n % self.every:
            return done
        for i, t in enumerate(self.tok.batch_decode(input_ids[:, self.prompt_len:], skip_special_tokens=True)):
            lines = [l.strip() for l in t.splitlines()[:-1] if len(l.strip()) >= 20]  # complete lines only
            if lines and max(Counter(lines).values()) >= LOOP_REPEATS:
                done[i] = True
        return done


@torch.no_grad()
def generate(tok, model, questions):
    enc = tok([prompt(tok, q) for q in questions], return_tensors="pt", padding=True).to(model.device)
    stop = StoppingCriteriaList([LoopStop(tok, enc["input_ids"].shape[1])] if LOOP_REPEATS else [])
    gen = model.generate(**enc, max_new_tokens=MAX_NEW_TOKENS, do_sample=False, pad_token_id=tok.pad_token_id,
                         stopping_criteria=stop)
    gen = gen[:, enc["input_ids"].shape[1]:]
    lens = (gen != tok.pad_token_id).sum(dim=1).tolist()  # generated tokens per sequence (finished ones are padded)
    return [tok.decode(g, skip_special_tokens=True) for g in gen], lens


def run_shard(k, tok, model, rows, order, answers, gens, t0):
    n_tok, bs, b, t_gen = 0, BATCH, 0, time.time()
    while b < len(order):
        if time.time() - t0 > TIME_LIMIT_S:
            print(f"[gpu{k}] TIME LIMIT: {len(order) - b} puzzles left unanswered")
            break
        idx = order[b:b + bs]
        try:
            texts, lens = generate(tok, model, [rows[i]["question"] for i in idx])
        except torch.cuda.OutOfMemoryError:
            torch.cuda.empty_cache()
            if bs == 1:
                raise
            bs = max(1, bs // 2)
            print(f"[gpu{k}] OOM -> batch size {bs}")
            continue
        n_tok += sum(lens)
        for i, t, n in zip(idx, texts, lens):
            answers[rows[i]["id"]] = extract_answer(t)
            gens[rows[i]["id"]] = {"id": rows[i]["id"], "sample": 0, "n_tokens": int(n), "text": t}
        b += len(idx)
        dt = time.time() - t_gen
        print(f"[gpu{k}] {b}/{len(order)} done, {dt:.0f}s, {n_tok / dt:.0f} tok/s, mean {n_tok / b:.0f} tok/puzzle")
    return n_tok


def answer_key(a):
    """Answers that differ only in case or outer punctuation count as the same vote."""
    return re.sub(r"[\s*`\"'.]+$|^[\s*`\"']+", "", a).lower()


def vote(texts, weights=None):
    """(answer with the most votes, its share of all votes). Unanswered tries count against the share."""
    ans = [extract_answer(x) for x in texts]
    weights = weights or [1.0] * len(texts)
    total = Counter()
    for a, w in zip(ans, weights):
        if answer_key(a):
            total[answer_key(a)] += w
    if not total:
        return "", 0.0
    best = max(total.values())
    return next(a for a in ans if answer_key(a) and total[answer_key(a)] == best), best / sum(weights)


def write_outputs(output_path, rows, answers, gens, info, t0):
    out = os.path.dirname(os.path.abspath(output_path))
    os.makedirs(out, exist_ok=True)
    with open(output_path, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["id", "answer"])
        for r in rows:
            w.writerow([r["id"], answers.get(r["id"], "")])
    # One line per generation call: {id, sample, n_tokens, text}. Several samples per puzzle (voting) -> sample 0, 1, ...
    with open(os.path.join(out, "generations.jsonl"), "w", encoding="utf-8") as f:
        for r in rows:
            for g in gens.get(r["id"], []):
                f.write(json.dumps(g, ensure_ascii=False) + "\n")
    n_tok = sum(g["n_tokens"] for gs in gens.values() for g in gs)
    info = {"base_model": BASE_MODEL, "adapter": ADAPTER, "n_puzzles": len(rows), "n_answered": len(gens),
            "mean_generated_tokens": n_tok / max(1, len(rows)),
            "gpus": [torch.cuda.get_device_name(k) for k in range(torch.cuda.device_count())],
            "torch": torch.__version__, "transformers": transformers.__version__, "python": platform.python_version(),
            "wall_seconds": round(time.time() - t0, 1), **info}
    with open(os.path.join(out, "run_info.json"), "w") as f:
        json.dump(info, f, indent=1)
    print(f"wrote {output_path}: {sum(1 for a in answers.values() if a)}/{len(rows)} non-empty answers, "
          f"mean {n_tok / max(1, len(rows)):.0f} generated tokens/puzzle, total {time.time() - t0:.0f}s", flush=True)


def load_vllm():
    """Returns the vLLM engine, or None to use the transformers loop."""
    if os.environ.get("SOLVE_BACKEND") == "transformers":
        return None
    for eager in (False, True):  # the second try skips compilation, which needs a C compiler
        try:
            from vllm import LLM
            old_gpu = torch.cuda.get_device_capability(0)[0] < 8  # e.g. T4: no bfloat16
            return LLM(BASE_MODEL, dtype="float16" if old_gpu else "auto", max_model_len=2560, max_num_seqs=128, seed=0,
                       enforce_eager=eager, enable_lora=bool(ADAPTER), max_lora_rank=64,
                       gpu_memory_utilization=float(os.environ.get("SOLVE_GPU_MEM", 0.85)))
        except Exception as e:
            print(f"vLLM failed (no-compile mode: {eager}): {type(e).__name__}: {e}", flush=True)
    print("falling back to transformers")
    return None


def solve_vllm(llm, rows, output_path, t0, info):
    from vllm import SamplingParams
    from vllm.lora.request import LoRARequest
    tok = AutoTokenizer.from_pretrained(BASE_MODEL)
    prompts = {r["id"]: prompt(tok, r["question"]) for r in rows}
    trained, base = {r["id"]: [] for r in rows}, {r["id"]: [] for r in rows}
    lora = LoRARequest("trained", 1, ADAPTER) if ADAPTER else None

    def one_pass(ids, v, store, lora_request):
        """One more answer for every id. Returns False when the time is up."""
        for b in range(0, len(ids), CHUNK):
            if time.time() - t0 > TIME_LIMIT_S:
                print("time limit reached")
                return False
            sp = SamplingParams(temperature=TEMPERATURE if v else 0.0, top_p=TOP_P if v else 1.0, seed=v,
                                max_tokens=MAX_NEW_TOKENS)
            part = ids[b:b + CHUNK]
            for i, o in zip(part, llm.generate([prompts[i] for i in part], sp, use_tqdm=False, lora_request=lora_request)):
                store[i].append({"id": i, "n_tokens": len(o.outputs[0].token_ids), "text": o.outputs[0].text,
                                 "mode": "trained" if lora_request else "base"})
        return True

    def save():  # the files are complete and valid after every pass
        answers, gens = {}, {}
        for i in trained:
            gs = trained[i] + base[i]
            if gs:
                answers[i], _ = vote([g["text"] for g in gs], [1.0] * len(trained[i]) + [BASE_WEIGHT] * len(base[i]))
                gens[i] = [{"id": i, "sample": n, **{k: v for k, v in g.items() if k != "id"}} for n, g in enumerate(gs)]
        write_outputs(output_path, rows, answers, gens, {**info, "backend": "vllm", "trained_votes": TRAINED_VOTES,
                      "base_votes": BASE_VOTES, "agree": AGREE, "base_weight": BASE_WEIGHT,
                      "n_sent_to_base_mode": sum(1 for g in base.values() if g)}, t0)

    ids = [r["id"] for r in rows]
    for v in range(TRAINED_VOTES):
        ok = one_pass(ids, v, trained, lora)
        save()
        if not ok:
            return
    if not lora:
        return
    unsure = [i for i in ids if vote([g["text"] for g in trained[i]])[1] < AGREE]
    print(f"{len(unsure)} of {len(ids)} puzzles go to the untrained mode")
    for v in range(BASE_VOTES if unsure else 0):
        ok = one_pass(unsure, v, base, None)
        save()
        if not ok:
            return


def solve(input_path, output_path=OUTPUT):
    t0 = time.time()
    rows = [json.loads(l) for l in open(input_path, encoding="utf-8") if l.strip()]
    info = {"weight_sha256": weight_hashes()}
    llm = load_vllm()
    if llm is not None:
        info["n_params"] = n_params_on_disk()
        print(f"parameters: {info['n_params']:,} (limit 2,000,000,000)")
        solve_vllm(llm, rows, output_path, t0, info)
        return output_path
    n_gpu = torch.cuda.device_count()
    reps = REPLICAS or max(1, n_gpu)
    models = [load_model(k % n_gpu) for k in range(reps)]  # own tokenizer per replica (thread safety)
    print(f"{reps} model replica(s) on {n_gpu} GPU(s) loaded in {time.time() - t0:.0f}s; {len(rows)} puzzles")
    order = sorted(range(len(rows)), key=lambda i: len(rows[i]["question"]))
    answers, gens = {}, {}
    with ThreadPoolExecutor(reps) as ex:  # generate() releases the GIL inside CUDA kernels
        futs = [ex.submit(run_shard, k, *models[k], rows, order[k::reps], answers, gens, t0) for k in range(reps)]
        for f in futs:
            f.result()
    info["n_params"] = n_params(models[0][1])
    print(f"parameters: {info['n_params']:,} (limit 2,000,000,000)")
    write_outputs(output_path, rows, answers, {k: [g] for k, g in gens.items()}, {**info, "votes": 1, "backend": "transformers"}, t0)
    return output_path


# %%
# Entry point. On Kaggle: finds test_inputs.jsonl / dev_unlabeled.jsonl under /kaggle/input and uses the paths
# above. On the organisers' server: python solve.py --input ... --output-dir ... --weights-dir ...
def find_input():
    for name in ("test_inputs.jsonl", "dev_unlabeled.jsonl"):
        hits = sorted(glob.glob(f"/kaggle/input/**/{name}", recursive=True))
        if hits:
            return hits[0]
    raise FileNotFoundError("no test_inputs.jsonl or dev_unlabeled.jsonl under /kaggle/input — attach the data")


def main():
    global BASE_MODEL, ADAPTER, OUTPUT
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("--input")
    ap.add_argument("--output-dir")
    ap.add_argument("--weights-dir")
    args, _ = ap.parse_known_args()  # parse_known_args: also works inside Jupyter
    if args.weights_dir:
        BASE_MODEL = os.path.join(args.weights_dir, "base")
        ad = os.path.join(args.weights_dir, "adapter")
        ADAPTER = ad if os.path.isdir(ad) else None
    if args.output_dir:
        OUTPUT = os.path.join(args.output_dir, "predictions.csv")
    print(solve(args.input or os.environ.get("SOLVE_INPUT") or find_input(), OUTPUT))


if __name__ == "__main__":  # needed: vLLM starts worker processes that import this file
    main()
