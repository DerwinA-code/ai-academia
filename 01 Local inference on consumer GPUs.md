# 01 Local inference on consumer GPUs

Running large language models on one home PC. Main source: Fractal's academia, Parts 1, 3.7–3.12, 3.19, 7
(`E:\Fractal AI project\docs\ACADEMIA.md`).

---

## 1. Speed is bytes per token

**The single most useful formula.** To write one token, the model reads all of its weights once. So:

```
top writing speed (tok/s)  ≈  memory bandwidth where the weights live  ÷  size of the weights
```

| Where the weights are read from | Bandwidth | Top speed for a 13.3 GB model |
|---|---|---|
| RTX 5070 Ti VRAM (GDDR7) | 896 GB/s (spec) | ~67 tok/s; **measured 50.8**, about 76 % of the limit |
| System RAM (dual-channel DDR5) | ~60–90 GB/s | ~5–7 tok/s |
| NVMe drive, simple single-thread read | 1.2 GB/s (measured) | ~0.09 tok/s, ~11 s per token |

It explains, in one line:
- why anything that spills out of VRAM is 3–4× slower;
- why 4-bit weights are fast (fewer bytes per token);
- why speculative decoding helps (several tokens per read of the weights);
- why batching many prompts raises throughput (prompts share one read of the weights);
- why "70B on a 4 GB card" tools are seconds per token (section 7).

**How we know.**
- The formula and the "spills are 3–4× slower" rule: our own measurements, Fractal academia 1.3 (the GPU memory budget) and 3.7 (the spill bug, 50 → 17 tok/s).
- 896 GB/s for the RTX 5070 Ti: outside source, "NVIDIA CUDA 13 release notes (Volta removed); RTX 5070 Ti spec (896 GB/s)" (status R / S).
- Measured 50.8 tok/s for the 13.3 GB model: Fractal academia 3.12; results `Fractal\runtime\experiments\2026-11-07\kv4\results.json`.
- 1.2 GB/s NVMe read: Fractal academia 3.19 (a simple single-thread read, 8 Nov); result file not kept.
- System RAM at ~60–90 GB/s: an estimate; source not recorded.
- The "70B on a 4 GB card" point: section 7 of this file (AirLLM, "lyogavin/airllm (README) and its 2023 blog post").

**Proof.**
- Results: `Fractal\runtime\experiments\2026-11-07\kv4\results.json`, server log `Fractal\runtime\experiments\2026-11-07\kv4\server-q4_0-36864.log`
- Code: `Fractal\runtime\experiments\tests\kv4_bench.py`
- Not kept: the 8 Nov drive-read timing.

