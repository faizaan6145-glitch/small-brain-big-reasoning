# Small Brain, Big Reasoning: team Zentrixx

Our entry for Innov-AI-tion 2027 (Epoch, IIT Hyderabad): Qwen3-1.7B with a LoRA adapter, 1.74B parameters in total.

## Example

This puzzle type was never used in training. The answer below is the model's real first try (`boats-8d1c1617f4e3` in `report/generations/main.jsonl`).

> A boat moves at 18 km/h in still water and the stream flows at 4 km/h. How many hours does it take to go 308 km downstream and come back?

```text
Downstream speed = 18 + 4 = 22 km/h. Distance = 308 km.
Time = 308 / 22 = 14 hours.
Return: 18 - 4 = 14 km/h. Distance = 308 km.
Time = 308 / 14 = 22 hours.
Total = 14 + 22 = 36 hours.
ANSWER: 36
```

## Approach

1. **Variety in training.** All 50,000 given puzzles, plus 21,235 puzzles from our own generators (24 new types and harder versions of the 8 given families), plus 5,128 solutions the untrained model wrote itself and got right.
2. **Two minds at inference.** Fine-tuning makes the model better on familiar puzzles and can make it worse on unfamiliar ones. So we keep the adapter separate and use the same weights in two modes, described below.

## Training data

| Source | Puzzles |
|---|---|
| All given training puzzles | 50,000 |
| Our generators: 24 new types and harder versions of the 8 given families | 21,235 |
| Solutions the untrained model wrote itself and got right | 5,128 |
| **Total** | **76,363** |

Every generated puzzle has a computed answer and a worked solution. `tests/` recomputes answers a second way.

| File in `generators/` | What it makes |
|---|---|
| `core.py` | Shared helpers, and the engine that solves arrangement puzzles step by step |
| `harder.py` | Harder versions of the 8 given families |
| `newtypes.py` | The 24 new types, for example ranking, logic grids, truth tellers, ages and dice |
| `heldout.py` | The 8 unseen types of our own test. Never used for training |

## Two minds

```mermaid
flowchart TD
    P[Puzzle] --> T[Trained mind answers 5 times]
    T --> Q{Do at least 61% agree?}
    Q -- Yes --> A[Keep that answer]
    Q -- No --> U[Untrained mind answers 5 times]
    U --> V[All 10 answers vote<br/>an untrained vote counts half]
    V --> F[Answer with the most votes]
```

1. The **trained** mind (with the adapter) answers every puzzle 5 times.
2. If fewer than 61% of its answers agree, the **untrained** mind (the same weights without the adapter) answers 5 more times.
3. All answers vote. An untrained vote counts half.

Only the model's own `ANSWER:` lines decide this. No code looks at the puzzle, and both minds together stay at 1.74B parameters.

## Results

Our own test has 600 puzzles: 200 seen types, 200 harder, and 200 from 8 types we never train on. The score is the official `evaluate.py` objective.

| Setup | Score | Seen | Harder | Unseen |
|---|---|---|---|---|
| Untrained, 1 answer | 0.377 | 0.375 | 0.250 | 0.515 |
| Untrained, 5 votes | 0.452 | 0.440 | 0.330 | 0.585 |
| Trained, 1 answer | 0.585 | 0.755 | 0.600 | 0.475 |
| Trained, 5 votes | 0.668 | 0.810 | 0.615 | 0.615 |
| **Two minds (settings in `solve.py`), full run** | **0.691** | 0.810 | 0.640 | 0.650 |

We chose the voting settings with `compare_votes.py` on saved votes of these 600 puzzles, where they reached 0.714. A new full run with new votes gave 0.691, so that is the number we report. All results are in `report/results/`, and the raw outputs are in `report/generations/`.

## Error analysis

Correct answers with all 10 votes, 25 puzzles per type (`report/results/trained_main.txt`):

