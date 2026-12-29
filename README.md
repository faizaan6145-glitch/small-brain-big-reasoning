# Small Brain, Big Reasoning: team Zentrixx

Our entry for Innov-AI-tion 2027 (Epoch, IIT Hyderabad): Qwen3-1.7B with a LoRA adapter, 1.74B parameters in total.

## Approach

1. **Variety in training.** All 50,000 given puzzles, plus 21,235 puzzles from our own generators (24 new types and harder versions of the 8 given families), plus 5,128 solutions the untrained model wrote itself and got right.
2. **Two minds at inference.** Fine-tuning makes the model better on familiar puzzles and worse on unfamiliar ones. So we keep the adapter separate and use the same weights in two modes. The trained mode answers each puzzle several times. If its answers disagree, the untrained mode answers too and all votes count together. Only the model's own answers decide this. No code looks at the puzzle.

Scores and ablations are in `report/`.

## Files

| File | Purpose |
|---|---|
| `solve.py` | Inference in the required format |
| `train_sft.py` | LoRA training with checkpoints and resume; writes `logs/` |
| `generators/` | Puzzle generators. `heldout.py` is only for our test, never for training |
| `build_data.py`, `build_rg.py`, `self_solve.py` | Build the training data |
| `strip_vision.py`, `merge_adapter.py` | Only for experiments: text-only Qwen3.5-2B, and merged adapters |
| `tests/` | Recompute generated answers a second way |
| `kaggle_run.ipynb` | Runs the trained model and repeats the training on Kaggle |
| `evaluate.py`, `validate.py`, `quickstart.ipynb`, `data/train.jsonl`, `data/dev*.jsonl` | From the organisers' starter kit |

## Reproduce

Python 3.14 on Linux with an NVIDIA GPU, a C compiler and the Python headers (`apt install gcc g++ python3-dev`; vLLM needs them).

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

On Kaggle, open `kaggle_run.ipynb`, attach this repository as a zip (it includes the adapter), turn the internet on (for the public base model), choose a T4 GPU and click **Run All**. Training runs in fp16 because a T4 has no native bf16. The full training takes about 6.8 hours on one T4 (estimated from 60 steps). Two different GPUs do not give bit-identical weights, so compare scores, not hashes.

## Data, models and tools

| Source | Use | Licence |
|---|---|---|
| Starter kit `train.jsonl` | Training, 50,000 rows | Competition data |
| Our generators | Training, 21,235 rows; local test | Ours |
| Reasoning Gym 0.1.25 | Questions for the self-made solutions | Apache 2.0 |
| Qwen3-1.7B | Base model; wrote the self-made solutions | Apache 2.0 |
| Qwen3.5-2B (text part) | Compared as a base model, not used | Apache 2.0 |
| Claude (Anthropic) | Wrote most of the code, generators and documentation with us | - |
