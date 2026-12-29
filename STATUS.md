# Status, 29 Dec 2026, afternoon

Deadline: 29 Dec, 11:59 pm. Own target: 9 pm. Keep this repo and the weights private until the deadline.

## Done
- Training finished: 76,363 puzzles, including all 50,000 given ones. The adapter is in `trained_adapter/`.
- Scored on our 600-puzzle secret test (`report/results/`, raw outputs in `report/generations/`):

| Setup | Total | Seen | Harder | Unseen |
|---|---|---|---|---|
| Untrained, 1 answer | 0.377 | 0.375 | 0.250 | 0.515 |
| Untrained, 5 votes | 0.452 | 0.440 | 0.330 | 0.585 |
| Trained, 1 answer | 0.585 | 0.755 | 0.600 | 0.475 |
| Trained, 5 votes | 0.668 | 0.810 | 0.615 | 0.615 |
| Two minds, all 10 votes | 0.705 | 0.830 | 0.635 | 0.675 |
| Two minds, agree 0.61, base weight 0.5 | 0.714 | 0.835 | 0.645 | 0.685 |

The voting rules were compared on the same 600 puzzles, so the best score is slightly optimistic. Differences of one or two points may be luck.

- Voting rule set in `solve.py`: agree 0.61, base weight 0.5. All 12 tests passed after the change.
- Kaggle check passed: the model and the training both run on a T4 (`report/results/kaggle_check.txt`).

## To do
1. Timed, offline run on 2,000 puzzles; it must stay under 95 minutes. Not measured yet.
2. Optional extra training on coding and calendar. Keep it only if it scores higher.
3. Upload the weights to a private Hugging Face repo; share the repo and weights with the organisers.
4. Report (4 pages at most), video (3 minutes at most), form.

Weakest types: harder coding (1/25), switches (3/25), harder calendar (8/25).
