# ai-eyechart

An eye test for AI. It shows rings with a gap, smaller and smaller, and asks where the gap is.

<img src="chart.png" width="480" alt="An eye chart with 12 rows of rings. Each ring has a gap on one side.">

```
claude-haiku-5-5: eyesight 0.25 (20/81)
It can read a ring of 10 pixels in a picture of 1024 x 1024.

claude-opus-5-6: eyesight 0.50 (20/40)
It can read a ring of 5 pixels in a picture of 1024 x 1024.
```

## Try it with your AI

One Python file, nothing to install. Python 3.9 or later. (On Windows: `curl.exe` and `py`.)

```
curl -O https://raw.githubusercontent.com/neconeco0306/ai-eyechart/main/eyechart.py
python3 eyechart.py --claude opus
```

- `--claude NAME`: Claude Code, with your login
- `--codex`: Codex CLI, with your login
- `--url http://localhost:11434/v1 --model NAME`: any OpenAI-compatible server and a model that reads images. The key is read from `OPENAI_API_KEY`
- `--me`: you. Look at the chart and type what you see

One test is 3 charts, so 3 requests. The charts are new every time, and the program knows the right answers.

## Results

Right answers out of 48, from 6 charts in two separate tests (December 2026):

| Ring | Haiku 5.5 | Opus 5.6 |
|---|---|---|
| 80 px | 48 | 48 |
| 50 px | 48 | 48 |
| 32 px | 43 | 48 |
| 21 px | 44 | 48 |
| 16 px | 45 | 48 |
| 13 px | 38 | 48 |
| 10 px | **37** | 48 |
| 8 px | 28 | 48 |
| 6 px | 17 | 48 |
| 5 px | 19 | **43** |
| 4 px | 16 | 28 |
| 3 px | 13 | 14 |

Guessing gives 12. Bold is the smallest ring that counts as read. Both tests gave the same result for each model. Both models gave an answer for every ring, because the prompt asks them to guess.

What this means for you: if you give a screenshot to an AI, small details can be too small for it. Zoom in or crop first.

## How it counts

- A row counts as read when at least 5 of 8 answers are right (15 of 24 with 3 charts). One failed row above it is allowed. A model that only guesses passes some row in about 5% of tests with 1 chart, and in 0.03% with 3 charts.
- Another test can give one row more or less. Haiku at 8 px is close to the line: it is better than guessing, but it did not pass.
- An answer without all 12 rows is an error, not a bad eye.
- The gap is a fifth of the ring, as in the real test (the Landolt C).
- The eyesight number imagines the picture 30 cm wide, seen from 50 cm. An AI has no distance to the screen, so **the number is for fun. The pixels are the real result.**
- Services make big pictures smaller before the model sees them, and some do it at 1024 pixels too. The test measures the service and the model together.
- `--claude` turns off all tools, so the model cannot zoom or run a program. `--codex` turns off the shell and the web. With `--url`, the server decides.
- I have run it with Claude Code and a test server. `--codex` has not been run on a real chart yet. Please tell me if it fails.

Your result with another model is welcome as an issue. `--json FILE` saves everything.

**New:** [When an AI says "no idea", does it really have none?](no-idea/README.md) Five tests with charts like these, 1,320 conversations.

Related: [Orientation Reading by Production Vision-Language Models on Optotype Charts](https://arxiv.org/abs/2607.16595) (Wasif, Sandhu and Hu, 2026) tests four chat services with a different eye chart, the tumbling E.

I built this with an AI assistant (Claude Code). MIT license.

---

**日本語**: AIの視力検査です。切れ目のある輪をだんだん小さくして、切れ目の向きを答えさせます。Haiku 5.5 は10ピクセル、Opus 5.6 は5ピクセルの輪まで読めました。画面の写真を渡す時は、小さい所を拡大してからがおすすめです。視力の数字は遊びで、ピクセルの方が本当の結果です。
