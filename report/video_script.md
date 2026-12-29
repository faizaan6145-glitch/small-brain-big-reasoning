# Video script, 3:00

Record the screen and read the right column aloud. Speak slowly.

| Time | Show on screen | Say |
|---|---|---|
| 0:00 – 0:20 | README title | Hi, we are team Zentrixx. Big AI models can solve logic puzzles, but they need huge computers. We asked: how well can a small model reason? Ours has 1.7 billion parameters, and we trained it on one laptop. |
| 0:20 – 0:45 | A puzzle from `data/dev.jsonl` | Here is a typical puzzle: who sits where, or what a code word means. The model must write its reasoning and end with an answer line. It gets no calculator, no solver and no internet. |
| 0:45 – 1:20 | The `generators` folder, then the training data table in the report | We started with the 50,000 given puzzles. A model trained only on familiar puzzles can get worse on new ones. So we built 24 new puzzle types and harder versions, about 21,000 puzzles, and checked the answers with code. We also added 5,000 solutions the model wrote itself and got right. |
| 1:20 – 1:55 | The "Two minds" steps in the report | Our special idea is called two minds. The trained mind answers five times. If its answers disagree, the untrained mind answers too, and they vote. It is one set of weights used in two ways, so we stay under the two billion limit. |
| 1:55 – 2:25 | Results table in the README | On our test of 600 puzzles, the untrained model scores 0.38. After training, one answer gives 0.59. With two minds it reaches 0.71. On puzzle types it never saw, it goes from 52 to 69 percent. |
| 2:25 – 2:45 | Kaggle notebook with VALID and ALL DONE | Anyone can check our work. The model and the training both run on a free Kaggle GPU, and the code, data and logs are in our repository. |
| 2:45 – 3:00 | Error table in the report | It is not perfect. Hard letter codes are still its weakest point, and we know why. That is our next step. Thank you for watching. |
