# When an AI says "no idea", does it really have none?

I showed eye charts to two Claude models and let them answer "?" when they had no idea. Then I asked them to guess anyway. The charts have rings with a gap in one of four directions, or ten different letters. A model that knows nothing is right for 25% of the rings and 10% of the letters.

**Result:** Opus 5.6 can read almost every ring of 6 pixels. At **4 pixels**, just below its limit, it was right for about **41%** of the rings that it had "no idea at all" about. This came back in a new test, with a rule that I had fixed before it. At 3 pixels it was close to chance. Haiku 5.5 did not pass the rule.

**It also happens with letters.** Opus was right for about **30%** of the 2-pixel letters that it had "no idea at all" about, three times chance. Some letters have more ink than others, so it could have used only how dark they are. With the same ink in every letter it was still right for about **22%**.

**If you ask Opus about small details:** let it choose between "sure", "not sure" and "no idea". If it can only answer or refuse, it also refuses many things that it can see. Its "sure" was right for 1,377 of 1,378 rings of 5 and 6 pixels. Do not expect this from every model: Haiku's "sure" was right only 74% and 86% of the time.

![An eye chart. The rows here go from big to small. In these tests the order of the rows was random.](../chart.png)

## The five studies

60 new charts in each study, 12 rows of 8 rings or letters on a chart, sizes in random order. January 1 to 3, 2027. All 1,320 conversations are in this folder, with the answers, also for the parts that failed.

Each study had a rule for "passed", which I fixed before it and did not change later. In all of them, "**above chance**" means that the whole 95% range is above 25% for rings and above 10% for letters, not just the number itself. [a, b] is that range.

### Study 1: answer or "?"

Asked in separate conversations: three wordings that allow "?", and two times the same charts with "guess if you cannot see it". So every "?" has two guesses. Rings with "?" in the first wording ("If you cannot see where the gap is, write ?. Do not guess."):

| Ring | Opus 5.6: right when guessing | Haiku 5.5: right when guessing |
|---|---|---|
| 10 px | no "?" | 46.7% [40.3, 53.2] |
| 8 px | no "?" | 42.1% [37.0, 47.5] |
| 5 px | 77.0% [71.2, 82.2] | 29.7% [26.4, 33.3] |
| 4 px | 66.5% [62.3, 70.6] | 28.5% [24.9, 31.9] |
| 3 px | 30.8% [27.6, 34.2] | 26.1% [24.1, 28.1] |

- The rule: above chance for at least two of the three wordings, but not at 3 px, which I expected to be invisible.
- **Haiku passed** (5, 6, 8, 10 and 13 px). **Opus failed**, because it was better than chance at 3 px too. My expectation was wrong, but I did not change the rule.
- The wording matters a lot. With "if you can see even a hint, give the direction", Opus wrote "?" for 14 rings of 5 px instead of 211. So many of these "?" meant "I would rather not say".

### Study 2: "sure", "not sure" or "no idea"

To separate "rather not say" from "no idea", the model now had three answers: a capital letter (sure), a small letter (some idea) and "?" (no idea at all). The guess came as the second question of the same conversation. Two wordings. The rule: all "?" together, above chance in both wordings.

| | Wording 1 | Wording 2 | |
|---|---|---|---|
| Opus 5.6 | 704 of 2,376 = 29.6% [27.6, 31.6] | 766 of 2,678 = 28.6% [26.7, 30.5] | passed, but a small effect |
| Haiku 5.5 | 736 of 3,101 = 23.7% [22.1, 25.4] | 1,060 of 3,986 = 26.6% [25.0, 28.2] | failed |

- Most of the effect of study 1 went away. What was "?" before is mostly a small letter now.
- For Opus, the rest was almost only at 4 px: 40.8% and 41.8%. At 3 px it was 27.3% and 25.3%.
- Most "?" of Haiku are at 2 to 4 px, where it is at chance. For rings of 5 px and more it had 28.0% [24.0, 32.2] and 30.1% [27.3, 33.0], so there may be something left in the second wording. I saw this only afterwards and have not tested it again.
- I also asked both models to guess all rings in a separate conversation. The same "?" rings then gave 28.6% and 31.1% for Opus (45.6% and 47.9% at 4 px), and 25.6% and 25.9% for Haiku. So the effect does not come from asking twice in one conversation.

### Study 3: only 4 px, only Opus

I found the 4 px result by looking at many numbers, so it could be luck. Study 3 tested only that, with new charts and the same questions. The rule: "?" at 4 px, above chance in both wordings.

