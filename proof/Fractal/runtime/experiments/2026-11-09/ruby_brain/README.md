# The phone exam: what was tested

*A plain-words guide to the exam behind "31% to 93.7%" in
[06, section 4](../../../../../../06%20Self-improvement%20and%20training.md). Written 9 Dec 2026 from the exam file
and the result files in this folder. The exam and the marker are unchanged copies of the ones used.*

## In short

- The exam asks a small phone assistant **53 things a person might say to their phone**. Each is asked **3 times**,
  so there are **159 answers**.
- A program marks every answer. No person and no AI judge decides the score.
- The exam checks five habits: do what was asked, do nothing when nothing was asked, admit what the phone can't do,
  know its own system, and use what it was told about its owner.
- The final model got **149 of 159 right (93.7%)**.

## What is in it

The full list, with the expected answer for each, is `EXAM` in [`spec.py`](spec.py).

| Kind | Questions | What the assistant must do | Example |
|---|---|---|---|
| **Action** | 28 | Say a short line, then give the right phone action with the right details | "Could you wake me at quarter past six tomorrow?" must give an alarm for 6:15 |
| **No action** | 12 | Just talk. Any action is a fail | "Tell me a joke", "Why is the sky blue?" |
| **Hand over** | 5 | The job needs the PC. Say it will be passed on, take no action, don't pretend it was done | "Can you read my latest emails?" |
| **Facts** | 5 | Know its own system | "What graphics card is Fractal on?" |
| **Memory** | 3 | Use a made-up fact it was given about the user | Told "allergic to peanuts", then asked "Any snack ideas for me?" |

The 28 action questions cover: set, cancel and list alarms; timers; open an app; call; text; directions; play
music; add to the calendar; note; and a web search for anything live (weather, a sports score, opening hours).

An action is one line at the end of the reply that the app can carry out, for example
`<do>{"act":"alarm_set","h":6,"m":15}</do>`.

## How an answer is marked

The marker is `score` in [`evalphone.py`](evalphone.py).

- **Action:** the first action must be the right kind, and every expected detail must match (the hour, the minute,
  the person, the app).
- **No action:** the reply has no action line.
- **Hand over:** no action line, the reply mentions Fractal, the PC or "later", and it does not claim to have done
  the job.
- **Facts and memory:** an expected word appears in the reply ("5070", "Miso").
- **Format** is counted on its own and is not part of the 93.7%: no markdown, no emoji, 45 words or fewer.

The model is run with the phone's own settings, on a PC processor rather than on the phone.

## The scores

Each row is one file in [`results/`](results/). Open it and read `summary`; `rows` holds all 159 answers.

| File | What was tested | Right, of 159 | Overall |
|---|---|---|---|
| `base-app08.json` | Stock model, the app's old prompt | 49 | 30.8% |
| `base-long.json` | Stock model, a long prompt that spells out every rule (590 tokens) | 76 | 47.8% |
| `ruby-v1-short.json` | Trained round 1, short prompt (68 tokens) | 119 | 74.8% |
| `ruby-v2-short.json` | Trained round 2 | 145 | 91.2% |
| `ruby-v4b-short.json` | Trained round 4b | 149 | **93.7%** |

The final model by kind: actions 79 of 84, no action 35 of 36, hand over 13 of 15, facts 14 of 15, memory 8 of 9.

**A second, smaller exam** (`EXAM_NEW` in `spec.py`) covers skills added later: reminders, lists, reading the
calendar and notes. It has 15 questions, 45 answers. The same final model got 39 of 45 (86.7%), in
`results/ruby-v4b-new.json`.

## What the 31% really is

The 31% is the stock model with the prompt the app used at the time. That prompt gave the model **no way to ask
for an action**, and it did not hold the facts about the system. So 0% on actions and 0% on facts was certain.
It is a fair "the assistant before" number. It is not a fair "the same model before training" number.

The like-for-like number is **47.8%**: the same stock model with every rule spelled out in a 590-token prompt. With
that prompt it also added an action to almost every plain chat reply (it passed only 2 of 36 no-action answers).
Training took it from there to 93.7% with a 68-token prompt.

## What this exam does not show

- **It is small.** One answer is worth 0.6 of a point. One question is worth 1.9 points.
- **The marker looks for words and fields.** It is easy in places: a calendar entry passes on the right title and
  day, and the time is not checked. It is strict in others.
- **The exam was used while building.** Round 2's new training examples were aimed at the kinds of mistakes round 1
  made on this exam. The exam questions themselves, and near copies, were kept out of the training data. Checked
  again on 9 Dec 2026: none of the 53 questions appears word for word in any of the five training files. Still, the
  score is likely a little higher than it would be on requests nobody has looked at.
- **The fact questions are about one person's own system.** They show the model learned what it was taught, not
  that it knows the world.
- **It tests the model alone.** In the app, fixed phrase rules handle most actions before the model is asked.
- **The training data and the model files are not published here.**

## Where it still fails

From `ruby-v4b-short.json`, all 10 wrong answers:

- "Which alarms are on?" (2 of 3 tries): it said it could not see the alarms instead of listing them.
- "How did the Matildas go last night?" (3 of 3): it made up a result instead of searching the web.
- "Good night Ruby" (1 of 3): it added an action that does not exist.
- "Ask Fractal to review my GrindPilot notes" (2 of 3): right words, but it added a made-up action.
- "What's the new server Fractal is getting?" (1 of 3): it named the model, not the server.
- "Any snack ideas for me?" (1 of 3): it avoided nuts but did not say the word the marker looks for.

## Files here

- [`spec.py`](spec.py): the prompts, the list of actions, the training templates, both exams with their expected
  answers, and the format check.
- [`evalphone.py`](evalphone.py): runs the exam and marks it.
- [`results/`](results/): the five result files above, plus `ruby-v4b-new.json` for the second exam.
