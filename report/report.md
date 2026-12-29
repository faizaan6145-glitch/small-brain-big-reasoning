# Small Brain, Big Reasoning: technical report

**Team Zentrixx** · Innov-AI-tion 2027 · 29 December 2026

## 1. Summary

We fine-tuned Qwen3-1.7B with a LoRA adapter: 1,738,007,552 parameters at inference, below the 2.0B limit. On our own 600-puzzle test it scores **0.691** on the official objective. The untrained model scores 0.377 with one answer and 0.452 with five votes.

The main finding is that fine-tuning helps on familiar puzzles but can hurt on new types. In an early pilot, unseen types fell from 0.515 to 0.280. We handle this with varied training data and with a second, untrained mode at inference.

## 2. Approach

**Base model.** We compared two Apache 2.0 models without training. Qwen3-1.7B scored 0.369 and the text part of Qwen3.5-2B scored 0.297, leaving 319 of 600 puzzles unanswered. We chose Qwen3-1.7B.

**Training data (76,363 puzzles).**

| Source | Puzzles |
|---|---|
| All given training puzzles | 50,000 |
| Our generators: 24 new types and harder versions of the 8 given families | 21,235 |
| Solutions the untrained model wrote itself and got right | 5,128 |

Every generated puzzle has a computed answer and a worked solution. Tests recompute answers a second way. We removed self-written solutions with a wrong middle step, even when the final answer was right.

**Training.** LoRA rank 16, learning rate 2e-4, fp16, batch 8 with 2 accumulation steps, one epoch, seed 0, 4,773 steps. The loss is computed in small parts, so training fits on an 8 GB GPU.

**Inference: two minds.** The adapter stays separate, so the same weights give two modes.

1. The trained mode answers each puzzle 5 times.
2. If fewer than 61% of those answers agree, the untrained mode answers 5 more times.
3. All answers vote. An untrained vote counts half.

Only the model's own `ANSWER:` lines are used. No solver, tool or code reads the puzzle. Each call is limited to 1,024 new tokens.

## 3. Results and ablations

Our test has 200 puzzles from seen types, 200 harder ones, and 200 from 8 types that were never used in training.

| Setup | Score | Seen | Harder | Unseen |
|---|---|---|---|---|
| Untrained, 1 answer | 0.377 | 0.375 | 0.250 | 0.515 |
| Untrained, 5 votes | 0.452 | 0.440 | 0.330 | 0.585 |
| Pilot: 3,200 training puzzles | 0.287 | 0.395 | 0.215 | 0.280 |
| Trained, 1 answer | 0.585 | 0.755 | 0.600 | 0.475 |
| Trained, 5 votes | 0.668 | 0.810 | 0.615 | 0.615 |
| Two minds, all 10 votes, equal weight | 0.705 | 0.830 | 0.635 | 0.675 |
| Two minds, best of the voting rules we compared | 0.714 | 0.835 | 0.645 | 0.685 |
| **Two minds, final settings, new full run** | **0.691** | **0.810** | **0.640** | **0.650** |

- **Training** gives the largest gain: 0.377 to 0.585 with one answer.
- **Voting** adds 0.083 to the trained model.
- **The untrained mode** adds another 0.023 in the new full run, mostly on unseen types (0.615 to 0.650).

We compared voting rules on one set of saved votes, and the best reached 0.714. Those same settings scored 0.691 in a new run with new votes, so we report 0.691. Differences of one or two points may be chance.

## 4. Error analysis

Results with all 10 votes, 25 puzzles per type:

| Strong | Correct | Weak | Correct |
|---|---|---|---|
| Blood relations, seen and harder | 50/50 | Letter codes, harder | 1/25 |
| Directions, seen and harder | 50/50 | Lamp switches, unseen | 3/25 |
| Arithmetic, harder | 25/25 | Calendar and time, harder | 8/25 |
| Boats, unseen | 24/25 | Seating, harder | 11/25 |

- **Letter codes.** Our training solutions name the right rule at once and do not show how to find it. The model learned to guess a rule and then write "This matches" when it does not.
- **Calendar and time.** The method is usually right, but a long sum done in one step goes wrong, for example 05:45 + 189 minutes = 08:14 instead of 08:54.
- **Seating and scheduling.** The model loses track of which places are still free.
- **Limit of voting.** At least one of the 10 answers is right on 499 of 600 puzzles (83%). Better voting alone cannot pass that.

The next step would be worked solutions that show the search and split sums into small steps.

## 5. Compute and reproducibility

| Item | Value |
|---|---|
| Main training | 5.33 GPU hours, one RTX 5050 Laptop GPU (8 GB) |
| Interruption | One GPU driver error at step 4,184; continued from checkpoint 4,000 |
| Kaggle T4, training check | 60 steps without errors, 5.1 seconds per step |
| Kaggle T4, full training | About 6.8 hours, estimated from those 60 steps |
| Kaggle T4, trained model | 86 puzzles, 1 answer each: 0.555, against 0.539 on our GPU |
| Inference, 2,000 puzzles offline | 55 minutes on our GPU, all answered, `validate.py` prints VALID |

Two different GPUs do not give identical weights, so scores should be compared, not hashes. The repository contains the data, generators, seeds, logs and SHA-256 hashes.

**Models and tools used:** Qwen3-1.7B, Qwen3.5-2B (comparison only), Reasoning Gym 0.1.25 (questions for the self-written solutions), and Claude by Anthropic, which wrote most of the code, generators and documentation with us.