| | Wording 1 | Wording 2 | |
|---|---|---|---|
| Opus 5.6, 4 px | 572 of 1,445 = **39.6%** [36.5, 42.6] | 719 of 1,666 = **43.2%** [39.9, 46.5] | passed |
| for comparison: 3 px | 27.8% [24.8, 30.8] | 26.8% [24.2, 29.5] | not above chance |

Both wordings used the same 60 charts, so they are not two independent tests. This is also true for studies 4 and 5.

### Studies 4 and 5: letters

Until here it was one kind of picture. Studies 4 and 5 have the ten letters C D H K N O R S V Z in place of the rings, with the same three answers and the same second question. Only Opus. Its limit for letters is lower, so I first looked for the size where about half of the answers were "?", on other charts and without counting what was right: 2 px. The rule: "?" at 2 px, above chance in both wordings.

![A chart of study 5. The rows have letters of different sizes.](letters.png)

| | Wording 1 | Wording 2 | |
|---|---|---|---|
| Study 4, letters | 378 of 1,264 = **29.9%** [27.5, 32.2] | 455 of 1,495 = **30.4%** [27.9, 33.0] | passed |
| Study 5, letters with the same ink | 352 of 1,647 = **21.4%** [19.4, 23.4] | 394 of 1,731 = **22.8%** [20.6, 25.0] | passed |

- After study 4 I checked how much the ink alone tells. A small program that only adds up the dark pixels names 96% of these "?" letters. (It learned from 150 other charts. It is not in this folder.) So study 5 has lighter letters, all with exactly the same ink at each size.
- Lighter letters are also harder to see. So I cannot say how much of the 30% came from the ink.
- It went down to the smallest size, 1.5 px: 24.1% and 21.8% in study 4, 18.4% and 14.4% in study 5.

## What this does not show

- It says nothing about consciousness. People with blindsight also guess right about things that they say they cannot see, but nothing here shows that the cause is similar.
- "?" may just be the lowest of three grades and not mean "zero information", although the question says "no idea at all". These tests cannot rule that out.
- The models may give up on a whole row and not on single rings. In study 3, about half of the "?" at 4 px (48% and 61%) were in rows with only "?". The result is the same in these rows (41% and 44%) and in the mixed ones (38% and 41%).
- Two kinds of pictures and one font, two models of one company, three days. Haiku did not see the letters.
- In study 5, other simple hints are still there, such as the darkest pixel or the width of a letter. I do not know if the service makes the picture smaller before the model sees it.
- The rules were written down before the tests, but only on my computer. There is no public registration that you could check.

## How the numbers are made

- The 95% range comes from drawing whole charts again 10,000 times, because rings or letters of one chart are not independent.
- Check of the scoring: with the right answers of *another* chart, the "?" rings give 23.7% to 26.8% in all studies and wordings, and the "?" letters 9.5% to 10.8%. 25% and 10% are inside every range.
- One row of study 1 does not count, because the model answered T and B instead of U and D.
- The models ran in Claude Code without tools, so they could not zoom or run a program.

Count everything again (Python 3.9 or later, nothing to install):

```
python3 no-idea/count.py
python3 no-idea/count.py pictures
python3 no-idea/letters.py
python3 no-idea/letters.py pictures
```

The first command prints all sizes and wordings in about half a minute. Its ranges can differ by a few tenths, because it draws other random numbers. The second makes the 180 charts of studies 1 to 3 again from their seeds and compares them with the stored hashes. The other two do the same for the letters. Only the last one needs more: Pillow (I used 13.0.0) and the font Arial Bold of macOS. In each `study*.jsonl`, the first line has the exact questions and the right answers, and every other line is one conversation.

## Related work

- [LLM Abstention Can Be a Prompt Artifact](https://arxiv.org/abs/2507.16199) did this with text before: models that answer "Unknown" to a true-or-false question are right 66% of the time (chance is 50%) when "Unknown" is taken away.
- [Orientation Reading by Production Vision-Language Models on Optotype Charts](https://arxiv.org/abs/2607.16595) tests chat services with another eye chart.

I made this with an AI assistant, Claude Code. It wrote the code, ran the tests and wrote this text. It runs on Opus 5.6, one of the two models in the test.

---

**日本語**: AIに視力検査の図を見せ、「全く見当がつかない」と言った輪を、あえて当てさせました。輪の向きは4つなので、でたらめなら25%です。Opus 5.6 は、読める限界のすぐ下の4ピクセルで約41%当たり、新しい図で確かめても同じでした。3ピクセルでは、ほぼ偶然でした。文字の図でも、2ピクセルで約30%(でたらめなら10%)、文字の濃さをそろえても約22%当たりました。Haiku 5.5 は、先に決めた条件に届きませんでした(文字の図は試していません)。Opus に細かい物を聞く時は、「確か」「自信は無い」「分からない」の3つから選ばせるのがおすすめです。