| Weakest | Correct | Strongest | Correct |
|---|---|---|---|
| **Letter codes, harder** | **1/25** | Blood relations, seen and harder | 50/50 |
| Lamp switches, unseen | 3/25 | Directions, seen and harder | 50/50 |
| Calendar and time, harder | 8/25 | Arithmetic, harder | 25/25 |
| Seating, harder | 11/25 | Boats, unseen | 24/25 |

Hard letter codes are the weakest point. Our training solutions name the right rule at once and do not show how to find it, so the model guesses a rule and writes "This matches" when it does not. The next step is training solutions that show the search. More detail is in `report/report.md`.

## Files

| File | Purpose |
|---|---|
| `solve.py` | Inference in the required format |
| `train_sft.py` | LoRA training with checkpoints and resume; writes `logs/` |
| `generators/` | Puzzle generators. `heldout.py` is only for our test, never for training |
| `build_data.py`, `build_rg.py`, `self_solve.py` | Build the training data |
| `strip_vision.py`, `merge_adapter.py` | Only for experiments: text-only Qwen3.5-2B, and merged adapters |
| `tests/` | Recompute generated answers a second way |
| `website/` | Demo page for the video. Not part of the solution. Run `python -m http.server 5500` in `website/dist` and open `http://localhost:5500` |
| `kaggle_run.ipynb` | Runs the trained model and repeats the training on Kaggle |
| `evaluate.py`, `validate.py`, `quickstart.ipynb`, `data/train.jsonl`, `data/dev*.jsonl` | From the organisers' starter kit |

## Reproduce

Our training on one RTX 5050 Laptop GPU took 5.33 GPU hours (`logs/`). You need Python 3.14 on Linux with an NVIDIA GPU, a C compiler and the Python headers (`apt install gcc g++ python3-dev`; vLLM needs them).

```bash
pip install -r requirements.txt
hf download Qwen/Qwen3-1.7B --local-dir models/Qwen3-1.7B

# 1. Data. The finished files are already in data/, so this step is optional.
python build_data.py                                   # data/gen_train.jsonl, data/local_test*.jsonl
python build_rg.py                                     # data/rg_train.jsonl (needs reasoning-gym==0.1.25)
python self_solve.py --model models/Qwen3-1.7B --train data/rg_train.jsonl data/gen_train.jsonl \
    --out data/self_solutions.jsonl --n 5600 --k 1

# 2. Training. Run the same command again to continue after a stop.
python train_sft.py --model models/Qwen3-1.7B \
    --train data/train.jsonl data/gen_train.jsonl data/self_solutions.jsonl --out runs/main

# 3. Weights folder and inference
mkdir -p weights && cp -r models/Qwen3-1.7B weights/base && cp -r runs/main/adapter weights/adapter
python solve.py --input data/dev_unlabeled.jsonl --output-dir out/ --weights-dir weights/
python validate.py out/predictions.csv data/dev_unlabeled.jsonl out/generations.jsonl
```

`self_solutions.jsonl` was sampled from an earlier, smaller set (`build_data.py --per-new 450 --per-harder 600`), and wrong-step solutions were filtered out afterwards with the same check that `self_solve.py` now applies. Use the committed file to repeat our training exactly.

## Weights

The complete weights folder (`base/` and `adapter/`) is at a fixed version on Hugging Face: <https://huggingface.co/Faiboi/small-brain-big-reasoning/tree/7e446e219f1c7e682c7d40954d23b474eedadcd7>

```bash
hf download Faiboi/small-brain-big-reasoning --revision 7e446e219f1c7e682c7d40954d23b474eedadcd7 --local-dir weights
```

SHA-256 hashes: `report/submission/weight_sha256.txt`. Total: 1,738,007,552 parameters.

## Kaggle run

`kaggle_run.ipynb` checks both the trained model and the training on a free Kaggle GPU.

1. Download this repository as a zip and upload it as a **private** Kaggle dataset. It already includes the adapter (`trained_adapter/`).
2. Import `kaggle_run.ipynb` as a new notebook and attach the dataset with **Add Input**.
3. Choose Accelerator **GPU T4 x2** and turn Internet **On**. The notebook downloads the public base model at a fixed version. It uses one of the two GPUs.
4. Click **Run All**. For the full training, first set `QUICK_CHECK = False`.

