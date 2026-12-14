# Quartz: an always-on AI worker on a mini PC's built-in graphics

*A project write-up, in the same form as the topic files: what was built, how, the proof, and what is not done.
Built 13 and 14 Dec 2026. Public version written 14 Dec 2026 from the project's own record; machine names,
addresses, ports and keys are left out on purpose.*

## In short

- **What it is.** A third machine in the family: a small media-server PC with no graphics card of its own, running
  a 20B open model (gpt-oss-20b) all day as a background worker. The bigger AIs hand it long jobs.
- **Speed.** About 30 tokens a second for writing, on the processor's built-in graphics.
- **The setting that mattered.** The limit on how much main memory the graphics may borrow, not the amount of RAM,
  decided what fitted. Raising it made long work 2.8× faster.
- **The bug that mattered.** The model kept crashing on long tool-using tasks. The cause was not the model: the
  client was sending back the model's tool calls without its reasoning. A small Rust program in front of the model
  puts the reasoning back.
- **How good it is.** Close to the main 27B model on Rust code (137 of 156 against 142), far behind on a hard general
  exam (10 of 26 against 21).
- **Status.** Running and taking jobs. Not yet trained for its job; the scores above are the baseline it must beat.

## Why build it

The main PC's one graphics card is shared with games and with the main model, so long jobs wait. A mini PC that is
already on all day can take them, if a useful model fits on it. gpt-oss-20b is a mixture-of-experts model: it uses
only about 3.6B of its 21B weights for each word, which makes it light enough for a chip that shares the main memory.

## The machine

A mini PC with a Ryzen 7 PRO 6850H, its built-in Radeon 680M graphics, and 22 GB of RAM, on Linux. The model file is
11.28 GiB. It runs on llama.cpp's Vulkan build, as a service that starts at boot, answers only on the machine itself,
and needs a key.

## What was measured

**1. Where to put the model.** Three repeats each, 512-token prompt, 128 tokens written:

| Fit | Reading (tok/s) | Writing (tok/s) |
|---|---|---|
| All on the graphics | 386 | **29.9** |
| 4 expert layers on the processor | 376 | 23.2 |
| 8 on the processor | 368 | 20.3 |
| 12 on the processor | 362 | 17.7 |

**2. The memory the graphics may borrow.** By default the graphics could borrow 11.6 GB of main memory, and the model
alone is 11.28 GiB. At 16,000 tokens of context or more the server crashed ("device lost"). Moving layers to the
processor did not help: the borrowed memory stayed full and only the speed dropped. The owner raised the limit to
14 GB. On a 35,581-token prompt:

| Setup | Writing (tok/s) |
|---|---|
| 64k context, context memory kept in RAM | 7.6 |
| **64k context, all on the graphics** | **21.6** |
| 128k context, all on the graphics | crashed |

Loading the file with direct I/O, so that Linux keeps no second copy of it in its cache, cut the server's own memory
from 6.4 GB (plus 7.8 GB in swap) to 193 MB at the same writing speed.

**3. The crash on long tasks.** On long tool-using tasks the model sometimes wrote a broken header, and the server
refused the whole answer. Every hard-exam run stopped within 3 tasks.

1. First try: ask again with a new seed, up to 3 times, and save every prompt that failed. Not enough: one long
   prompt failed 4 times in a row.
2. The saved prompts showed the cause. In a chain of tool calls, the client sent back only the calls. This model
   expects its own reasoning back with each step.
3. The fix: the program in front of the model remembers each answer's reasoning and puts it back when a later request
   leaves it out.

Replaying a saved failure: sent as it was, 2 of 2 failed; with the reasoning put back, 2 of 2 gave a proper tool
call. On the next full hard exam the reasoning was put back 181 times and one failure was logged.

**4. The baseline.** The same exams the main model sits, run over a tunnel so the main PC's card stays free:

| Exam | Quartz (20B, built-in graphics) | Main model (27B, 16 GB card) |
|---|---|---|
| Hard general exam, 26 tasks with hidden tests | **10** | 21 |
| Rust exam, one answer, 156 problems | **132** | not run this way |
| Rust exam with the compiler-error loop, 156 problems | **137** | 142 |

Task by task on the hard exam against the main model: 3 fixed, 14 broken (sign test p = 0.013). It is weakest at
following a brief, knowing its limits, and multi-step work.

**5. Taking jobs.** A worker loops each job: work, check, review, until it passes or runs out of rounds. It saves its
state after every round. Four live checks, one at a time:

| Check | Result |
|---|---|
| A research job | A cited report was written. It cited a standard that a newer one has replaced |
| A coding job with a test command | The tests passed in round 3, and pass when run again |
| Restart the machine's service mid-job | The job carried on from the saved round and finished |
| Approvals switched off | The job stopped in 32 s with "approval needed", and no file was written |

## Proof

- **Exam results** are in this repository's `proof/` folder: `Fractal/exam-kit/results/general-hard/q0h.jsonl`
  (Quartz) and `h0.jsonl` (main model), where you count `"pass":true`; and
  `Fractal/exam-kit/results/r0Q-quartz.jsonl`, `r1Q-quartz.jsonl` and `r1.jsonl` (main model), where you count
  `"verdict": "pass"`. Recounted for this version: 10, 21, 132, 137, 142.
- **Tests:** the program in front of the model 8, the worker 13, the node 36, the main PC's side 13, all passing.
- **What you cannot check here.** The speed tables, the replayed failure and the four live checks are from the
  project record of 13 and 14 Dec 2026. The code and the logs stay on my machines.

## Not yet done

- No training. The plan is to train it on its own job and require it to beat the baseline above, with the same
  paired test.
- The worker's own reviewer never said "pass", even when the check command passed. It is too strict or misreads its
  prompt.
- One memory kill happened when two exams, a job and builds ran together, so jobs now run one at a time.
- A 128k context does not fit.

## The idea behind it

- Measure each fit instead of guessing: [01 Local inference on consumer GPUs](01%20Local%20inference%20on%20consumer%20GPUs.md).
- Read the failure before treating it. A retry only hid this one:
  [02 Measuring AI systems](02%20Measuring%20AI%20systems.md), section 12, records the same lesson on another fault.
- Models that use a few experts per word, and which machine suits which model:
  [12 Experts, routers and hardware tiers](12%20Experts%2C%20routers%20and%20hardware%20tiers.md).
- One protocol for every machine, and a fixed job list instead of a remote shell:
  [11 Several AIs on several machines](11%20Several%20AIs%20on%20several%20machines.md).

## References

- OpenAI, gpt-oss-20b model card and the "harmony" response format notes (the model writes its reasoning in a
  separate channel)
- llama.cpp (the inference engine; Vulkan build), github.com/ggml-org/llama.cpp
- Cassano et al., *MultiPL-E*, arXiv 2208.08227 (the source of the 156 Rust problems)