**The idea behind it:** [Quantisation and the VRAM budget](https://derwina-code.github.io/ai-academia/Study%20hub.html#vram), [The KV cache](https://derwina-code.github.io/ai-academia/Study%20hub.html#kv)


## 2. The VRAM budget

```
weights + KV cache (per token × context) + compute buffer (grows with batch size) + other apps + margin  ≤  VRAM
```

If it doesn't fit, llama.cpp moves layers or buffers to system RAM. It still works, but writing speed drops 3–4×
(seen many times: 50 → 13–17 tok/s).

**Measured lessons:**
- **"Slow" usually means "something spilled".** After games, speed stayed at 17 tok/s. The server log said
  "projected to be short by 857 MiB … loading anyway": the default batch of 512 needed a compute buffer that didn't
  fit beside ~1.8 GB held by Windows, Discord and the browser. **`ubatch-size = 384` restored 44.5 tok/s**, with
  prompt reading just as fast (~1,600 tok/s). Read the server log before blaming the model.
- **The largest context that fits on paper is not the fastest.** Left to llama.cpp's `--fit`, the 27B took 40K context
  and spilled (30 tok/s). Capping the context gave 50 tok/s.
- **Other apps hold VRAM.** A running game or Discord cut speed to 10–28 tok/s. Benchmarks must refuse to run while
  other GPU apps are open.
- **Side features cost context.** Putting the vision projector on the GPU forced the context down to 12K and speed to
  38 tok/s. On the CPU, the main model kept 47–50 tok/s.

**How we know.**
- The budget inequality and the 50 → 13–17 tok/s spills: Fractal academia 1.3.
- The 857 MiB spill after games and `ubatch-size = 384` restoring 44.5 tok/s (prompt reading ~1,600 tok/s): Fractal academia 3.7 (5 Nov); result file not kept.
- `--fit` taking 40K context and spilling (30 tok/s), capped context 50 tok/s: Fractal academia 3.8; result file not kept.
- Other apps cutting speed to 10–28 tok/s: Fractal academia 2.2, rule 1; result file not kept.
- Vision projector on the GPU forcing 12K and 38 tok/s, CPU keeping 47–50: Fractal academia 3.10; result file not kept.

**Proof.**
- Code: `Fractal\fractal\hardware.py`, `Fractal\fractal\gguf.py` (the fit estimate), `Fractal\runtime\models.ini` (the settings as now set)
- Not kept: the 5 Nov hub log with the "short by 857 MiB" line; the 40K and vision-projector speed runs.

**The idea behind it:** [Quantisation and the VRAM budget](https://derwina-code.github.io/ai-academia/Study%20hub.html#vram), [The KV cache](https://derwina-code.github.io/ai-academia/Study%20hub.html#kv)


## 3. Quantisation

- **Weights:** GGUF quantisations let a 27B model (about 54 GB at 16-bit) fit in ~13–15 GB. IQ4_XS is about
  4.25 bits per weight.
- **KV cache:** can also be quantised. `q8_0` is ~8.5 bits per number, `q4_0` ~4.5.
- **Measured, 4-bit KV on Qwen3.8-27B:**

| Cache | Context | Writing speed | Facts recalled at 15K | at 30K | VRAM |
|---|---|---|---|---|---|
| q8_0 | 20,480 | 50.8 | 12/12 | (doesn't fit) | 14.5 GB |
| **q4_0** | **36,864** | **50.8** | 12/12 | **12/12** | 14.6 GB |

  The arithmetic: 20,480 × 8.5 ≈ 36,864 × 4.5, so the 4-bit cache gives ~1.8× the context in the same memory with no
  measured loss in recall. KIVI (arXiv 2402.02750) showed low-bit KV keeps quality; this confirms it for a hybrid
  model. **Adopted.**
- **Duplicate tied weights waste space.** A merged fine-tune saved `lm_head` as a copy of the embeddings, and the
  converter stored both (+175 MB, and embeddings at Q4_0 instead of Q6_K). Dropping the identical copy restored the
  intended layout. Check file sizes after any merge.

**How we know.**
- Bits per weight for IQ4_XS, q8_0 and q4_0: general GGUF background, Fractal academia 1.2; outside source not named in References.
- The 4-bit KV table (context, speed, 12/12 facts at 15K and 30K, VRAM): our own measurement, Fractal academia 3.12; results `Fractal\runtime\experiments\2026-11-07\kv4\results.json`.
- Low-bit KV keeps quality: outside source, "Liu et al. *KIVI*, arXiv 2402.02750".
- Duplicate tied weights (+175 MB, embeddings at Q4_0 instead of Q6_K): Fractal academia 3.24; the same fault found again in Ruby academia 3.9 (`Ruby\docs\research\2026-11-12\ruby_weights`).

**Proof.**
- Results: `Fractal\runtime\experiments\2026-11-07\kv4\results.json`, logs `Fractal\runtime\experiments\2026-11-07\kv4\server-q8_0-20480.log` and `server-q4_0-36864.log`
- Code: `Fractal\runtime\experiments\tests\kv4_bench.py`

**The idea behind it:** [Quantisation and the VRAM budget](https://derwina-code.github.io/ai-academia/Study%20hub.html#vram), [The KV cache](https://derwina-code.github.io/ai-academia/Study%20hub.html#kv)


## 4. The KV cache and hybrid models

```
KV bytes per token = 2 (K and V) × attention layers × KV heads × head size × bytes per number
```

Hybrid models (Qwen3.8: about 1 layer in 4 uses full attention; the rest keep a fixed-size state) pay KV cost only on
their attention layers, so long context is far cheaper than in a plain transformer of the same size.

**Qwen3.8-Flash-Next 125B MoE (claim, from its model card and the Strata project):**
- 48 layers: 36 Gated DeltaNet (linear recurrence) and 12 sparse-attention layers.
- Only ~9–10B parameters are active per token, so the cost per token is near a 10B dense model.
- A 51B n-gram embedding table ("engram") lives in **system RAM, not the GPU**. The rows it needs are prefetched while
  the GPU computes.
- **The general idea:** put big, lookup-heavy, rarely-touched parts in cheap RAM and overlap their fetch with GPU work.

**What it takes to run, via Strata (claims, gathered 10 Nov 2026):**
- Strata is its own C++/CUDA engine. It is MIT-licensed and reuses parts of llama.cpp/ggml.
- The experts sit in system RAM. The lookup table is about 29 GB and lives on the SSD; a few rows are read per token.
- RAM it allocates per quant:

  | Quant | RAM | RAM + VRAM | tok/s at 4K / 32K input |
  |---|---|---|---|
  | Q2_0 | 34 GB | 37.6 GB | 93.0 / 81.8 |
  | IQ2_XS | 35.5 GB | 39.2 GB | 78.6 / 76.3 |
  | IQ3_XXS | 43 GB | 47.0 GB | 61.6 / 58.5 |
  | IQ3_S | 50 GB | 54.8 GB | 53.3 / 48.3 |

  - Allocations are from Strata's recommended configurations; speeds are on an RTX 5070 12 GB with 64 GB DDR5.
  - Strata adds about 10 GB of headroom for the OS.
  - IQ3_S is about 84 GB on disk, plus about 7 GB for the speculation head.
- **Strata's own pick for 32 GB RAM with a 12–16 GB card is not Flash-Next at all.** It recommends its smaller Coder
  (Qwen3.6-35B-A3B). Flash-Next starts at 48 GB of RAM (Q2_0), and IQ3_S needs 64 GB.
- **Quality:**
  - Only IQ3_S has been scored: 91 (Tier A) in one reviewer's coding test. It fixed all 14 planted defects.
  - No scores were found for the 2-bit quants.
- **One user's agent task on an RTX 5070 Ti 16 GB with 128 GB of RAM (a single run):**
  - Flash-Next IQ3_S: 43 min at 50–90 tok/s.
  - Qwen3.8-27B in llama.cpp: 6.5 min at 70–130 tok/s.
  - Flash-Next in llama.cpp (UD-Q4_K_XL): 2 h 41 min at 10–25 tok/s.
- Sources disagree on active parameters: about 6B or about 3B per token.
- **For a 16 GB card with 31 GB of RAM: it does not fit.** 64 GB of RAM is the upgrade that unlocks IQ3_S.
- **On old datacentre cards (Strata issue #2825, a user report):**
  - Hardware: 2× V100-SXM2-16GB, 2× Xeon E5-2640 v4, 64 GB RAM, Linux, driver 550, CUDA 12.6.
  - IQ3_S at 65K context with MTP: 50–74 tok/s decode, and a 10K-token prompt in about 3 s.
  - Layer split puts ~15 GB on each card. About 47 GiB of experts stay in RAM, with a 94–98% expert-cache hit rate.
  - Strata's support for V100 and other compute-7.0 cards:
    - V100s need its CUDA 12 engine (needs driver 575.51 or newer).
    - BF16 work runs on the FP16 tensor cores.
    - The maintainers test only a P100, so the V100 path is checked by the community.
    - A V100 port with benchmarks also exists: `jmnargi/Strata-V100`.
- **Three 16 GB cards are not one 48 GB card (claims, gathered 11 Nov 2026 from Strata's documents and issues).**
  - In a layer split every card keeps its own copy of the dense weights, its own context and its own prompt
    buffers. One report on 16 GB cards (IQ3_S, 131K context): the cards held 8.4 GiB of experts on one card, 12.0 on
    two and 10.8 on four, for 92, 97 and 111 tok/s.
  - Strata's own wording: "a split can add capacity without adding speed", and an extra slow card "can make a good
    pair slower" (one of its tests: 84 → 68 tok/s with a third, slower card).
  - **RAM is the limit, not graphics memory.** A size fits when RAM holds its experts plus about 10 GB. On 64 GB
    that caps the model at IQ3_S (50 GB of experts). The 4-bit files need about 88 GB; with less, experts are read
    from the SSD and speed falls to 14 to 20 tok/s (measured by Strata on a 16 GB card with 62 GB of RAM).
  - **Quality against the 8-bit reference (same top token):** Q2_0 80.6 %, IQ3_XXS 84.5 %, IQ3_S 87.7 %, UD-IQ4_XS
    88.9 %, UD-Q4_K_XL 93.1 %, UD-Q6_K_XL 94.6 %.
  - On Windows a multi-card run pins only 8 GiB of the experts and streams the rest; Linux pins all of it.
  - What this means for a mixed set of cards: give the two fast cards the big model and the third card a second,
    independent model that fits it whole. Write-up: `E:\Project Lattice\Volta\docs\MODELS.md`.
- **Status: Lead.** It is unmeasured on Fractal's evals.

**How we know.**
- The KV-bytes formula and Qwen3.8's hybrid layout: Fractal academia 1.1 and 3.8 (the memory checker reads the attention layers from the GGUF header).
- Everything about Qwen3.8-Flash-Next and Strata (layers, active parameters, engram table, RAM per quant, speeds, the single agent-task run, the quality percentages, Strata issue #2825 on V100s, multi-card splits): outside sources, "Strata (Niko1221/Strata); Qwen3.8-Flash-Next model card" (status S, C). Nothing here was run by us; Fractal academia 3.26 records the 10 Nov check of Strata's pages.
- The mixed-card conclusion: our own reading, written up in `Volta\docs\MODELS.md` and Volta academia 3.3 and 3.6.

**Proof.**
- Code: `Fractal\fractal\gguf.py` (reads layers, KV heads, head size, attention layers)
- Not kept: copies of the Strata pages and issues read on 10–11 Nov.

**The idea behind it:** [The KV cache](https://derwina-code.github.io/ai-academia/Study%20hub.html#kv), [Mixture of experts and routers](https://derwina-code.github.io/ai-academia/Study%20hub.html#moe), [Quantisation and the VRAM budget](https://derwina-code.github.io/ai-academia/Study%20hub.html#vram)


## 5. Speculative decoding

**The idea.** A forward pass costs about the same whether it checks 1 token or a few. So a cheap drafter guesses the
next k tokens and the big model checks them in one pass. The output is identical to what the big model would write;
only speed changes. If each guess is accepted with probability α:

```
E[tokens per pass] = (1 − α^(k+1)) / (1 − α)        α = 0.97: k = 1 → 1.97,  k = 2 → 2.91
```

**Two drafters, measured on Qwen3.8-27B (llama.cpp `--spec-type`):**
- **n-gram** copies upcoming text from earlier in the context. It is free, and enormous for rewrites: code-rewrite
  speed 44 → **181–249 tok/s**. It does nothing for fresh reasoning or prose.
- **MTP** (multi-token prediction) uses an extra layer trained with the model (the 27B file has one:
  `nextn_predict_layers = 1`). Reasoning 50.7 → **75.4 tok/s** at 1-ahead with full 36K context.

| Setting (through the real server) | Reasoning | Prose | Code rewrite | VRAM |
|---|---|---|---|---|
| q4 KV, 36K, n-gram only | 50.7 | 50.6 | 184 | 14.6 GB |
| q4 KV, 36K, MTP 2-ahead | 50.7 | 36.2 | 178 | 15.2 GB |
| **q4 KV, 36K, MTP 1-ahead + n-gram (adopted)** | **75.4** | **56.3** | **249** | 15.3 GB |
| q4 KV, 24K, MTP 2-ahead | 93.4 | 56.9 | 289 | 15.2 GB |

Acceptance for the adopted setting: reasoning 0.97, prose 0.87, code 0.85.

**Finding: deeper drafting can be slower on a full card.** 2-ahead was accepted 83–96 % of the time, yet ran
slower at 32–36K than at 24K, and slower than no drafting at all for prose. Theory says 2-ahead should give more tokens
per pass, so the cost of each pass must have grown. The pattern (speed falls as context grows, at almost the same
VRAM, with only ~0.6 GB spare) points to memory pressure. That is a reasoned explanation, not a proven one.
**On a full card, prefer 1-ahead; re-test deeper drafting when there is spare VRAM.**

**Real-task effect:** a task that reads 11 files and reports a fact from each went from 210 s to **28–32 s**
(11/11 and 10/11 correct, no checkpoints), partly from parallel file reads.

**How we know.**
- The idea and the E[tokens per pass] formula: outside source, "Leviathan, Kalman, Matias. *Fast Inference from Transformers via Speculative Decoding*, arXiv 2211.17192"; MTP from "Gloeckle et al. *Multi-token Prediction*, arXiv 2404.19737; DeepSeek-V3 report, arXiv 2412.19437".
- The drafter table, acceptance rates and the deeper-is-slower finding: our own measurement, Fractal academia 3.11; results `Fractal\runtime\experiments\2026-11-07\spec\results.json` and `Fractal\runtime\experiments\2026-11-07\mtp\results.json`.
- llama.cpp's `--spec-type` options: "llama.cpp b11946: router mode, `--spec-type draft-mtp / ngram-mod` (PRs #22673, #23269)".
- The 11-file task, 210 s → 28–32 s: Fractal academia 3.11 (live result); result file not kept.

**Proof.**
- Results: `Fractal\runtime\experiments\2026-11-07\spec\results.json` (server logs `server-0.log` to `server-4.log` beside it), `Fractal\runtime\experiments\2026-11-07\mtp\results.json`
- Code: `Fractal\runtime\experiments\tests\spec_bench.py`, `Fractal\runtime\experiments\tests\mtp_sweep.py`; the adopted setting in `Fractal\config\agents.toml`
- Not kept: the transcripts of the live 11-file runs.

**The idea behind it:** [Speculative decoding](https://derwina-code.github.io/ai-academia/Study%20hub.html#spec)


## 6. Several models on one card: router mode

- llama.cpp (b11946) has a **router mode**: one server with an ini preset of models. `--models-max` caps how many stay
  loaded, `--models-memory-margin` keeps free memory, and requests pick a model by name; the least recently used is
  unloaded. No custom process manager is needed.
- **Swap cost:** about 20 s to swap a 26B model in.
- **CPU models get evicted too.** A small helper model on the CPU had to move to its own server on another port, because
  the router evicted it with the GPU models.
- **Read-only-looking endpoints can have side effects.** `/props?model=X` makes the router *load* X. A status poll every
  30 s silently reloaded a model in the middle of games and benchmarks.
- **Re-query after a swap.** One swap fell back to an 8,192-token context and the task lost its state.
- **The router refuses rather than waits while a model is loading** (Lattice, 20 Nov 2026). The hub loads the 27B by
  itself on start-up; a request for a second model during that load got "model limit reached, try again later", and
  a caller that didn't retry never got its model. Make room first (unload the other model), then ask again on a timer
  (every 4 s, up to 3 minutes, in Ruby's gateway).

**Two AIs taking turns on one 16 GB card (Measured, 20-21 Nov 2026).** Fractal's Qwen3.8-27B (UD-IQ4_XS, ~14 GB) and
Odysseus's gpt-oss-20b (MXFP4, 12.11 GB file, ~11.9 GB at 32K) can't both sit on the card, so the router swaps them:

| | Qwen3.8-27B (dense) | gpt-oss-20b (mixture of experts, ~3.6B active of 21B) |
|---|---|---|
| Load | ~20 s | 20 s |
| Writing speed | ~50 tok/s | **164-187 tok/s** |
| A short blind question, both asked in turn (swaps included) | 30 s | 20 s |

- The first phone answer from gpt-oss-20b, including the load and the swap, took 50.4 s.
- **Estimate a mixture-of-experts model's speed from its active parameters,** not its file size. Lattice's Cookbook
  first estimated gpt-oss-20b at 41 tok/s from the 12 GB it reads; counting only the experts used per word gave about
  127, nearer the 164-187 measured. Bytes per token still rule, but only the bytes a token actually touches.
- **Speed and knowledge trade off in the same way.** The few billion parameters that make it fast also hold less of
  the world (03, section 14).
- Records: Fractal academia 3.57, 3.63; Odysseus academia 3.2.

**How we know.**
- Router mode, `--models-max`, `--models-memory-margin`: outside source, "llama.cpp b11946: router mode, `--spec-type draft-mtp / ngram-mod` (PRs #22673, #23269)"; built on in Fractal academia 3.7.
- ~20 s swap, the CPU helper evicted, `/props?model=X` reloading, the 8,192-token fall-back: Fractal academia 3.7 and 3.10 (5–6 Nov); result files not kept.
- The router refusing during a load ("model limit reached"), retry every 4 s for 3 minutes: Ruby academia 3.13.
- The two-AI table (loads, 164–187 tok/s, 30 s vs 20 s, 50.4 s first phone answer): Fractal academia 3.57 and Odysseus academia 3.2; result file not kept. The Cookbook estimate 41 → 127: Fractal academia 3.63.
- "Speed and knowledge trade off": section 14 of `03 Agents, tools and harnesses.md` (Fractal academia 3.60).

**Proof.**
- Code: `Fractal\fractal\hub\hub.py` (old router set-up), `Fractal\runtime\models.ini`, `Fractal\config\agents.toml`, `Fractal\rust\src\gateway\odysseus.rs`
- Results: `Fractal\exam-kit\results\bench\speed-odysseus.summary.json` (a later speed bench of gpt-oss-20b, 22 Nov)
- Not kept: the 20 Nov load and speed timings.

**The idea behind it:** [Quantisation and the VRAM budget](https://derwina-code.github.io/ai-academia/Study%20hub.html#vram), [Mixture of experts and routers](https://derwina-code.github.io/ai-academia/Study%20hub.html#moe)


## 7. Bigger-than-VRAM models: AirLLM vs memory-mapping

**AirLLM** (official `lyogavin/airllm`) runs a 70B model on a 4 GB card by loading **one layer at a time** from disk.
Writing a token still needs every layer, so the whole model is read from disk for every token. The project publishes
memory figures but no tokens-per-second figures.

Estimated for a 27B on this PC (from section 1):

| Setup | Read per token | Time per token | 400-token answer |
|---|---|---|---|
| llama.cpp, all in VRAM (measured) | 13.3 GB from VRAM | 0.02 s | ~8 s |
| AirLLM 4-bit, cached in RAM | ~14 GB over PCIe | ~0.6–1.4 s | ~4–9 min |
| AirLLM 4-bit, from NVMe | ~14 GB at 1.2 GB/s | ~12 s | ~78 min |

**Verdict: not adopted.** llama.cpp already handles bigger-than-VRAM models better:
- it memory-maps the GGUF, so the OS keeps what fits in RAM;
- `--n-cpu-moe` keeps MoE experts in RAM and shared layers on the GPU, and each token touches only its experts.

**Lessons worth keeping from it:**
- **Batching spreads the weight-read cost.** Many independent prompts (overnight practice, grading, dreaming) can
  share one pass with llama.cpp parallel slots (`-np`), at the cost of KV per slot. This is a lead, not yet measured.
- **Layer-streamed LoRA training** might let a big model fine-tune slowly on a small card. Unverified.

**A 2.78-trillion-parameter model on 8 GB of RAM (claim, read 11 Nov 2026: `FareedKhan-dev/kimi-k3-in-c`).**
A 176 KB C program runs Kimi K3 on a CPU with no graphics card by deciding where each byte lives. Its numbers are
the author's, from one 124-core server with a fast NVMe drive and the memory capped; nothing was run by us.

| Step | Memory needed | Why |
|---|---:|---|
| Every weight at 16 bits | 5,560 GB | The size the parameter count implies |
| The checkpoint as shipped | 1,560 GB | The maker already stores the experts at about half a byte per weight |
| Experts left on the drive | 113.5 GB | 16 of 896 experts fire per layer, so about 104B of 2.78T weights (3.7 %) are used per token |
| The always-on part streamed too | 8.24 GB | The 109 GB that every token needs is read from the drive a layer at a time |

- **The price is the rule of section 1 again.** At 8 GB every token reads about 135 GB from the drive (109 GB of
  always-on weights and 26 GB of experts): 26.5 s per token on that server. With all of it in memory, 5.6 s per token.
- **On hardware like ours it is not usable.** Our NVMe drive measured 1.2 GB/s, so the same reads would take roughly
  100 s per token: about ten hours for a 400-token answer. It also needs 1.7 TB of disk, and the author ran no
  quality test. This is a proof that size alone doesn't stop a model running, not a model to work with.
- **An expert cache can do nothing at all.** The cache was grown 48 times (28 to 1,344 experts) and the bytes read
  per token did not change by a decimal. This model is trained to use its experts evenly, so there is no hot set to
  keep. Strata reports 94 to 98 % hits on Flash-Next, whose use is uneven. **Whether a cache of experts helps is a
  property of the model, so measure bytes read per token, never the cache's size.**
- **Give memory to what is read every time, first.** A gigabyte spent holding the always-on weights removed about
  1.17 GB of reads per token; a gigabyte of expert cache removed nothing until about 36 GB.
- **The dense part doesn't quantise like the experts.** The author measured 4-bit error at 18 times the 8-bit error
  on the attention weights and left them at 16 bits; the experts ship at 4 bits from the maker. This matches how
  the 4-bit-and-up files of Flash-Next keep the dense weights at 8 bits and vary only the experts (section 4).
- **The same answer at every memory size** (byte for byte, 8 GB to 224 GB) is treated as a rule the engine must
  keep, which is why it uses no maths library: each one adds up in its own order.
- Measuring lessons from it are in `02 Measuring AI systems.md`, section 2.

**800B-class models with the experts on the SSD (claim, read 11 Nov 2026: WiCi Infer and its engine
`wici-ai/inferssd`, Apache-2.0, built on llama.cpp).** A free desktop app (Windows, macOS; a command line on Linux)
that serves the model through an OpenAI-compatible API. The numbers are the maker's, from its own page and article;
nothing was installed or run by us.

- **The method, five steps:**
  1. **Index the experts:** record where each expert's bytes sit in the GGUF files, so one expert can be read
     without its neighbours.
  2. **Share reads while reading a prompt:** tokens that pick the same expert are grouped, so one read serves all of
     them. In one of their experiments a bigger group cut the bytes read for a prompt from 465 GB to 315 GB.
  3. **A bounded cache** of reused experts in RAM, and in graphics memory on Linux.
  4. **Read misses directly, in the order the maths needs them,** bypassing the system's file cache; the first two
     matrices of an expert are read first so computing overlaps with reading the third.
  5. **Pick the processor per expert:** one already on the card runs there, one in RAM runs on the CPU, so weights
     aren't moved for every token.
- Attention, the shared layers and the conversation's KV cache stay in RAM or graphics memory. Only fixed weights
  are on the SSD, so inference reads the drive and doesn't write to it.
- **Reported writing speed, tokens per second** (decode, tokens 129 to 256 of a 256-token reply, 4K prompt):

  | Machine | DeepSeek V4.1 Flash, 763B | Muse Spark Open, 816B |
  |---|---:|---:|
  | RTX 5060 Ti 16 GB, 8 GB RAM | 2.55 | 0.22 |
  | RTX 5090 32 GB, 32 GB RAM | 7.27 | 1.52 |
  | MacBook Pro M5 Max, 48 GB | 2.70 | 0.94 |
  | DGX Spark, 128 GB | 7.26 | 2.14 |

  - Prompts are read at 52 to 165 tokens a second on the same machines.
  - The advertised "17x" is 2.14 against llama.cpp's 0.12 on the DGX Spark with Muse. It is a ratio to a slow
    baseline; the absolute speeds are the table above.
- **What it costs:** about 520 GB of free SSD for either model (the DeepSeek GGUF is about 473 GiB, an optional pack
  about 269 GiB more).
- **Their own limits:** the comparisons are whole setups with different formats and settings, so no single trick
  can be credited; the Linux numbers are reported by testers; the converted files are not claimed to answer as well
  as the published models.
- **Drive wear:** reading doesn't use up a drive the way writing does, but heavy reading makes a drive rewrite data
  internally. They estimate about 85 TB of reads a day for four hours of continuous use and call their lifespan sums
  assumptions to test on the actual drive.

**Three places to keep the experts, compared (all claims by their makers):**

| Engine | Experts live | Model | Memory it needs | Reported writing speed |
|---|---|---|---|---|
| Strata (section 4) | In RAM, the most-used on the card | 125B | 64 GB RAM for the best size | 50 to 74 tok/s on 2× V100 |
| InferSSD | On the SSD, with a cache in RAM | 763B to 816B | 8 to 32 GB RAM, a 16 to 32 GB card | 0.2 to 7 tok/s |
| kimi-k3-in-c | On the SSD, and the always-on part too | 2.78T | 8 GB | 0.04 to 0.2 tok/s |

**The pattern:** each step that moves weights further from the processor buys a bigger model and costs ten to a
hundred times the speed. That follows the bandwidths of section 1: on this PC graphics memory reads at 896 GB/s, RAM at
about 75 GB/s and the NVMe drive at 1.2 GB/s (a fast drive reaches 7 to 14). For work that needs answers in seconds,
the model whose experts fit in RAM wins; the SSD engines suit a slow second opinion on a hard question.

**How we know.**
- AirLLM's method and figures: outside source, "lyogavin/airllm (README) and its 2023 blog post" (status R).
- The estimate table for a 27B on this PC: our own arithmetic from section 1, Fractal academia 3.19; only the first row is measured (Fractal academia 3.12).
- `--n-cpu-moe` and memory-mapping: llama.cpp behaviour; source not recorded beyond Fractal academia 3.19.
- The kimi-k3-in-c table and lessons (5,560 GB to 8.24 GB, 26.5 s per token, the cache that did nothing, 18× error on attention weights): outside source, "kimi-k3-in-c (FareedKhan-dev/kimi-k3-in-c), README; found through an Instagram reel by princegupta.ai" (status R, C). The ~100 s per token here is our arithmetic from the 1.2 GB/s read (Fractal academia 3.19).
- The InferSSD five steps, speed table, 520 GB and drive-wear sums: outside source, "WiCi Infer product page; "Running 800B-Parameter LLMs on Consumer Hardware with InferSSD" (WiCi Research, 29 Oct 2026); wici-ai/inferssd" (status R, C).
- The three-engine comparison: drawn from the three sources above; RAM "about 75 GB/s" is an estimate, source not recorded.

**Proof.**
- Results: `Fractal\runtime\experiments\2026-11-07\kv4\results.json` (the one measured row)
- Not kept: the 8 Nov drive-read timing.

**The idea behind it:** [Quantisation and the VRAM budget](https://derwina-code.github.io/ai-academia/Study%20hub.html#vram), [Mixture of experts and routers](https://derwina-code.github.io/ai-academia/Study%20hub.html#moe)


## 8. Hardware notes for older datacenter cards

- **CUDA 13 dropped Volta** (V100 = compute 7.0). Use llama.cpp's **CUDA 12** build with an R580-branch driver, or it
  fails with "no kernel image is available". Turing (T10 / T4 = 7.5) works with either.
- Volta has **no bf16 or FP8**: use fp16 and GGUF quantisations, and test FlashAttention on and off.
- Mixed cards: give the big cards the big models and the small card the small ones (helper, OCR, voice).
- After moving hardware, rerun memory checks, speed benches and evals before trusting anything.
- A memory checker that reads the GGUF header (layers, KV heads, head size, attention layers) can compute
  *weights + KV × context + buffer + margin* before loading, and pick GPU, split or CPU.

**How we know.**
- CUDA 13 dropping Volta, "no kernel image", R580 driver: outside sources, "NVIDIA CUDA 13 release notes (Volta removed); RTX 5070 Ti spec (896 GB/s)" and "NVIDIA: the 580 driver branch is the last for Maxwell, Pascal and Volta (2025 notice; NVIDIA developer forum, Jan 2026: V100 ignored by 590)"; recorded in Fractal academia 3.8 and Volta academia 3.6 and 3.8.
- No bf16 or FP8 on Volta: source not recorded (general hardware knowledge).
- The memory checker that reads the GGUF header: our own build, Fractal academia 3.8.
- "Rerun checks after moving hardware" and the mixed-card rule: our own advice (Volta academia 3.3, `Volta\docs\MODELS.md`), not a measurement.

**Proof.**
- Code: `Fractal\fractal\hardware.py`, `Fractal\fractal\gguf.py`
- Not kept: nothing measured on a V100 yet (Volta is not built).

**The idea behind it:** [Quantisation and the VRAM budget](https://derwina-code.github.io/ai-academia/Study%20hub.html#vram)


## 9. Writing speed is not everything

- **Prompt reading** (prefill) runs at ~1,600 tok/s on the same card and setup, about 30× writing speed.
- **CPU small models** are fine for routing: a 4B helper classifies a request as JSON in about 1 s.
- **Phone CPU:** a 1.7B at Q4_0 (1.05 GB) runs at ~48–49 tok/s on this PC's CPU in llama-bench. A LoRA merge doesn't
  change speed or size.

**How we know.**
- Prompt reading ~1,600 tok/s: Fractal academia 3.7 (the spill-bug fix); result file not kept.
- The 4B helper classifying in about 1 s: Fractal academia 3.9; code `Fractal\fractal\hub\dispatch.py`.
- The 1.7B at Q4_0 (1.05 GB), 48–49 tok/s on the CPU in llama-bench, LoRA merge changing nothing: Fractal academia 3.24; result file not kept.

**Proof.**
- Code: `Fractal\fractal\hub\dispatch.py`, `Fractal\runtime\experiments\tests\route_bench.py`
- Results: `Fractal\runtime\experiments\2026-11-09\ruby_brain\results` (the phone-brain runs; the llama-bench output itself is not kept)

**The idea behind it:** [Mixture of experts and routers](https://derwina-code.github.io/ai-academia/Study%20hub.html#moe), [Quantisation and the VRAM budget](https://derwina-code.github.io/ai-academia/Study%20hub.html#vram)


## 10. Generating text coarse to fine: Next-Concept Modeling (Read, 16 Nov 2026)

**The source.** Kumbong, Khare, … Arora, Mirhoseini, Ré (Stanford Hazy Research), *Next-Concept Modeling: Fast,
Parallel Coarse-to-Fine Text Generation*, arXiv 2610.14162, 9 Oct 2026; the blog post, and the code and weights
(github.com/HazyResearch/ncm, MIT). Read: the abstract, the blog, the README, the list of released weights.

**The idea.** A language model usually writes one token after another. NCM writes in a few passes instead:
1. A **tokenizer** (a multiscale residual VQ-VAE) turns a text into a stack of levels of discrete codes: the first
   level is a few codes for the broad shape, each later level is longer and adds detail.
2. A **transformer** writes one level at a time, every code of that level **at once**, each level conditioned on
   the earlier ones. The tokenizer's decoder turns the finished stack back into words.

So a whole answer appears as a rough sketch first and gains its wording over about 10 passes, rather than word by
word. In their German-to-English example the second of 11 levels is a word salad with the right subject, and the
last is the translation.

**What they measured** (all against **diffusion** language models, the other way of writing in parallel, not against
ordinary next-token models; one H100):

| Test | Result |
|---|---|
| Speed | **10 to 31 times faster** than the strongest diffusion model at similar quality (LM1B 21×, OpenWebText 10×, XSum summaries 31×) |
| Training | 4 to 5 times fewer training tokens than those diffusion models |
| Hard Sudoku (30 clues) | **86.1 %** of boards fully solved, against 81.3 % for the best diffusion model and **1.0 %** for a next-token model of the same size: it revises the whole board on every pass |
| Size | 100M to about 725M parameters (the largest released file is 2.9 GB); nothing near a chat model |

**What it is not, yet.**
- **Not a chat model.** The released models each do one thing: LM1B and TinyStories text, XSum summaries, German to
  English, Sudoku. None follows instructions, holds a conversation or calls tools. The OpenWebText weights aren't up.
- **Not better than ordinary models at writing.** At the same size, next-token models still write better text; the
  speed claims are against diffusion models.
- **Not usable here as it stands.** The code is Python and PyTorch, and nothing about it runs in llama.cpp.

**What it means for Lattice.** It replaces neither Fractal's 27B nor Ruby's 1.7B. Two things in it are worth
watching: (1) for **constraint problems** (Sudoku-like: schedules, layouts, puzzles in games), revising the whole
answer at every pass beats writing left to right by a wide margin at small sizes; (2) for **short fixed jobs on a
phone** (one kind of summary, one translation pair), a model that writes everything in about 10 passes could be much
faster than token by token. Both are research, not product, until someone trains one at a useful size.

**A project of its own?** It fits a small research project: reproduce one released result (hard Sudoku: the files are
small), port the generator to Rust on candle (the library Ruby's trainer already uses), then train a tiny NCM on one
narrow Lattice job and judge it against the 1.7B. Each step is measured before the next. It became the NCM lab
(`E:\Project Lattice\NCM lab`).

**Reproduced here (17 Nov 2026; Measured).** The released hard-Sudoku model, run with the authors' own code and
settings on the gaming PC's RTX 5070 Ti, solved **86.25 %** of 2,000 hard boards (paper: 86.1 %). It is 40M
parameters in all; **67 ms per board** one at a time, 5 ms per board in batches of 128. The files matched Hugging
Face's hashes. The XSum summarizer, on all 11,334 test articles: **ROUGE-L 27.93** (paper: about 28.0), about
58 ms an article in batches of 32. Both released results hold on a consumer card. NCM lab academia 1.7 and 1.8.

**Ported to Rust (17 Nov 2026; Measured).** The generator and the tokenizer's decode side, on candle (about 1,500
lines): the same answers as PyTorch in full 32-bit maths on all 2,000 Sudoku boards, the same XSum ROUGE scores,
and **23 ms an XSum summary against PyTorch's 58 ms**, because the fixed prefix is computed once instead of at
every level (the authors' eager path recomputes it). Two lessons for any port: PyTorch's default TF32 convolutions
on recent cards flip about 0.5 % of near-tie outputs, so parity is checked against PyTorch with TF32 off; and candle
0.11.1's CPU `conv_transpose1d` is wrong for batches with inputs longer than one position. NCM lab academia 1.9.

**How we know.**
- The method, the speed, training and Sudoku numbers, model sizes and limits: outside source, "Kumbong, Khare, Mlauzi, Woen, Ding, Buchanan, Arora, Mirhoseini, Ré. *Next-Concept Modeling: Fast, Parallel Coarse-to-Fine Text Generation.* arXiv 2610.14162 (Oct 2026); Hazy Research blog, 12 Oct 2026; code github.com/HazyResearch/ncm (MIT). Abstract, blog and README read 16 Nov 2026" (status S).
- Sudoku 86.25 % of 2,000, 67 ms and 5 ms per board, hashes matched: our own measurement, NCM lab academia 1.7; results `NCM lab\eval\sudoku-hard\shard0.pkl`.
- XSum ROUGE-L 27.93 on 11,334 articles, 58 ms: NCM lab academia 1.8; results `NCM lab\eval\xsum\scores.txt`.
- The Rust port (same answers in fp32, 23 ms vs 58 ms, the TF32 and candle `conv_transpose1d` lessons): NCM lab academia 1.9; results `NCM lab\eval\rust\sudoku-hard.jsonl`, `NCM lab\eval\rust\xsum.jsonl`, reference `NCM lab\eval\fp32`.

**Proof.**
- Results: `NCM lab\eval\sudoku-hard\shard0.pkl`, `NCM lab\eval\xsum\scores.txt`, `NCM lab\eval\rust\xsum.jsonl`, `NCM lab\eval\rust-scored\xsum.pkl`
- Code: `NCM lab\rust`, `NCM lab\run_xsum.sh`

**The idea behind it:** [Rewriting with parity tests](https://derwina-code.github.io/ai-academia/Study%20hub.html#parity); otherwise none of the listed techniques: writing every position of a level at once, coarse to fine, instead of token by token.


## Small models deciding with a grammar (GrindPilot, 11 Nov 2026; Measured)

A 1.7B model (Qwen3-1.7B Q4_0) chose one tool call per game state, on CPU only (4 threads), with a JSON-schema grammar:
- **A fixed prompt prefix reused from the KV cache** cut each new state to 30–60 new tokens (0.3–0.6 s). The answer
  itself is most of the time.
- **Key order matters.** Many JSON libraries sort keys, so "reason" came before "tool", and the model wrote a long
  reason first. With the tool first and a 60-character cap on the reason, the median fell from 3.3 s to 2.4 s.
- **One shape per tool, not one shared shape.** With optional arguments the model skipped them (3 of 8 answers
  invalid). Each tool's own required arguments gave 8 of 8 valid.
- **llama.cpp's `sample()` already accepts the token.** Accepting it again pushed the grammar twice and crashed it.
- Speed is fine for idle and menu games; quality at 1.7B isn't trustworthy alone. Keep a hard veto and reflexes.

Record: GrindPilot documentary chapter 18.

**How we know.**
- Every claim (prefix reuse at 30–60 new tokens, key order 3.3 s → 2.4 s, one shape per tool 8 of 8, the double grammar accept): GrindPilot's own measurement, recorded in `D:\Games\HoYoPlay\games\Grind Pilot\grind pilot documentary\18 The Rust rebuild - phase 1, the model core and the Deck.md` ("GrindPilot documentary (8 Nov 2026) and Fractal's review of it").

**Proof.**
- Code: `D:\Games\HoYoPlay\games\Grind Pilot\grindpilot-rs`
- Not kept here: the timing runs themselves (only chapter 18's numbers).

**The idea behind it:** [The KV cache](https://derwina-code.github.io/ai-academia/Study%20hub.html#kv), [The agent tool loop](https://derwina-code.github.io/ai-academia/Study%20hub.html#loop)



## 11. The hardware outlook, 21 Nov 2026 (read, not measured: every price and speed is the source's)

The owner asked whether DDR6 and new hardware change Lattice's plans. One reading pass of announcements, roadmaps and
benchmark threads (sources in References, status S). The rule of thumb stands: tokens a second are about memory
bandwidth divided by the bytes read per token. On the 5070 Ti (896 GB/s) the 27B at 13.3 GB has a ceiling near
67 tok/s; anything that spills into system RAM (about 96 GB/s here) runs about nine times slower for those bytes.

- **Desktop DDR6 is years away.** LPDDR6 was published in July 2025 and is only reaching flagship phones. Desktop DDR6
  (8,800–17,600 MT/s, mostly on CAMM2) is put at 2027 at the earliest, and consumer boards at 2028 or later. AMD says AM5
  gets new chips until at least 2029 (Zen 6 stays on AM5 and DDR5), and Intel's Nova Lake (early 2027) is DDR5 only.
  Even dual-channel DDR6 would only double CPU-offload speed. **Plan nothing around it.**
- **Memory is expensive now.** 32 GB DDR5 kits cost about $360–555 (November 2026; about $90–120 in 2025), and makers
  expect it to stay tight into 2027–28. Buy RAM only if it is really needed: 31 GB is enough while the model lives on
  the card.
- **The cheapest real upgrades:**
  - **A 24 GB RTX 5070 Ti Super:** reportedly finished but held back by GDDR7 prices (rumour, no date). It would carry
    the 27B at 6 to 8 bits, or with long context, at the same speed, or a dense model of about 35B at 4 bits.
  - **A second 16–24 GB card** (a used 3090 is about $1,260–1,500) for about 40 GB of VRAM: a 70B at 3–4 bits at
    about 15–20 tok/s.
  - **Zen 6 as a drop-in processor** (about 2027): it helps when experts are held in RAM, and barely changes speed on the
    card.
- **Big-memory boxes buy capacity, not speed.** Strix Halo (256 GB/s, 128 GB, about $4,000), DGX Spark (273 GB/s, now
  $4,699 and up) and Apple M5 Max (614 GB/s) run gpt-oss-120b at about 45–65 tok/s but a dense 70B at only 4–20, and the
  27B slower than the 5070 Ti does. They are worth it only for the 100B+ mixture-of-experts class; LPDDR6 "Medusa Halo"
  (about 460–690 GB/s, 2027–28, rumour) is the one to watch.
- **Big cards got dearer:** RTX PRO 6000 96 GB is listed at $16,000 (August 2026). Radeon AI PRO R9700 32 GB (about
  640 GB/s, about $1,400) is a cheaper 32 GB card with good Vulkan numbers on 30B mixture-of-experts models.
- **Disks and links:** consumer PCIe 6 SSDs are put at about 2030 and CXL memory at workstation level only. Streaming
  experts from an SSD (a llama.cpp proposal, SGLang's "expert pack") gives about 3–5 tok/s on very large models:
  background work, not chat.
- **For Volta (2× V100 32 GB):** used V100 32 GB prices rose about 45 % in three months ($625 at the end of July, $910 at
  the start of November). Driver 580 is the last branch for Volta, CUDA 13 dropped it from offline builds, PyTorch
  2.15 dropped its wheels and vLLM no longer supports it. So: buy the cards soon if Volta goes ahead, freeze driver 580
  with CUDA 12.9, and compile llama.cpp for it. 2× V100 should carry a 70B at 4 bits at roughly 12–18 tok/s (an
  estimate). DDR6 doesn't matter to it.

**What matters in the next twelve months, in order:**
1. Memory prices, not DDR6.
2. Volta's cards and frozen software.
3. A 24 GB card, or a second card.
4. Zen 6.
5. LPDDR6 boxes for 100B+ models.
6. DDR6, AM6, PCIe 6 and CXL: about 2028–30.

**How we know.**
- The rule of thumb and the 67 tok/s ceiling: section 1 (Fractal academia 1.3, 3.12). RAM "about 96 GB/s here": source not recorded (section 1 gives 60–90).
- LPDDR6 and DDR6 timing: "Tom's Hardware, *JEDEC publishes first LPDDR6 standard* (Jul 2025); SamMobile on the Galaxy S27 Ultra's LPDDR6 (28 Mar 2026)" and "Guru3D and PC Games Hardware on DDR6 timing (2026)".
- AM5, Zen 6, Nova Lake: "TechPowerUp, *AMD confirms AM5 compatibility with Olympic Ridge* (26 Aug 2026); Tom's Hardware on AM5 support through 2029, and on Nova Lake's schedule".
- Memory prices: "Tom's Hardware and PC Gamer on DDR5 prices (Nov 2026)".
- Big-memory boxes: "Tom's Hardware on AMD Ryzen AI Halo and on DGX Spark's price rise; ServeTheHome on GB10 prices (Oct 2026); llama.cpp discussion 16578 and NVIDIA forum on Spark vs Strix Halo" and "hardware-corner.net M5 Max benchmarks (2026); Tom's Hardware on Medusa Halo and Gorgon Halo".
- Cards: "TechPowerUp on RTX 50 Super (17 Jul 2026) and RTX 60 timing (21 Sep 2026); TweakTown on RTX PRO 6000 pricing (Aug 2026); llama.cpp discussion 19890 and runaihome.com on the R9700" and "runaihome.com on used RTX 4090s; openclawdc.com on used V100 32 GB (Nov 2026)".
- Disks and SSD streaming: "Tom's Hardware on PCIe 6 SSDs; llama.cpp discussion 23324; LMSYS blog, SGLang SSD expert pack (29 Aug 2026)".
- Volta's software: "NVIDIA developer blog on architecture support; LocalAI issue 9948" and "vLLM forum, *Support for V100 (sm_70) on vLLM 0.20*". The 12–18 tok/s for a 70B on 2× V100 is our estimate.
- The ordered list: our own judgement from the above.

**The idea behind it:** [Quantisation and the VRAM budget](https://derwina-code.github.io/ai-academia/Study%20hub.html#vram), [Mixture of experts and routers](https://derwina-code.github.io/ai-academia/Study%20hub.html#moe)


## 12. New ways to run models locally, mid-2026 to 21 Nov 2026 (read, not measured here)

One reading pass of engine changelogs, model releases and benchmark threads (sources in References, status S; many are
single forum posts or blogs). The question: what would make this PC (5070 Ti 16 GB, Windows) faster or better now.

- **Deeper MTP drafting is worth a fresh sweep.** Community tables for Qwen3.8-27B on 16 GB cards with a q4_0 cache at
  32K found the best `--spec-draft-n-max` at 3–4 (+11 to +19 % over 2-ahead), on newer llama.cpp builds than ours
  (28 Oct). Our own sweep (section 4 above) found 2-ahead slower at 32–36K on a full card. So the lead is to re-sweep
  on a current build, 1 to 4 ahead, at 24K and 36K, before believing either.
- **New drafters** (`draft-dflash2`, `draft-eagle3` and more in llama.cpp; a DFlash2 drafter for this exact model,
  1.14 GB) claim up to 3.4x on datacenter cards. On a consumer card in vLLM it only matched the built-in MTP head, and
  on 16 GB its own memory would squeeze the context. Low priority.
- **NVFP4 on Blackwell** speeds up prompt reading (+68 % on a 5090) but not writing, and a good-quality file is about
  16 GB. Not for this card. ExLlamaV3 reads prompts faster but writes 15–21 % slower than llama.cpp. Not worth a switch.
- **KV cache:** Hadamard rotation is merged into llama.cpp and is said to bring a q4_0 cache close to 4-bit
  "TurboQuant" quality. Lead: check that our build has it, then measure q4_0 against an f16 cache (KL divergence, the
  recall exam) and try a longer context. The 3-bit cache types are still CPU-only, in a fork.
- **Models:** nothing clearly beats a dense 27B at 4 bits for coding on 16 GB. Qwen3.6-35B-A3B with experts in RAM
  (`--n-cpu-moe ~20`) reportedly runs at about 79 tok/s on a 5070 Ti in 12.7 GB of VRAM, about the 27B's speed. The
  case for it would be quality or room for context, and one guide says its coding drops at 3 bits. Gemma 4 26B-A4B is
  already queued for a comparison.
- **Thinking budgets:** llama.cpp's `--reasoning-budget` is now a real cap, but some builds hang with Qwen, and Qwen
  misses a requested budget by 28–69 %. 2026 papers (AdaptThink, Mid-Think) agree that deciding by difficulty whether
  to think at all beats a fixed cap. A lead beside DeepConf.
- **Voice at conversation speed** (the owner's requirement: first sound under about 3 s):
  - **Kyutai's Pocket TTS** (about 100M parameters, two CPU cores, clones a voice from one clip, streams). It claims about
    200 ms to first audio; a third-party Mac test measured 44 ms, against 6.45 s for Chatterbox Turbo. It has Windows
    binaries and a Rust port. The strongest candidate to test against the fast Piper voice being trained.
  - **NeuTTS Air:** 358 ms to first audio, but only 2.2x real time.
  - **Kokoro and Piper:** fast, but no cloning (Piper by training only).
  - **Streaming speech-to-text:**
    - NVIDIA Nemotron Speech Streaming 0.6B: 80 ms chunks, 0.56 s delay on CPU in int4.
    - Kyutai STT 1B: 0.5 s delay, with a semantic end-of-speech detector in its Rust server.
    - Moonshine v2.
    - Any of these could replace whisper's wait-for-silence in Hey Fractal.

**Worth trying here, in order:**
1. An MTP depth re-sweep (no download).
2. Pocket TTS with Fractal's voice (a download).
3. A thinking-budget test on the exam kit.
4. A KV cache quality check.
5. Streaming speech-to-text (a download).
6. Qwen3.6-35B-A3B or Gemma 4 26B-A4B against the 27B, blind (a download).
7. DFlash2, last.

**How we know.**
- MTP depth tables: "sudoingX, qwen38-mtp tables (GitHub, Aug 2026); NVIDIA forum, *Qwen3.8-27B at 256K on a 24 GB Blackwell* (18 Aug 2026); dev.to, *Three months of speed-up experiments on a 3090 Ti* (18 May 2026)". Our own sweep it is set against is Fractal academia 3.11 (this file's section 5, though the text says "section 4"); results `Fractal\runtime\experiments\2026-11-07\mtp\results.json`.
- New drafters: "llama.cpp `docs/speculative.md`; runaihome.com DFlash2 guide (7 Sep 2026); huggingface.co/z-lab/Qwen3.8-27B-DFlash2".
- NVFP4 and ExLlamaV3: "insiderllm.com, FP4 inference guide (30 Sep 2026); atomic.chat, EXL3 vs GGUF (Sep 2026)".
- KV rotation: "github.com/TheTom/turboquant_plus; llama.cpp PR 21089".
- Models: "ai-digest and insiderllm.com on Qwen3.6-35B-A3B; Google blog on Gemma 4".
- Thinking budgets: "antoinezambelli/forge issue 54 (reasoning budget hangs); AdaptThink and Mid-Think (2026)"; DeepConf is "Fu et al. *Deep Think with Confidence*, arXiv 2508.15260".
- Voice: "Kyutai Pocket TTS README; tts-bench (5uck1ess.github.io); Picovoice TTS benchmark" and "nvidia/nemotron-speech-streaming-en-0.6b model card; arXiv 2604.14493; kyutai.org/stt; arXiv 2602.12241 (Moonshine v2)". NeuTTS Air's figures: source not recorded in References.
- The ordered list: our own judgement.

**Proof.**
- Results: `Fractal\runtime\experiments\2026-11-07\mtp\results.json` (our own 7 Nov sweep)

**The idea behind it:** [Speculative decoding](https://derwina-code.github.io/ai-academia/Study%20hub.html#spec), [The KV cache](https://derwina-code.github.io/ai-academia/Study%20hub.html#kv), [Speech synthesis and the latency budget](https://derwina-code.github.io/ai-academia/Study%20hub.html#voice)


## 13. MoE models against the dense 27B on 16 GB, measured (22 Nov 2026) and why (research, 23 Nov)

**In short:** none of four MoE models matched the dense Qwen3.8-27B on the hard general exam. The best came close:
Gemma 4 26B-A4B scored 19/26 against the 27B's 21/26, at 1.57× the speed. The MoE speed edge on this PC is real but
small, except for the weakest model. The research says this is the expected pattern, not a setup mistake.

**Measured** (Fractal academia 3.70; `Fractal\runtime\experiments\2026-11-22\moe\README.md`). Setup: the hard general
exam (26 tasks with hidden tests, greedy, no thinking), and `exam bench speed` (8 long answers). Unsloth UD-Q4_K_XL
files, with llama.cpp's automatic `fit` placing what doesn't fit on the card in RAM.

| Model | Weights used per word / total | File | Score (27B: 21) | Paired with the 27B | Tokens/s (27B: 57.7) |
|---|---|---|---|---|---|
| gpt-oss-20b | 3.6B / 21B | 12.1 GB | 5 of 20 | broke 12, fixed 0 | 175.5 |
| Qwen3.5-35B-A3B | 3B / 35B | 22.2 GB | 18 | broke 4, fixed 1 | 76.1 |
| Qwen3-Coder-30B-A3B | 3B / 30B | 17.7 GB | 8 | broke 14, fixed 1 | 90.3 |
| Gemma 4 26B-A4B | 3.8B / 25B | 17.0 GB | 19 | broke 4, fixed 2 (p 0.69) | 90.5 |

**Why** (research pass of 23 Nov 2026; every number is the source's):
- **Controlled studies** say total parameters buy memorisation, while reasoning tracks the weights used per word:
  - Jelassi et al., *Mixture of Parrots*, ICLR 2025;
  - Abnar et al., arXiv 2501.12370: at equal perplexity, sparser models reason worse;
  - Nakamura et al., arXiv 2508.18672: neither RL post-training nor more thinking time fixes over-sparse models.
- **Makers' own tables**, same family:
  - Gemma 4 26B-A4B against the 31B dense: BigBench Extra Hard 64.8 vs 74.4, Codeforces 1718 vs 2150;
  - Qwen3.5-35B-A3B against the 27B dense: SWE-bench Pro 44.6 vs 51.2.
  - The gaps are widest on the hardest multi-step sets, which is what this exam tests.
- **Our two outliers have known causes:**
  - gpt-oss-20b is a reasoning-only model (its effort setting has no "off"), so testing it without thinking puts it
    outside how it was trained;
  - Qwen3-Coder-30B-A3B is two generations older than the others.
- **Thinking doesn't flip it.** The Artificial Analysis index gap between Qwen3.6-27B and Qwen3.6-35B-A3B is the same
  with reasoning on (37 vs 32) and off (30 vs 24). These numbers came from search snippets, not the page itself.

**Speed: our fit numbers are probably not the best this card can do** (Measured by others, unverified here):
- **Qwen3.6-35B-A3B on a 5070 Ti** with `-fit off --n-cpu-moe 20`: 91.5 tok/s in 12.7 GB, against our 76 with fit.
  - Fit shrinks the context first, then moves expert tensors out, so check the context it chose.
  - Start points: `-t 6` (physical cores), `-ub 512`, a q8_0 KV cache.
  - Sweep N over 16-24 with `llama-bench`.
  - `--moe-cache-mib` (PR #29887, Oct 2026) keeps hot experts on the card. It helps big offloads; at our size it
    gives 1-5 %.
- **Gemma 4 26B-A4B QAT** (14.2 GB) fits wholly on the card: 111.9 tok/s reported on a 5070 Ti. But Unsloth's own
  table gives it only 85.6 % top-1 agreement with the full model, so it needs our exam before anyone trusts it.
- **MTP drafting** (PR #22673) gives dense models +40-60 % (Qwen3.8-27B on a 3090: 41.6 → 66.4 tok/s at n-max 2).
  For MoE it gives about 0-29 %, because checking the draft loads more experts, and it costs context on 16 GB. MTP
  takes back most of the MoE speed edge.

**The general lesson.** On a 16 GB card a dense model of about 27B at 4 bits is still the coding and careful-work
choice. A 3-4B-active MoE is a fast side model: Odysseus's role, or a "quick answers" expert in a team (12). The
"MoE for speed" case is weakest exactly where an agent's hardest work happens.

**How we know.**
- The table (scores, paired broke/fixed, tokens a second): our own measurement, Fractal academia 3.70, with the 27B's 21/26 from Fractal academia 3.67; set-up in `Fractal\runtime\experiments\2026-11-22\moe\README.md`, answers in `Fractal\exam-kit\results\general-hard\m0-gptoss.jsonl`, `m1-trial-qwen35-moe.jsonl`, `m2-trial-coder-moe.jsonl`, `m3-trial-gemma4-moe.jsonl` against `h0.jsonl`, speeds in `Fractal\exam-kit\results\bench\speed-local.summary.json` and the `speed-trial-*-moe.summary.json` files.
- Controlled studies: "Jelassi et al. *Mixture of Parrots: Experts improve memorization more than reasoning*, arXiv 2410.19034 (ICLR 2025)", "Abnar et al. *Parameters vs FLOPs: scaling laws for optimal sparsity in MoE*, arXiv 2501.12370", "Nakamura et al., arXiv 2508.18672 (ICLR 2026)".
- Makers' tables: "Model cards: Qwen3.6-35B-A3B, Qwen3.8-27B, Gemma 4 26B-A4B and 31B; Unsloth Gemma 4 QAT page" (status C).
- The Artificial Analysis gap: search snippets only; source not recorded in References.
- Offload speeds and flags: "Doctor-Shotgun, *llama.cpp MoE offload guide*, huggingface.co/blog/Doctor-Shotgun/llamacpp-moe-offload-guide", "llama.cpp PR #29887 (`--moe-cache-mib`), PR #22673 (MTP), PR #23398 (Gemma 4 MTP); server and fit-params READMEs" and "hackmd.io/@thc1006 (Qwen3.8-27B MTP on a 3090); dev.to/rosgluk (MTP on 16 GB); qiita.com/rS_alonewolf (Gemma 4 QAT on a 5070 Ti)".

**Proof.**
- Results: `Fractal\exam-kit\results\general-hard\m3-trial-gemma4-moe.jsonl`, `Fractal\exam-kit\results\general-hard\h0.jsonl`, `Fractal\exam-kit\results\bench\speed-trial-gemma4-moe.summary.json`, logs `Fractal\runtime\experiments\2026-11-22\moe\trials_m123.log`
- Code: `Fractal\exam-kit\src\general.rs`, `Fractal\exam-kit\src\pair.rs`, `Fractal\exam-kit\src\speed.rs`
- Check it yourself: `exam.exe general report results\general-hard\m3-trial-gemma4-moe.jsonl results\general-hard\h0.jsonl` (from `Fractal\exam-kit`)

**The idea behind it:** [Mixture of experts and routers](https://derwina-code.github.io/ai-academia/Study%20hub.html#moe), [Paired comparison and the sign test](https://derwina-code.github.io/ai-academia/Study%20hub.html#paired), [Hidden tests and held-out exams](https://derwina-code.github.io/ai-academia/Study%20hub.html#hidden)



## 14. Free card memory decides the speed settings (read 27 Nov 2026; measured here before the restart, the rest queued)

**What we saw.** With the monitor moved to the processor's AMD chip (26 Nov), Fractal's model still loaded 505 MiB
short of the RTX 5070 Ti, and the RTX showed 271 MB of *shared* memory: memory the driver keeps in system RAM. Task
Manager counted 6.8 GB for the desktop compositor (dwm.exe) on the RTX.

**What the night's reading says** (sources in References, "Night research pass, 27 Nov"):
- **Windows only re-decides which GPU drives the desktop at power-on**, when a driver is installed, or when an
  adapter is switched on or off. Moving a cable while running is none of these, so a full restart is the documented
  fix. Apps that started on the RTX keep it; Electron apps (Claude desktop) and browsers may ignore the per-app
  "Power saving" choice and need their own hardware acceleration turned off.
- **dwm.exe's 6.8 GB is an over-count.** Task Manager counts a shared surface once for every process using it; the
  per-adapter total (or nvidia-smi) is the real figure.
- **A spill is silent and costly.** When the card is full, the Windows driver moves the overflow into shared system
  RAM instead of failing; others measured decode falling 2 to 5 times (one 3080 Ti: 56 to 14 tokens/s). NVIDIA's
  "CUDA - Sysmem Fallback Policy: Prefer No Sysmem Fallback" for llama-server makes a bad fit fail loudly instead.
  The number to watch is shared memory with the model server running minus with it stopped (frames passed to the AMD
  chip use some shared memory by themselves).
- **llama.cpp's fit** keeps a margin (default 1,024 MiB; ours is 512) and moves what doesn't fit to the CPU.
- **Draft length (MTP).** On a single consumer card others find 2 or 3 tokens ahead best for Qwen3.8-27B (RTX 5090,
  Q4_K_M: 73.6 tokens/s with none, 104.8 at 1 ahead, 125.5 at 2, 133.6 at 3, 119.5 at 4; at q4_0 KV, 2 and 3 tie).
  Each level ahead costs memory: about 150 MB more per level, and 1 + n copies of the recurrent state per slot (about
  600 MiB at 3 ahead). That is why 2 ahead was *slower* here at 36K on 7 Nov (section 5): on a nearly full card the
  extra copies spill. The confidence cut-off (p-min 0.75, ours) cost about 14% on a 5090, and the n-gram guesser adds
  nothing on prompts it hasn't seen (0.97x), while repeated prompts flatter it up to 9x.
- **Several answers at once.** Drafting across slots works but is "highly suboptimal" upstream, and its gain is gone
  by about 4 streams; plain batching on one 16 GB card scaled 31.9, 53.9, 62.9 tokens/s at 1, 2, 4 streams (a dense
  27B on an RX 6900 XT). Each slot gets context / slots unless the KV cache is unified.

**What changed here because of it.** The queued sweep (Fractal academia 3.106) now has a plain no-drafting
baseline, 1 to 4 ahead with her settings, 2 and 3 ahead with the guessing layer alone and no cut-off, one arm that
separates the cut-off from the n-gram guesser, 3 ahead at 24K as the spill control, two passes in opposite order, and
dedicated and shared memory logged after every load. The slot test runs 1, 2 and 4 slots with and without drafting.

**How we know.**
- Our numbers: Fractal academia 3.104 (505 MiB short at the 20:28 reload; 15,376 of 16,303 MiB); the 271 MB shared
  reading on 27 Nov at 01:50 from Windows' `GPU Adapter Memory` counters; section 5 for the 7 Nov MTP table.
- Others' numbers: the night research report and its sources (Microsoft Learn on hybrid systems, the DirectX blog on
  Task Manager, KGP Talkie's Qwen 3.8 sweep, llama.cpp PR #23269 and issues #23184 and #30276, janhq/jan PR #9186,
  dev.to/pastgengamer, NVIDIA forums). Not measured here yet.

**Proof.**
- Report: `Fractal\reports\Night research for Lattice leads.md`; notes `Fractal\research_notes\Night research for Lattice leads\inference_speed.md` and `windows_vram.md`
- The sweep: `Fractal\runtime\leads\leads.ini`, `Fractal\runtime\leads\run_leads.sh`; after the restart `Fractal\runtime\desktop-move\after-restart.sh`

**The idea behind it:** [Speculative decoding](https://derwina-code.github.io/ai-academia/Study%20hub.html#spec), [Quantisation and the VRAM budget](https://derwina-code.github.io/ai-academia/Study%20hub.html#vram)



## 15. Looped transformers: more depth from the same weights (read 28 Nov 2026; not measured here)

**In short:** five models in Sebastian Raschka's *LLM Architecture Gallery* now run a block of their own layers more
than once for every token: Ouro-Thinking 2.6B, Nanbeige 4.2 3B, Dory1.0 4B, Inkling 2 Mini and GLM-5.4. Looping
saves memory for weights. It does not save reading time: every pass reads the looped layers again, so a looped model
writes at about the speed of its unrolled size. Unless the model shares it, every pass also keeps its own KV cache.
For us there is nothing to adopt yet. The one candidate is Inkling 2 Mini. Its maker's table puts it level with our
Qwen3.8-27B. Our llama.cpp build cannot load it, and current llama.cpp still has open bugs with it.

**How we heard of it.** The user sent a link on 28 Nov 2026 to Raschka's post on X (25 Nov 2026): "With yesterday's
GLM-5.4 release, there are 5 looped transformers in my LLM Architecture Gallery now. I see a trend :)". X refused
the request here, so the post itself was not opened. The gallery dates GLM-5.4 to 23 Nov 2026.

**What "looped" means** (the gallery's *Looped Transformer* page; the papers below):
- Some layers are stored once and applied several times. The hidden state that leaves one pass is the input to the
  next. Other names for it are "recurrent depth" and "looped depth sharing".
- The gallery counts the depth a token goes through like this:
  `layer applications = layers before the loop + (layers in the loop × passes) + layers after the loop`.
- The weights do not grow with the passes. The compute does, and so may the activation memory and KV cache,
  "depending on the implementation" (the gallery).
- The line of work, as the gallery and the papers give it:
  - Universal Transformers (2018) shared weights across depth and let each token position stop on its own.
  - Recurrent Depth (Geiping et al., Feb 2025) trained a 3.5B model on 800B tokens. It runs one block to any depth
    at test time and claims "a computation load equivalent to 50 billion parameters" on reasoning benchmarks.
  - Mixture-of-Recursions (2025) gives each token its own depth through a router.
  - Ouro (ByteDance, Oct 2025) pre-trains looped models at scale with a learned exit.

**The five** (the gallery's model cards, each checked against the maker's page where one loaded):

| Model | Maker, date | Stored size | What loops | Layer applications per token | Depth | Training | Licence |
|---|---|---|---|---|---|---|---|
| Ouro-Thinking 2.6B | ByteDance, 29 Oct 2025 | 2.6B, dense | the whole 48-layer stack, 4 passes | 192 | a learned exit gate in the paper; the released code runs all 4 passes, then picks | about 7.7T tokens looped from the start; reasoning SFT on about 8.3M examples | Apache 2.0 |
| Nanbeige 4.2 3B | BOSS Zhipin (Nanbeige LLM Lab), 21 Jul 2026 | 4B total, 3B without embeddings, dense | the whole 22-layer stack, 2 passes | 44 | fixed | 28T tokens looped from the start; SFT, RLHF, RLVR | Apache 2.0 |
| Dory1.0 4B | NVIDIA, 16 Oct 2026 | 4B, dense | a 20-block core between 8 input and 8 output blocks, 2 passes by default; the input is added back before each pass | 56 | set when loading: 1 to 4 loops | 6T tokens + 300B for long context; SFT, then GRPO | OpenMDW 1.1 |
| Inkling 2 Mini | Thinking Machines Lab, 20 Nov 2026 | 26.4B MoE, 3.4B unique active | layers 7–18, 3 passes; a gated message passes from one pass to the next | 48 (5.4B weights used per token) | fixed; a research variant trained with 1 to 5 passes is also out | experts pruned from 384 to 128, then 1T tokens distilled from a larger Inkling; SFT, RL on 2.2T tokens, on-policy distillation | Apache 2.0 (the gallery; the maker's release page names none) |
| GLM-5.4 | Z.ai, 23 Nov 2026 | ~750B MoE | layers 27–54, 2 passes | 106 | fixed; "adaptive compute" is named as future work | the pre-trained GLM-5 base converted by continued training; tokens not reported | "Not announced"; no open weights (GLM Coding Plan only; the API follows "the security assessment") |

**What the makers claim** (status C: their numbers, not checked by us):
- **Ouro** (paper): the 1.4B and 2.6B models "match the performance of SOTA LLMs up to 12B parameters". Ouro-2.6B
  scores 90.85 on MATH500 against 62.30 for Qwen3-8B, but 74.60 on MMLU against Qwen3-8B's 76.63. Looped or not, the
  models store about 2 bits of knowledge per parameter. The authors say loops help with *using* knowledge, not
  storing more of it.
- **Nanbeige 4.2** (report, section 2.1): two passes gave "the most favorable trade-off" and retain "approximately
  75% of the token efficiency" of a standard transformer. More passes gave "only marginal additional improvement"
  but slowed training and made it less stable. Training looped from scratch "performs significantly better" than
  converting a standard model. Its README gives SWE-Bench Verified 63.6 against 53.1 for Qwen3.5-9B.
- **Dory1.0** (model card): SWE-bench Verified 50.3, 59.5 and 61.8 at 1, 2 and 4 loops. Most of the gain comes from
  the second loop, so two loops are the default. More loops "reduce generated output tokens"; the card asks users to
  measure end-to-end latency themselves.
- **Inkling 2 Mini** (release and model card): it scores 20.1 on the Artificial Analysis Index v5.0, the same as
  Qwen3.8-27B in the maker's table. SWE-bench Verified is 79.2% against 77.8%, but it trails on Terminal Bench v2.1
  (71.6% against 73.0%). Looping the middle layers beat looping the last layers on 27 of 28 evaluations.
- **GLM-5.4** (Z.ai's overview): "comparable to 2T-3T parameter models". A 30B looped model, with the same parameter
  count and "only ~10% more total training compute", showed gains over the unlooped one. Output length fell 10–14% on
  GPQA-Diamond and MMLU-Pro. Its known weakness is "overly long 'marathon thinking' loops".
- **The makers disagree on one point.** Nanbeige found training looped from scratch better than converting an
  existing model. Z.ai says looped models trained from scratch "still lag behind unshared models under the same
  pre-training compute budget", so it converted GLM-5 instead. Their scales differ (3B against 750B), and neither
  claim is settled.

**What it means for this PC** (5070 Ti 16 GB, 31 GB RAM with 64 GB planned; our arithmetic from the sources, nothing
run here):
- **Fitting a stronger model in 16 GB.** This is the real gain. Weight memory follows the *stored* layers, so a lab
  can put more depth into the same file. Inkling 2 Mini stores 24 layers and runs 48.
  - Unsloth's files for it: UD-Q3_K_XL 13.63 GB, UD-IQ4_XS 15.73 GB, UD-Q4_K_XL 17.63 GB. Against their 8-bit
    file they keep the same top token 96.3%, 97.7% and 98.0% of the time.
  - So only a 3-bit file could sit wholly on the card, beside a KV cache and a compute buffer. The 4-bit files would
    need some experts in RAM, as with the MoE models in section 13. The 64 GB upgrade makes that easier.
  - The maker recommends "32GB or more of VRAM" for its own ~20 GB checkpoint.
  - The limit, from Ouro's paper: loops do not add stored knowledge (about 2 bits per parameter either way). A small
    looped model may reason like a bigger one, but it does not know more APIs or facts.
- **Speed per token.** Section 1's rule still holds: speed is the bytes read per token. Each pass reads the looped
  layers' weights again, so a looped model writes like its unrolled size, not its stored size.
  - Inkling 2 Mini reads about 5.4B weights per token, not 3.4B.
  - Ouro-2.6B at 4 passes reads its 48 layers four times.
  - Looping gives a small file, not a fast one.
  - Others measured Inkling-2-Mini UD-Q4_K_XL at 102.54 to 104.59 tokens/s on one RTX 5090 (llama.cpp PR #33058).
    That card has far more bandwidth than ours, so expect less here.
  - The claim that loops shorten answers (GLM-5.4: 10–14% fewer output tokens; Dory: fewer tokens) could win back
    part of the cost per *answer*. That is unmeasured.
- **KV cache.** Unless the model shares it, every pass keeps its own cache.
  - The gallery's figures per token, in bf16: Ouro 1.5 MiB, Dory 224 KiB, Inkling 2 Mini 192 KiB, Nanbeige 176 KiB,
    GLM-5.4 93 KiB (estimated).
  - Ouro at a 32K context would need 1.5 MiB × 32,768 = 48 GiB, three times this card (our arithmetic).
  - Sharing helps, but each model does it differently:
    - **Ouro's paper:** keeping only the last pass's cache while writing cut memory 4.00×. GSM8K went from 78.92 to
      78.85 and MATH-500 from 82.40 to 80.40. Reading the prompt still needs all four caches; sharing there cost
      ">10 points on GSM8K".
    - **Dory:** its "last-loop" caching keeps the cache at one loop's size.
    - **GLM-5.4:** the second pass reuses the first pass's sparse cache and adds only a 128-token window of its own.
      So "an extra loop only costs one sliding window of KV cache".
    - **Nanbeige:** sharing "reduces the KV-cache by half" but gave smaller gains, so it keeps a full cache per pass.
  - llama.cpp keeps a separate cache for every pass for both Nanbeige (PR #25994, "separate KV slots") and Inkling 2
    ("every visit keeps its own KV cache").
- **Does llama.cpp run them?** Checked on 28 Nov 2026 against llama.cpp master's architecture list, the PRs and our
  own build.
  - Our build is 0.7.0-dev, build 11946, commit 8ca4060b7, dated 28 Oct 2026. Its library knows `nanbeige`, but not
    `inkling2`, `inkling2_loop`, Ouro or Dory.
  - **Nanbeige 4.2:** merged upstream on 27 Jul 2026 (PR #25994), with weights shared and quantised KV not tested in
    review. Our build should load it; not tried. Its README still points to the authors' own fork.
  - **Inkling 2 Mini:** in mainline as `inkling2_loop` (PR #32694). Unsloth's mainline files need build b12611 or
    later. Older builds lose the expert scales on passes 2 and 3 and give perplexity "about 130 instead of 7.65".
    Two bugs were open on 27 Nov:
    - #32910: a prompt compute buffer of about 7.1–7.8 GB on CUDA whatever `-ngl` is. Others traced it to copies of
      the looped weights; a patch is proposed but not merged.
    - #32778: prompts over about 96 tokens give all-'?' output on Windows CUDA (b12619). `--no-op-offload` is a
      user's workaround.
    - PR #33058, to split looped models by the layers that hold weights, is open.
  - **Ouro:** PR #29823 has been open since 1 Oct 2026; not merged.
  - **Dory1.0:** PR #30306 is open. NVIDIA's card points to a build pinned to that PR (`dory.num_loops` sets the
    loops).
  - **GLM-5.4:** no open weights, so nothing to run.
- **Volta.** Nothing changes. The same rule holds there: memory follows stored weights, speed follows weights read.
  GLM-5.4's size class is out of reach in any case.

**Verdict.** Looping is a way for labs to get more depth from each stored byte. On our card it shrinks the file but
not the reading time per token. It also multiplies the KV cache, unless the model is built to share it. Nothing to
adopt now.

**Worth trying here, in order:**
1. Inkling 2 Mini against the 27B, on the hard general exam and paired, as in section 13. Only once llama.cpp fixes
   #32910 and #32778 and our build is past b12611. A download.
2. Nanbeige 4.2 3B as a small side helper, since our build already knows it. It is not a replacement for Fractal.
   A download.

**How we know.**
- The five models, their layers, passes, KV per token, training and licences: "Raschka, *LLM Architecture Gallery*,
  its model cards and its *Looped Transformer* page" (status R), read 28 Nov 2026.
- Ouro: "Zhu et al., *Scaling Latent Reasoning via Looped Language Models*, arXiv 2510.25741" (abstract, Tables 7–8
  and 14, section 6.1 read; R).
- Recurrent Depth: "Geiping et al., arXiv 2502.05171" (abstract only; S).
- GLM-5.4: "Z.ai, *GLM-5.4* overview, docs.z.ai" (R; its numbers C). Z.ai's blog page did not load here.
- Nanbeige 4.2: "arXiv 2607.22083, section 2.1" and its Hugging Face README (R; numbers C).
- Dory1.0: NVIDIA's model card (R; numbers C).
- Inkling 2 Mini: Thinking Machines Lab's release page and model card; Unsloth's GGUF README and its Mainline_Support
  README (R; numbers C).
- llama.cpp: `src/llama-arch.cpp` on master; PRs #25994, #32217, #32694, #32695, #33058, #29823 and #30306; issues
  #32910 and #32778 (R, 28 Nov 2026). Their states will change; check before acting.
- Our build's version and the architecture names in its library: checked here on 28 Nov 2026.
- Not verified:
  - the X post itself (X refused the request);
  - Z.ai's blog page;
  - the 2018 Universal Transformers and Mixture-of-Recursions papers (cited through the gallery, not read);
  - NVIDIA's table comparing Dory with other models (the layout came out garbled).
  - None of the speed or quality figures above was measured here.

**Proof.**
- Nothing built or measured; reading only.
- Check it yourself, in Fractal's llama.cpp folder: `llama-server.exe --version` (build 11946) and
  `findstr /m /c:"nanbeige" llama.dll` (prints `llama.dll`), then `findstr /m /c:"inkling2" llama.dll` (prints
  nothing).

**The idea behind it:** [Looped transformers](13%20Techniques%2C%20explained.md#looped-transformers-recurrent-depth), [Quantisation and the VRAM budget](https://derwina-code.github.io/ai-academia/Study%20hub.html#vram), [The KV cache](https://derwina-code.github.io/ai-academia/Study%20hub.html#kv), [Mixture of experts and routers](https://derwina-code.github.io/ai-academia/Study%20hub.html#moe)


## 16. Magnitude: a Rust engine that spreads a MoE model over card, RAM and SSD (read 10 Dec 2026; not run here)

**In short:** Magnitude is an open-source engine (Apache 2.0) written mostly in Rust. It runs mixture-of-experts
models that are bigger than the machine's memory. It keeps the most-used experts on the card, the next tier in RAM and
the rest on the SSD, and fetches experts before they are needed. Its own table puts our PC's class of hardware at
roughly 28 to 79 tokens a second on a 180B model at 2 bits. That is fast enough to be worth one measured trial here.
But section 13's lesson still stands: a model using 6B weights per word may lose to the dense 27B on hard work.
Nothing was installed or run.

**The headline, checked against the source.** TechRadar (9 Dec 2026) says a 64 GB MacBook runs a 180B model at about
56 tok/s. Magnitude's own benchmark page has no MacBook. Its 56 tok/s row is a **Mac mini M5 Pro with 48 GB**, running
Qwen 3.8 Flash Next at **2 bits (Q2_0, 66 GB file)** with speculative decoding on. The 64 GB MacBook seems to come from
an X post in the article's picture, which wasn't checked.

**How it works** (the maker's README and docs):
1. **Tiers.** The shared layers and the most-used experts go in graphics memory. The next most-used experts go in RAM.
   The rest stay on the SSD. The card must at least hold the experts active for one word.
2. **Prefetch.** On every word it predicts which experts come next and moves them SSD → RAM → card before the card
   asks, so the card waits less.
3. **Direct, read-only disk reads.** It bypasses Windows' or macOS's own swap and file cache. Nothing is written to
   the drive, so the drive isn't worn by writing.
4. **Kernels tuned on your own chip.** When a model is downloaded, it compiles and tunes its maths for that model on
   that exact card. Its own compiler, "Seismic", targets CPU, Metal, CUDA and Vulkan.
5. **A drafter per model** for speculative decoding (section 5): MTP heads, DFlash 2 or DSpark.
6. **Agent features:** prefix caches shared between sessions, KV memory that shrinks when a session goes idle, and an
   OpenAI-compatible API. One click connects Claude Code, Codex, OpenCode, Cline and others.
7. **It is its own engine, not a llama.cpp wrapper.** It reads GGUF files, but has its own scheduler and kernels.
   - Code: about 57 MB of Rust, plus CUDA, Metal and C++.
   - Releases: v0.3.20, 7 Dec 2026, on Windows, Linux and macOS, as a desktop app, a command line or Docker.

**Their numbers for the 180B** (Qwen 3.8 Flash Next: 180B total, 6B active, 512 experts with 10 used per word; Q2_0,
66 GB on disk; 64K context; speculative decoding on; Magnitude v0.3.20):

| Machine | Reading the prompt | Writing |
|---|---:|---:|
| RTX 5090 32 GB + 64 GB RAM, PCIe 5.0 SSD | 3,605 tok/s | 179 tok/s |
| DGX Spark, 128 GB | 2,070 tok/s | 93 tok/s |
| RTX 3090 24 GB + 64 GB RAM, PCIe 4.0 SSD | 1,044 tok/s | 79 tok/s |
| Mac mini M5 Pro, 48 GB | 874 tok/s | 56 tok/s |
| RTX 3060 12 GB + 32 GB RAM, PCIe 3.0 SSD | 738 tok/s | 28 tok/s |

- The same page also lists:
  - DeepSeek V4.1 Flash (552B, 249 GB file): 15 tok/s on the 3090 and 6 tok/s on the 3060;
  - Qwen 4 35B-A3B: 277 tok/s on the 3090.
- **The RTX 3060 row matters most for us.** Its 12 GB card and 32 GB of RAM hold 44 GB, less than the 66 GB file.
  The model still writes at 28 tok/s.
- Strata, as recorded in section 4, said this model needs at least 48 GB of RAM.

**What it would mean on this PC** (our estimate, not measured):
- **Our hardware:** a 16 GB card, 32 GB of RAM, and an NVMe drive that read 1.2 GB/s in a simple test (section 1).
- **Expected writing speed:** somewhere between the 3060 and the 3090 rows, so roughly 28 to 79 tok/s.
- **The drive is the unknown.** The 3060 machine's PCIe 3.0 drive should read about 3 GB/s. If ours really reads
  1.2 GB/s, every expert missing from memory costs more than in their test. The 1.2 GB/s was one single-thread read;
  Magnitude reads in parallel, so it may do better.
- **Reading a long prompt is the real cost for Fractal.** Studio's agent re-sends up to about 36k tokens on every
  tool step.
  - At the 3060's 738 tok/s, a fresh 36k-token prompt takes about 49 s.
  - The shared prefix cache should make later steps much cheaper, but that is not measured.
- **Disk:** 66 GB free for the model, plus the app.

**Why it may still not beat Fractal.**
- Section 13 measured four MoE models against the dense 27B. None matched it on the hard exam. The research there says
  reasoning tracks the weights used per word (6B here, 27B for Fractal).
- No score was found for Flash Next at 2 bits (section 4). The only coding score is for the 3-bit IQ3_S file.
- One user's agent task (section 4) took 43 min with Flash Next against 6.5 min with the 27B.

**What we can learn for our own Rust engine** (`lattice-llm`; llama.cpp moved into Rust):
1. **Tiered placement by how often each expert is used,** plus **prefetching**. This is the step past llama.cpp's
   `--n-cpu-moe` and `--moe-cache-mib` (section 13).
2. **Measure first whether a model has hot experts.** kimi-k3-in-c (section 7) showed a cache does nothing when a
   model uses its experts evenly. The rule stays: measure bytes read per word, not the cache's size.
3. **Tune kernels on the actual card at download time.** This is a later lattice-llm stage, not stage 1.
4. **Pair each model with its best drafter.** This is already lattice-llm Task 6 (speculation).
5. Magnitude's licence (Apache 2.0) lets us read its code and borrow ideas with credit.

**Downloaded, 10 Dec 2026 (owner's yes): not yet run.**
- What: the command-line version only (no desktop app), v0.3.24. The download was 95,586,833 bytes, from Magnitude's
  GitHub releases, the address its own installer uses.
- Checks:
  - the size and SHA-256 match the release record its installer checks;
  - all four programs carry a valid signature from "Magnitude AI Inc.".
- Kept in its own folder, with nothing added to PATH and nothing installed.
- It needs its background service (`magnitude serve`) running before it can even report this PC's hardware. That
  service benchmarks the card, so it hasn't been started.

**Verdict: a lead worth one measured trial, not adopted.** The trial would run Flash Next Q2_0 under Magnitude, paired
against Fractal's 27B:
- the hard general exam (the bar: 21 of 26);
- `exam bench speed`, plus the time to the first word on a 36k-token prompt.

It needs the owner's yes for two downloads: the Magnitude app (size not yet checked) and the 66 GB model. It should
run when the card is free. Until then this is a claim. The bigger hope is the RAM upgrade: with 64 GB of RAM, much
more of the model stays out of the SSD.

**How we know.**
- The TechRadar headline and the 64 GB MacBook claim: "Udinmwen, *Expensive AI workstations may be in trouble...*,
  TechRadar Pro, 9 Dec 2026" (status S).
- How it works, platforms, licence, agent features: "Magnitude README and `inference/README.md`,
  github.com/magnitudedev/magnitude" and the GitHub API's repo record (Apache-2.0, 14,155 stars, last push 9 Dec 2026)
  (status R, C).
- The speed table and machines: "magnitude.dev/benchmarks, v0.3.20 (7 Dec 2026)" (status R, C). These are the maker's
  own measurements.
- The 41 tok/s and 17 tok/s figures quoted in press: "Noles, *Magnitude Uses Your SSD to Run AI Models Bigger Than
  Your Memory*, The Neuron, 25 Nov 2026" (status R). They are older versions' numbers and differ from today's table.
- Our hardware, the 1.2 GB/s drive and section 13's results: earlier sections of this file.
- The 49 s and the 28 to 79 tok/s range: our own arithmetic from the table above.
- Model size: section 4 recorded Flash-Next as "125B" with about 6B or 3B active, and a 51B lookup table in RAM.
  Magnitude says 180B total, 6B active. Our guess is that 180B counts the lookup table (125 + 51 ≈ 176); not checked.

**Proof.**
- Nothing measured yet.
- Downloaded: `Fractal\runtime\downloads\magnitude-0.3.24\archive\magnitude-cli-only-windows-x64-msvc.tar.gz`,
  unpacked to `Fractal\runtime\downloads\magnitude-0.3.24\cli\` (`magnitude.exe --version` prints `0.3.24`).
- Check it yourself:
  - in PowerShell, `Get-FileHash` on the archive gives `d60609d6…181f`;
  - `Get-AuthenticodeSignature` on `cli\magnitude.exe` gives Valid, Magnitude AI Inc.;
  - open magnitude.dev/benchmarks for the "Qwen 3.8 Flash Next" table, and github.com/magnitudedev/magnitude for the
    README and the `inference` folder.


## 17. Small models on a phone or laptop's neural chip (read 10 Dec 2026; not run here)

**In short:** MacPaw Research ran a 2.6B model entirely on the Apple Neural Engine, the low-power AI chip in every
M-series Mac. Against the Mac's graphics chip it used 2.6 to 3.4 times less energy per request, answered 6 to 43 %
faster, and ran 19 to 20 °C cooler. Lattice has no Macs and this PC's Ryzen 5 7600 has no neural chip, so nothing here
runs on our hardware. Three of its lessons do carry over to Ruby's phone, Emerald and our own Rust engine.

**What they did** (the maker's page; every number is theirs):
- **Setup:**
  - Model: Liquid AI's LFM2.5-2.6B on Apple's Core AI (macOS 27), with a 328M DSpark drafter.
  - Compared against MLX on the graphics chip, at 4 and 8 bits, with and without speculation.
  - Machines: three Macs (M2 Pro, M3 Pro, M4 Pro).
  - Workload: 100 assistant requests of 800 to 2,600 tokens, plus long contexts up to 32K.
  - Energy was measured as whole-system power.
- **Quality:** 98.4 % top-1 agreement with the full model, against 99.0 % for MLX 8-bit.
- **M4 Pro, typical request:**
  - 57 J and 2.77 s on the neural chip;
  - 196 J and 3.45 s on the graphics chip at 8 bits with speculation;
  - 21 W against 48 W for the whole machine.
- **Laptop on battery (M3 Pro):** a projected 13.0 h against 7.1 to 8.6 h. This is projected from power draw, not
  run to empty.

**Why it works, and the lesson for us:**
1. **A neural chip reads weights slowly but does maths fast.**
   - Their measurements: 44 to 70 % of the graphics chip's memory speed, but 2.0 to 2.7 times its compute.
   - Writing one word at a time is limited by reading weights (section 1), so plain decoding was slow: 32 tok/s.
   - Checking a tree of up to 64 drafted words in one call lifted it to 137 tok/s, against 145 on the graphics chip.
   - **Lesson:** a chip like this pays only when each weight read serves several words (speculation, batching). This
     is the same reason lattice-llm Task 6 (speculation) matters.
2. **Weights on one chip, attention on another.** At long context the neural chip's attention slows down.
   - Their fix: keep the weight reads on the neural chip and send only the attention maths to the graphics chip.
   - At 32K tokens a step took 116 ms split, against 197 ms all on the neural chip.
3. **Put small helper models on a separate unit.**
   - Their test: a 350M router running next to chat.
   - On the graphics chip it slowed chat by 20 %; on the neural chip, by under 1 %.
   - **Lesson for Lattice:** small helpers should not share the card with the main model. Examples are routers, the
     auditor and voice recognition. On this PC that means the CPU; on Emerald, the small P2200 card (12).
4. **Choose where to run per request.** Battery, context length, how busy the card is and a low-power mode each
   favoured a different setup. This is a rule a router could apply.

**For Ruby's phone.** Most phones have a neural chip. Ruby's earlier voice tests found the bigger voice model
"borderline" on it (Ruby academia). Running her brain or a small router there could save battery and heat, but
it needs the phone maker's own toolkit, and would only pay with speculation or batching (lesson 1). A lead, not a plan.

**Verdict: read, not adopted.** No Apple hardware here. Lessons 1 and 3 go into lattice-llm and the team plan (12).

**How we know.**
- How we heard of it: "Hirna, post on X, 16 Oct 2026 (x.com/HirnaMariya/status/2110732701300920595)", quoting
  Krivoblotsky's post of 15 Oct 2026 (status R).
- Everything else: "MacPaw Research, *LLM inference on the Apple Neural Engine*,
  research.macpaw.com/projects/neural-engine" (status R; numbers C). The publication page behind it wasn't opened.
- "This PC has no neural chip": the Ryzen 5 7600 is a desktop chip, and desktop Ryzen 7000 parts have no NPU (from
  general knowledge, not checked here).

**Proof.**
- Nothing built or measured; reading only.
- Check it yourself: open research.macpaw.com/projects/neural-engine.

**The idea behind it:** [Speculative decoding](13%20Techniques%2C%20explained.md#speculative-decoding), [Mixture of experts and routers](https://derwina-code.github.io/ai-academia/Study%20hub.html#moe)

**The idea behind it:** [Mixture of experts and routers](https://derwina-code.github.io/ai-academia/Study%20hub.html#moe), [Quantisation and the VRAM budget](https://derwina-code.github.io/ai-academia/Study%20hub.html#vram), [Speculative decoding](13%20Techniques%2C%20explained.md#speculative-decoding)

## 18. Analog chips that do attention inside the memory (read 10 Dec 2026; a hardware watch item)

**In short:** a real research idea, but much smaller than the post says. No chip was built: it is a circuit design
tested in simulation, it speeds up only the attention step, and it was tried on GPT-2 (124M weights, about 200 times
smaller than Fractal's model). Nothing to buy or run. Worth watching as future hardware for Emerald or a later PC.

**What it is.** When a model writes each word, it reads back its memory of the conversation so far (the "KV cache")
for the attention step. On a graphics card that means moving the same data in and out of memory again and again,
which costs time and power. Researchers at Forschungszentrum Jülich (Germany) designed a chip where tiny
capacitors ("gain cells") both store that memory and do the attention maths in place, using analog voltages instead
of digital numbers. The memory is the processor, so the data never moves.

**What the post gets wrong.**
- It says "100x faster than an H100 and 10,000x less power". The paper names no H100. It compares with an RTX 4090
  and a Jetson Nano, and claims "up to two orders of magnitude" less time and "up to five" less energy, for the
  attention step only, not the whole model.
- No chip was made. The results are circuit simulations on a 28 nm design.
- "Matched GPT-2" holds on most tests (ARC, WinoGrande, HellaSwag, PIQA), but not all: on WikiText-2 the
  adapted version scored 39.97 perplexity against 37.37 for normal GPT-2 (lower is better), and it fell behind more
  on LAMBADA (49.49 against 40.06).

**The catches.**
- It uses a sliding window of 1,024 words, not the full conversation. Fractal reads prompts of 36,000 words or more.
- It swaps the model's softmax step for a simpler one, so an existing model has to be adapted and fine-tuned first.
- The capacitors leak: they hold their value for about 5 ms, so the memory has to be short-lived.
- Many parts still run digitally (converters, counters, adders; the paper doesn't show the rest of the model on it).

**What it means for Lattice.**
- Nothing to do now. No product, company or date exists.
- It confirms what our own measurements already say: on this PC, speed is limited by moving data, not by maths
  (sections 13 and 14). Ideas that move less data, such as speculation and batching (section 17) and smaller KV
  caches, are the ones that pay off on today's hardware.
- **Watch for:** a fabricated chip with measured results, a model bigger than 1B, and full-length attention. Any
  of those three would make it worth a second look for Emerald.

**How we know.**
- How we heard of it: "Superman (@thesupermannx), post on X, 9 Dec 2026 (x.com/thesupermannx/status/2130608315483005025)" (R).
- The paper: "Leroux, Manea, Sudarshan, Finkbeiner, Siegel, Strachan, Neftci, *Analog in-memory computing attention
  mechanism for fast and energy-efficient large language models*, arXiv 2409.19315 (v2, 25 Nov 2024)" (S). The
  post says it is now in a journal; the journal version wasn't opened.

**Proof.**
- Nothing built or measured; reading only.
- Check it yourself: open arxiv.org/abs/2409.19315 and its Table 1.

**The idea behind it:** [Quantisation and the VRAM budget](https://derwina-code.github.io/ai-academia/Study%20hub.html#vram)


## 19. Same model, four engines: 15 to 132 tok/s, and Basalt (read 12 Dec 2026; not run here)

**In short:** a user's careful test of Qwen4-35B-A3B on an RTX 4070 (12 GB) with 32 GB RAM. Only the engine and its
settings changed, and the writing speed went from 15 to 132 tok/s. The quality stayed the same across engines, on
small test sets. The fastest engine was a fork of **Basalt**, a newer engine built on Strata. The main Basalt is made
for Blackwell cards, which includes our RTX 5070 Ti. It also runs Fractal's model (Qwen3.8-27B), but its 27B setup
is a tight fit for 16 GB.

**How we heard of it.** The user sent the post's text and its chart on 12 Dec 2026. The chart is signed Bartosz
Ratajewski (brt.pl), tested 7–10 Dec 2026, with UD-IQ4_NL / Q4_K_XL files and subsets of 20–48 tasks.

**What the post measured** (status R: one person's runs, on small subsets):

| Engine and settings | Writing speed (median) |
|---|---:|
| LM Studio, default settings | 15.4 tok/s |
| llama-server with MTP | 77.4 tok/s |
| Strata, DFlash2 drafter, spec 6 | 113.6 tok/s |
| Basalt for RTX 40 (fork, v0.3.6) | 131.6 tok/s |

- Basalt also read a long document "over 7× faster" than llama-server.
- **Quality, local Qwen4 against Claude Sonnet:**

| Test (subset) | Qwen4 | Claude Sonnet |
|---|---:|---:|
| Tool calling (BFCL) | 44/48 | 44/48 |
| JSON with a schema | 20/20 | 20/20 |
| The author's own work tasks (3 runs each, after a grader fix) | 26/27 | 26/27 |
| Polish knowledge | 24/32 | 29/32 |
| Many constraints at once (IFBench) | 9/24 | 15/24 |
| Code (LiveCodeBench) | 15/24 | 24/24 |

  - Basalt was within one task of Strata and llama-server on every quality test.
- **What went wrong along the way, as the author reported it:**
  - The first Basalt fork ("Ada") reached 119 tok/s but dropped tool calling to 37–39 out of 48. Five tries to fix it
    changed nothing.
  - Two mistakes in round 1 were the author's own: a reply-length cap cut off a coding task, and one grader marked
    local models too low.
  - A thinking budget of 8k, 16k or 32k made no difference on single-answer tests.
  - Overclocking the RAM (EXPO 6000) gave a gain within noise and a frozen PC overnight.
- **A small LoRA fixed one defect.** In about 1 of 30 Polish texts, the model dropped a Chinese character into a
  sentence. An 18 MB LoRA fixed it, but made the work more than twice as slow, so the author turns it on only for
  texts going to clients.
- **The author's split:**
  - local for tool-calling automations, JSON, long documents and private data;
  - Claude for hard code, prompts with many constraints, and texts sent without editing.

**Basalt itself** (status S: its README and docs; its numbers C):
- **What it is.** A local engine forked from Strata (MIT). It adapts kernels from Infernix, NInfer and ggml. It is
  built for NVIDIA Blackwell (sm_120): RTX 50 cards and the DGX Spark. It runs on Linux and on Windows x64.
- **How it works.** It speaks the OpenAI and Anthropic APIs. It uses its own `.basalt` model packs, not GGUF files.
- **Its parts.**
  - The engine is C++ and CUDA.
  - The model chat formatting and the tools need Python 3.12 (`requirements.txt`; for example
    `serve/models/qwen4_encoding.py`).
  - Building it needs CMake, Ninja and Visual Studio 2022 on Windows.
- **The RTX 40 forks** (`FahadAlAlawi/basalt-RTX40`, `KurrynDev13/Basalt-Ada`) port it to the older Ada cards. They
  are not for us: our card is Blackwell, which the main Basalt supports.
- **Windows is second-class.** In its own words, quality "is not measured on Windows, and there are no headline
  benchmark numbers for it". Greedy answers can also differ between the Windows and Linux builds.
- **Fractal's model, Qwen3.8-27B:**
  - **The pack:** QUASAR's quantization-aware NVFP4 checkpoint, with a DFlash 2 drafter. On the card it takes
    **16.0 GiB with the drafter, 14.0 GiB without**, plus the KV cache. The 2.4 GiB embedding stays in RAM.
  - **The fit:** our card has 16,303 MiB (about 15.9 GiB). The drafter version cannot fit at all. The version without
    a drafter leaves under 2 GiB for context.
  - **Quality against BF16** (on its own ruler): KLD 0.026, top-1 agreement 92.8 %.
  - **Its speed numbers are all from an RTX 5090.** About 90 tok/s plain, 194–776 tok/s with drafting depending on
    the text, and prompt reading above 6,000 tok/s up to 64k.
- **Qwen4-35B-A3B on 16 GB.**
  - There are community "STQ" packs, including a 3.0-bit one meant for 16 GB cards (11.4 GiB of experts on the card,
    a 26.6 GiB file).
  - Experts that do not fit wait in RAM.
  - Its large n-gram table reads from the SSD.
  - The docs mention two RTX 5070 Ti cards reading a 520k-token prompt at 13,389 to 24,067 tok/s. There are no
    single-5070 Ti writing speeds.

**What it means for Lattice:**
- **The engine matters as much as the card.** Fractal already went from 50.7 to 75.4 tok/s with MTP plus n-gram
  drafting in llama.cpp (section 5). The post's llama-server number (77.4 on a 4070) matches that level. Strata and
  Basalt add another 1.5–1.7× in the post.
- **The 27B on Basalt is unlikely to fit our card usefully.** Whether a 35B-A3B on Basalt would beat Fractal's 27B on
  Fractal's own exams is an open question, and the one worth measuring (test each model on its own skill).
- **Basalt's Python server goes against the no-Python rule.** It would be a measured outside tool at most, like
  Magnitude (section 16), not part of Lattice. Its ideas are ones `lattice-llm` already works on: drafters and
  memory placement.
- **It backs the "Claude plans, a local model writes" split** (03 s17): the local model matches Claude on tool calls
  and JSON, and loses on hard code and many constraints at once.
- **The LoRA story is a model fine-tuning target:** one narrow defect that can be counted, fixed with a tiny add-on,
  checked by a before/after count, and switched on only where it pays (06 s19).

**How we know.**
- The test: the user's pasted post text and its chart (Bartosz Ratajewski, brt.pl, tested 7–10 Dec 2026) (R).
- Basalt: "jesdga95/basalt, README and docs/models/qwen38-27b.md, docs/precision/qwen38-27b.md,
  docs/models/qwen4-35b-a3b.md, docs/platforms.md" (read 12 Dec 2026; S, numbers C).
- The RTX 40 forks and their claimed 220–280 tok/s on an RTX 4080: their READMEs, found by search, not opened (R).
- Fractal's own speeds: section 5 here (`Fractal\runtime\experiments\2026-11-07\mtp\results.json`).

**Proof.**
- Nothing installed or run; reading only.
- Not kept: the chart image (a Facebook image link that expires; the numbers above are copied from it).

**The idea behind it:** [Speculative decoding](https://derwina-code.github.io/ai-academia/Study%20hub.html#spec), [Quantisation and the VRAM budget](https://derwina-code.github.io/ai-academia/Study%20hub.html#vram)

## 20. A 125B model on an old Z840: Strata tuned from 28 to 45 tok/s (read 13 Dec 2026; not run here)

**What it is.** A post the owner pasted on 13 Dec 2026, with two screenshots of the author's benchmark page. The
author runs **Qwen3.8-Flash-Next** (125B mixture-of-experts, 6B read per word, IQ3_S) through **Strata** on an
**HP Z840**: two 22-core Xeon E5-2697A v4, 128 GB DDR4-2133 (they measure 52 GB/s), an RTX 2060 12 GB (Turing,
sm_75) and a Quadro M5000 (Maxwell, sm_52), PCIe 3.0. It's the same chassis, model, size and engine Emerald is planned
around (Emerald academia 3.6).

**Their numbers** (one person's runs, their own benchmark tool `dsbench`; 3 runs each):

| Setup | Writing, 4K prompt | Reading the prompt |
|---|---|---|
| Strata 0.2.26, tuned, RTX 2060 only | 28.3 tok/s | 657 tok/s |
| Their fork `ds-moe` 0.3.4, 2060 + M5000, prose | 38.4 tok/s (+36%) | 647 tok/s |
| Same, structured C++ code | 45.6 tok/s (+61%) | 645 tok/s |
| Same, a short 84-token code prompt | 53.5 tok/s (mean 52.1 ± 6.3) | – |

Picking up a 9K-token conversation again took 0.8 s, from Strata's saved state.

**The three changes that did it:**
1. **Skip the drafter when a copy already wins.** Strata guesses ahead two ways: a small drafter (MTP) and copying a
   matching earlier stretch of text ("suffix" matching). The drafter kept running even when the copy already had a
   good guess. Skipping it (`STRATA_MTP_SKIP_ON_SUFFIX=1`) cut drafter rounds by two thirds and added 15%. This is
   why code (repetitive, easy to copy) gains more than prose.
2. **Turing defaults.** Strata had no settings branch for sm_75 cards. Turning on 14 settings that give identical
   output cut 2.6 ms off each round's wait.
3. **"Hot expert" room sized to the real card.** Strata assumed a 24 GB main card when deciding which experts live on
   the GPU, so a 12 GB card left popular experts on the processor. Scaling the threshold to the card's real room
   (2,850 slots), capping the share sent over PCIe 3.0 at 15%, and splitting work between the two processors 52.5/47.5
   took the median from 44.2 to 51.7 tok/s.

**What to doubt.**
- One person's report, on their own tool, three runs. The checks that output is unchanged are their own script.
- Their fork isn't published yet, and the three fixes aren't in Strata yet ("we're preparing 3 PRs").
- The headline 53 tok/s is short code prompts, where copying wins most. Long prose is 38. Their best case, 63 tok/s,
  is on highly repetitive text.
- Prefill dropped 1.8% (657 to 645 tok/s), a small cost for the speed gain.

**For Emerald** (saved-up list item 21):
- **Same box, different insides.** Emerald has one 6-core Xeon and 64 GB at 1,866 MT/s, about half their memory speed.
  It also has two V100 16 GB cards, which have far more graphics memory and memory speed than a 2060. So more hot
  experts fit on the cards and less depends on the slow RAM. Another user already reported 50–74 tok/s for this model
  on 2× V100 with 64 GB (Emerald academia 3.6). This post doesn't set a new ceiling for Emerald, but it gives tuning
  knobs worth trying.
- **What carries over:**
  - the drafter skip, for any card;
  - sizing the hot-expert threshold to the real room on the V100s;
  - the PCIe 3.0 cap, since the Z840's slots are PCIe 3.0.
- **What doesn't:**
  - the dual-processor split (Emerald has one processor);
  - the Turing defaults, which would only help the T10 (sm_75), not the V100s (sm_70).
- **The test, once Emerald's cards run:** Strata with defaults, then each knob alone, on the same 4K prose and code
  prompts. Keep a knob only if it's faster with the same answers.

**How we know.** The post's text and two screenshots as the owner pasted them (13 Dec 2026). No link or author
was given, and nothing was checked against Strata's code.

**Proof.** Nothing run here; reading only.

**The idea behind it:** [Mixture of experts and routers](https://derwina-code.github.io/ai-academia/Study%20hub.html#moe)


## 21. Which Qwen4-35B build for this PC: every family scored (read 14 Dec 2026; one already run here)

**In short:** all Qwen4 "35B" builds on Hugging Face are the same model, Qwen4-35B-A3B, repackaged about 200
times. Sorted into 25 families and scored for this PC (RTX 5070 Ti 16 GB, 32 GB RAM, llama.cpp on Windows) and
Fractal's work (Rust code, tool calls, logic), the winner is the **ISTA-DASLab GSQ-RCO IQ3_XXS** build. It is
already on the PC and was already run on Fractal's exams on 9 Dec (unrecorded until now). The one build worth a
download to test against it is **Ora 3.5bpw**, the only one shown to keep multi-step tool calling intact.

**Where it came from:** a Facebook post in the "Open Source, Local LLM & AI Agent" group (14 Dec 2026): an RTX 4060
Ti 8 GB with 32 GB RAM reaching 104.5 tok/s with UkisAI's Swift-Qwen4-35B-A3B (GSQ-RCO IQ3_XXS) on the Strata
engine, from 5–12 tok/s on default llama.cpp and 77.8 tuned. The writer says 104.5 is a short warm run, not a
long-chat average.

**Why it can run on small cards at all:**
- **Mixture of experts:** 35B weights, but only 3B work on each word, so speed is that of a small model.
- **The n-gram table:** about 20B of the parameters are a lookup table that llama.cpp reads from the SSD or RAM,
  never the card. So the file looks huge (37 GB at Q4_K_M) but the part that needs the card is much smaller.
- **Even so, the card part of a plain Q4_K_M is about 22 GB.** On 16 GB it spills experts to RAM and slows down.
  The builds that fit whole are the 2.6–3.5-bit ones made with smarter methods (below).

**Already measured on this PC (9 Dec 2026; ISTA GSQ-RCO IQ3_XXS, Q8_0 table, llama.cpp router):**

| Test | Qwen4-35B-A3B IQ3_XXS | Fractal now (Qwen3.8-27B IQ4_XS) |
|---|---|---|
| Speed set, 8 long answers | **117.6 tok/s**, first word after 1.1 s | 75.4 tok/s (with MTP + n-gram drafting) |
| Hard exam, check before each reply (26 tasks) | 21 of 26 | 23 of 26 (fixed 1, broke 3, p = 0.63) |
| Hard exam, plain | stopped after 8 tasks (5 passed) | 21 of 26 |

So it is about 1.6× faster and a little behind on the hard exam. The gap of 2 tasks is within chance, and the plain
run never finished. Not a reason to switch yet; a reason to finish the test.

**How each family was scored** (out of 100): fits the card and runs in our llama.cpp on Windows (20); coding kept
against the full model, on real tests (25); tool calls kept (15); who made it and how well they tested (15);
already measured here (10); speed (10); vision kept and a clean licence (5). Facts come from each model card (27
read); every benchmark is the uploader's own, none independent.

| # | Build (family) | What it is | Card part / fits 16 GB? | Evidence | Score |
|---|---|---|---|---|---|
| 1 | **ISTA-DASLab GSQ-RCO IQ3_XXS** | Smart mixed-bit quant from a university lab, with a paper | 14.03 GB, yes | LiveCodeBench v6 71.24 vs 70.86 full, Terminal-Bench 62.9 vs 61.8, DeepSWE 63.7 vs 62.8 (100.2 %); BFCL multi-turn 49.2 vs 56.5 (Ora's test); **run here** | **89** |
| 2 | **Ora Computing 3.5bpw** | Smart quant, scale tuning | 14.0 GB, yes | Keeps 99.7 % overall; BFCL multi-turn 56.1 vs 56.5, MBPP+ 86.2 vs 87.0; tested in vLLM, not llama.cpp | **77** |
| 3 | ISTA GSQ-RCO IQ3_S | Same lab, bigger | 15.11 GB, too tight with context on Windows | 98.4 %, LiveCodeBench 72.19 | 70 |
| 4 | sergiogmn Cyber (GSQ-RCO IQ3_XXS) | Refusals removed, then ISTA's quant | 14.03 GB, yes | Tool calls 98.9 % vs 94.4 % stock (90 items), LiveCodeBench hard 12 vs 13 of 32 | 69 |
| 5 | ISTA GSQ-RCO Q2_K_XL / IQ2_S | Same lab, smaller | 12.96 / 11.88 GB, yes, room for long context | 96.0 % / 95.3 %; Terminal-Bench drops 6–7 points | 68 |
| 6 | UkisAI Swift (GSQ-RCO IQ3_XXS) | A fine-tune for agents, then ISTA's quant (the post's model) | 14.03 GB, yes | Full model: Terminal-Bench 70.1 → ~77.1, LiveCodeBench 65.0 → 72.2, 48 % less thinking; its quants have only a drift number (KLD 0.145); Q4_K_M loses 3.2 GPQA | 66 |
| 7 | Cloudroom 2bit | Refusals removed, own 2-bit mix | 11.7 GiB, yes | HumanEval-50 96 %, Tool-Call-10 100 %: tiny tests | 58 |
| 8 | unsloth UD quants | Plain trusted quants | Q2_K_XL fits; Q4 does not | No task scores (benchmarks "being finalized") | 55 |
| 9 | nokeepai Unbound | Refusals removed and retuned | 23 GB main file, spills to RAM | Tool-Eval 87.0 → 91.7 on the full model only | 45 |
| 10 | Basalt (STQ 16 GB pack, jesdga NVFP4) | Own engine format | Fits on a 5070 Ti in Basalt | 333.8 tok/s chat, 740.6 structured on a 5070 Ti; coding 62 of 76, tied with NVFP4; needs Linux and a Python server | 45 |
| 11 | bartowski Q4_K_M and family | Plain trusted quants | ~22 GB, spills | Drift only (KLD) | 47 |
| 12 | Strata packs | Own engine format (the post's engine) | Compact 11.5 GB | Speed claims only; outside engine | 44 |
| 13 | ggml-org | llama.cpp's own reference quants | Sizes not given; Q4 spills | None | 43 |
| 14 | AtomicChat / OpenUncensored / Heretic / OBLITERATED / abliterated (about 60 repos) | Refusals removed | Mostly Q4 (spills); GSQ copies fit | Drift numbers at most; no coding scores | 30–40 |
| 15 | AgentionAI AP | Own quant layout | ~21–23 GB, spills | Drift against its own Q8 only | 36 |
| 16 | AtomicChat Pi-LoRA | A fine-tune for agents | 21+ GB | Not stated | 35 |
| 17 | Gryphe StyleTune | Writing-style fine-tune | Spills | Drift only; not our job | 30 |
| 18 | LookAtMyQuant | Own runtime | 14.7 GB | Reasoning only, own engine | 30 |
| 19 | NInfer | Own engine format | 19.6 GB, no | Speed only | 20 |
| 20 | rico03 Claude-Opus distilled | Fine-tune on Claude answers | Q4 36 GB, spills | Admits reasoning loops, no scores, no vision | 20 |
| 21 | DavidAU Turbo-Brilliance | Marketing claims | Q4 22 GB on card | None measurable | 20 |
| 22 | Veloxy "A9B" | Changed to 9B active | 27+ GB | No method given | 20 |
| — | Qwen official BF16 / FP8, MLX, NVFP4 for vLLM | Full model, Mac and server formats | 69 GB card part, or not llama.cpp | The yardstick, not a candidate | — |
| — | RadixArk DFlash2 | A draft helper, not a model | — | Speeds up Basalt/tintero; not our llama.cpp | — |

**What it means for Lattice:**
- **Finish the test on the build already here first** (no download): the plain hard exam, all 26, and the Rust
  exam with the compiler loop (156), against Fractal on the same tests. Speed is already known.
- **Then Ora 3.5bpw, only if tool calls look weak.** Fractal's agent lives on multi-step tool calls, and that is
  exactly where Ora beats ISTA (56.1 against 49.2). Its first file is 15.49 GB from huggingface.co/oracomputing;
  it may share the n-gram table already here, which would save the 11.5 GB table download (to be checked first).
- **Swift is the interesting third:** the only build claiming better agent coding than the full model, and the
  post's own pick. Its gains were measured on the full model, not its small builds, so it needs our own test.
- **Skip the refusal-removed builds** for Fractal: none shows coding scores, and Quartz's own no-refusals test
  (14 Dec) gave empty answers to 18 of 20 questions.
- **Engines:** Strata and Basalt beat llama.cpp on speed (Basalt 334–741 tok/s on this very card), but they are
  outside, non-Rust engines; their ideas belong in `lattice-llm` (section 19).

**How we did it:** read the post (14 Dec 2026); listed every Hugging Face model matching "Qwen4-35B" (200, by
downloads); read the 27 most-used or most distinct model cards as text only (a helper pulled out sizes, engines,
licences and benchmark numbers, `scratchpad\q4-facts.md`); grouped the rest by kind; scored each family on the
rubric above; and found the unrecorded 9 Dec run in `Fractal\exam-kit\results` (`bench\speed-qwen4`,
`general-hard\q4-qwen4`, `q4C-qwen4`) and `runtime\logs\qwen4-test.log`.

**Proof.** The 9 Dec numbers are from those result files. Everything else is the uploaders' own testing, read and
not repeated here. Nothing was downloaded.

**The idea behind it:** [Mixture of experts and routers](https://derwina-code.github.io/ai-academia/Study%20hub.html#moe)
