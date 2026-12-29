# Video script, about 3:30

Record the screen and read the right column aloud at a calm, normal pace.

| Time | Show on screen | Say |
|---|---|---|
| 0:00 – 0:25 | README title | Hi, we are team Zentrixx, and this is Small Brain, Big Reasoning. Big AI models can solve logic puzzles, but they need huge computers. We asked a simple question: how well can a small model reason? Ours has 1.7 billion parameters, and we trained it on a single laptop. |
| 0:25 – 0:50 | A puzzle from `data/dev.jsonl` | Here is a typical puzzle. It could be about who sits where, what day it is, or what a code word means. The model must write out its reasoning and finish with an answer line. It gets no calculator, no solver and no internet. |
| 0:50 – 1:30 | The `generators` folder, then the training data table in the report | We started with the 50,000 puzzles we were given. But a model trained only on familiar puzzles can get worse on new ones. We saw this ourselves in an early test. So we built 24 new puzzle types and harder versions of the original ones. That gave us about 21,000 extra puzzles, all with answers worked out by code. We also added 5,000 solutions that the model wrote itself and got right. |
| 1:30 – 2:10 | The "Two minds" steps in the report | Our special idea is called two minds. The trained mind answers every puzzle five times. If its answers mostly agree, we keep that answer. If they disagree, the untrained mind answers five times too, and they all vote. Why does this help? The trained mind is better at familiar puzzles, and the untrained mind helps with new ones. It is one set of weights used in two ways, so we stay under the two billion limit. |
| 2:10 – 2:45 | Results table in the README | Now the results, on our own test of 600 puzzles. The untrained model scores 0.38. After training, a single answer scores 0.59. With two minds, it reaches 0.71. On puzzle types it never saw in training, it goes from 52 percent to 69 percent. |
| 2:45 – 3:05 | Kaggle notebook with VALID and ALL DONE | Anyone can check our work. The trained model and the training code both run on a free Kaggle GPU. The code, data and logs are all in our repository. |
| 3:05 – 3:30 | Error table in the report | It is not perfect. Hard letter codes are still its weakest point. We found out why: it guesses the rule instead of testing it. Teaching it to test each rule is our next step. So, a small brain can do big reasoning. Thank you for watching. |