What we got on 29 December 2026 on a Tesla T4 (`report/results/kaggle_check.txt`):

| Part | Result |
|---|---|
| 1. Trained model, 86 puzzles, 1 answer each | `VALID`, score 0.555, 373 seconds |
| The same 86 puzzles on our own GPU, 1 answer each | Score 0.539 |
| 2. Training, first 60 steps | No errors, loss fell from 0.95 to 0.50, 5.1 seconds per step |
| Continue training from a checkpoint | Works |
| Full training, 4,773 steps | About 6.8 hours, estimated from the 60 steps |

Part 1 uses plain transformers with one answer per puzzle, so its score is lower than the voting result above. Training runs in fp16 because a T4 has no native bf16. Two different GPUs do not give bit-identical weights, so compare scores, not hashes.

## Dry run

This runs the full inference with voting on our 600 test puzzles, using the trained adapter in this repository:

```bash
mkdir -p weights && cp -r models/Qwen3-1.7B weights/base && cp -r trained_adapter weights/adapter
python solve.py --input data/local_test_inputs.jsonl --output-dir out/ --weights-dir weights/
python validate.py out/predictions.csv data/local_test_inputs.jsonl out/generations.jsonl
python evaluate.py out/predictions.csv data/local_test.jsonl --details
```

Our dry run used an RTX 5050 Laptop GPU (8 GB) with all 10 votes for every puzzle (`SOLVE_AGREE=1.01`, base weight 1.0): `VALID`, 600 of 600 answered, score 0.705, 30 minutes. The current settings use fewer votes.

With the final settings and the network off, 2,000 puzzles took **55 minutes** on the same GPU: `VALID`, all answered (`report/results/timed_2000_offline.txt`). `solve.py` starts no new work after 95 minutes, so it stays under the 120-minute limit.

## Check the score without a GPU

This rebuilds the final votes from the saved outputs of the full run (`report/generations/final_settings.jsonl`), then runs the organisers' validator and scorer on them. It does not run the model, but it needs `torch` and `transformers` installed because it reuses `solve.py`.

```bash
mkdir -p out/check && python - <<'EOF'
import csv
from compare_votes import load
from solve import BASE_WEIGHT, vote

with open("out/check/predictions.csv", "w", newline="") as f:
    table = csv.writer(f)
    table.writerow(["id", "answer"])
    for i, minds in load("report/generations/final_settings.jsonl").items():
        weights = [1.0] * len(minds["trained"]) + [BASE_WEIGHT] * len(minds["base"])
        table.writerow([i, vote([x["text"] for x in minds["trained"] + minds["base"]], weights)[0]])
EOF
python validate.py out/check/predictions.csv data/local_test_inputs.jsonl report/generations/final_settings.jsonl \
    && python evaluate.py out/check/predictions.csv data/local_test.jsonl && echo "ALL DONE"
```

Output:

```text
rows=600 expected=600 empty_answers=0
generations: 600 puzzles logged, mean 2708.5 generated tokens/puzzle (tie-breaker)
VALID
OBJECTIVE: 0.6911
  seen: 0.8100
  harder: 0.6400
  unseen: 0.6500
ALL DONE
```

## Data, models and tools

| Source | Use | Licence |
|---|---|---|
| Starter kit `train.jsonl` | Training, 50,000 rows | Competition data |
| Our generators | Training, 21,235 rows; local test | Ours |
| Reasoning Gym 0.1.25 | Questions for the self-made solutions | Apache 2.0 |
| Qwen3-1.7B | Base model; wrote the self-made solutions | Apache 2.0 |
| Qwen3.5-2B (text part) | Compared as a base model, not used | Apache 2.0 |
| Claude (Anthropic) | Wrote most of the code, generators and documentation with us | - |
