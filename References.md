# References

**Status key:**
- **R:** read during the projects;
- **S:** summarised from search results, abstracts or press coverage;
- **B:** background, a well-known paper the work builds on;
- **C:** a claim by the maker, not checked by us.

## Papers

| Source | Topic | Used in | Status |
|---|---|---|---|
| Behrouz, Hashemi, Javanmard, Mirrokni. *Language Models Need Sleep*, arXiv 2606.03979 (2026); Google Research blog, 27 Oct 2026 | Consolidation and dreaming | 05, 06 | R |
| Lindenbauer et al. (JetBrains). *The Complexity Trap*, arXiv 2508.21433 | Masking vs summarising context | 04 | R |
| Xu, Chen, …, Lee, Pfister. *Harness²: Recursive Agent Harnessing for an Open World*, arXiv 2610.14224; github.com/google-research/harness2 (its `core/prompts.py` and `core/library.py` read 13 Nov 2026) | Harness refinement | 03 | R |
| Zhang et al. *Agentic Context Engineering* (ACE), arXiv 2510.04618 | Growing playbooks | 06 | S |
| Ilharco et al. *Editing Models with Task Arithmetic*, arXiv 2212.04089 | Fine-tunes as changes that add and scale | 06 | B |
| Wortsman et al. *Model soups*, arXiv 2203.05482 | Averaging fine-tuned weights | 06 | B |
| Yadav et al. *TIES-Merging: Resolving Interference When Merging Models*, arXiv 2306.01708 | Trim, elect signs, merge | 06 | B |
| Yu et al. *Language Models are Super Mario* (DARE), arXiv 2311.03099 | Drop changes at random and rescale | 06 | B |
| Zheng et al. *Weak-to-Strong Extrapolation Expedites Alignment* (ExPO), arXiv 2404.16792 | Pushing a fine-tune further by arithmetic | 06 | S |
| *Family Matters*, arXiv 2510.00810 | Merging small LLMs: merged models weaker than their parts in one language study | 06 | S |
| *Compress then Merge*, arXiv 2606.03723 | TIES-style merges leave the space the LoRAs span; plain addition preferred | 06 | S |
| *Merge to Mix*; *MergeMix*, arXiv 2601.17858 | Averaged fine-tunes as a cheap stand-in for training on a data mixture | 06 | S |
| *Self-Improving AI Coding Agents Through Accumulated Behavioral Rules*, arXiv 2607.13091 | Rules as files | 06 | S |
| Gutiérrez et al. *HippoRAG*, arXiv 2405.14831; *HippoRAG 2*, arXiv 2502.14802 | PageRank recall | 05 | B |
| Xu et al. *A-MEM*, arXiv 2502.12110 | Linked notes | 05 | B |
| Park et al. *Generative Agents*, arXiv 2304.03442 | Reflections | 05 | B |
| Brin & Page (1998); Haveliwala, *Topic-Sensitive PageRank* (2002) | PageRank | 05 | B |
| Singh et al. *Beyond Human Data* (ReST-EM), arXiv 2312.06585 | Self-practice | 06 | B |
| Leviathan, Kalman, Matias. *Fast Inference from Transformers via Speculative Decoding*, arXiv 2211.17192 | Speculative decoding | 01 | B |
| Gloeckle et al. *Multi-token Prediction*, arXiv 2404.19737; DeepSeek-V3 report, arXiv 2412.19437 | MTP | 01 | B |
| Liu et al. *KIVI*, arXiv 2402.02750 | Low-bit KV cache | 01 | B |
| Dettmers et al. *QLoRA*, arXiv 2305.14314 | Fine-tuning | 06 | B |
| *Wait, We Don't Need to "Wait"!*, arXiv 2506.08343 | NoWait | 06 | S |
| *ThinkBrake*, arXiv 2510.00546 | Loop stopping | 06 | S |
| Fu et al. *Deep Think with Confidence*, arXiv 2508.15260 | Confidence stopping | 10 | B |
| Turner et al. *Activation Engineering* (ActAdd), arXiv 2308.10248 | Steering vectors | 06 | B |
| Mündler et al. *Type-Constrained Code Generation*, arXiv 2504.09246 | Type errors in AI code | 03 | S |
| SWE-bench Multilingual; Multi-SWE-bench, arXiv 2504.02605 | Languages for agents | 03 | S |
| Cassano et al. *MultiPL-E*, arXiv 2208.08227 | Rust benchmark | 03 | B |
| Liu et al. *EvalPlus* (HumanEval+, MBPP+), arXiv 2305.01210; Jain et al. *LiveCodeBench*, arXiv 2403.07974 | Code evals | 02 | B |
| *Online Vector Quantization with Near-optimal Distortion Rate* (TurboQuant), arXiv 2504.19874 | Vector compression | 05 | S |
| CTXAgent 2610.34425; Self-GC 2607.00692; *LLM Agents Are Latent Context Managers* 2606.30005; TokenPilot 2606.17016; SWE-Pruner 2601.16746; *Harness Design for Coding Agents* 2609.20804 | Context-management leads | 04 | S |

## Software, docs and model cards

| Source | Topic | Status |
|---|---|---|
| Unsloth docs, *Dynamic 2.0 GGUFs* | Per-layer quantization with a chat-tuned calibration set; judged by KL divergence (maker's numbers) | C |
| *Laguna-S-2.1 β imatrix calibration study* (Hugging Face) | What the calibration text does to an importance matrix; helps most at low bit widths (their claim) | S |
| llama.cpp, `llama-imatrix` and `llama-quantize --imatrix`, as run on 12 Nov 2026 | Importance-matrix quantization; with a matrix, the Q4_0 file came out with its first three `ffn_down` tensors (of 28) as Q4_1 | R |
| llama.cpp b11946: router mode, `--spec-type draft-mtp / ngram-mod` (PRs #22673, #23269) | Inference | R |
| hydro-project/infinity on GitHub (Apache 2.0; not run here) | Agent runtime | C |
| Qwen model cards (Qwen3.8-27B, Qwen3.5-4B, Qwen3-TTS) | Sampling, thinking, voice | R |
| NVIDIA CUDA 13 release notes (Volta removed); RTX 5070 Ti spec (896 GB/s) | Hardware | R / S |
| Microsoft Docs: `Windows.Media.Ocr`, `Windows.Data.Pdf`, DPAPI | OCR, secrets | R |
| RFC 5545 (iCalendar), RFC 3501 (IMAP) | Calendars, mail | B |
| lyogavin/airllm (README) and its 2023 blog post | Layer streaming | R |
| Anthropic, *Agent Skills* (Oct 2025) | Skills | B |
| Anthropic, context editing and compaction guidance; Manus, *Context Engineering for AI Agents* | Context | S |
| turbovec (github.com/RyanCodrai/turbovec, PyPI) | Vector search | R, benchmarks C |
| Understand-Anything (Egonex-AI); Graphify (Graphify-Labs) | Code graphs | S |
| Strata (Niko1221/Strata); Qwen3.8-Flash-Next model card | MoE on consumer hardware | S, C |
| WiCi Infer product page; "Running 800B-Parameter LLMs on Consumer Hardware with InferSSD" (WiCi Research, 29 Oct 2026); wici-ai/inferssd | 800B-class MoE models with experts streamed from the SSD; the five mechanisms; drive wear from heavy reading | R, C |
| kimi-k3-in-c (FareedKhan-dev/kimi-k3-in-c), README; found through an Instagram reel by princegupta.ai | A 2.78T-parameter MoE streamed from disk in 8 GB of RAM; careful measuring of memory limits, storage and caches | R, C |
| Kyutai Unmute; Pipecat; LiveKit Agents (turn detection) | Streaming voice | S |
| Voice models on Hugging Face/PyPI: Kokoro, Silero VAD, Smart Turn v3, Moonshine, Qwen3-TTS, Chatterbox Turbo, Breeze TTS 2, CosyVoice2, OmniVoice, Kyutai TTS, Parakeet | Voice | S, speeds C |
| VoiceStudio (debpalash/VoiceStudio) | Voice tooling | S |
| BentoML, Picovoice and findskill.ai TTS round-ups; channel.tel latency budget | Voice speed | S |
| Piper (piper1-gpl) training docs | Phone voice training | R |

## Blogs, posts and reels

| Source | Topic | Status |
|---|---|---|
| Data Meerkat, *I built my "AI Brain" in Obsidian. Then I had to tear it down* | Graph memory | R |
| A Reddit post on a ~15-year personal Obsidian vault (pasted by the user) | Folding, merging, use counts | R |
| Huw Prosser, "Some thoughts on JARVIS" (huwprosser.com, 12 May 2026), Rose reels | Two-speed assistants | R |
| tonythetechie (Kara) reels and comments | AI interfaces | R |
| Thinking Machines "interaction models" (press coverage) | Full-duplex assistants | S |
| cooper.simson, "I don't think you should build AI agents anymore" (reel) | Playbooks, not agents | R |
| rick_morty.tech, reel on Rust for AI-written code | Languages | R |
| charlieautomates, "BASE" second brain (reel) | Memory products | R |
| marc.kaz, reel on turbovec | Vector search | R |
| lukebuildsai, "Azaris" (reel) | Agent platforms | R |
| GrindPilot documentary (8 Nov 2026) and Fractal's review of it | Game agents, exams, brains | R |
| ariacodez, reel "change one word in a GitHub URL" (19 Sep 2026): gitdiagram, gitingest, github.dev, DeepWiki, GitMCP | Agents reading code repos | C |
| 3eyes.iii, reel on Pino (29 Oct 2026); pinos.world pages "How Pino works", "Pino's brain", "Pino's memories" and developer docs with their live data; three.js forum post (23 Aug 2026); github.com/pino-the-bird | A long-running AI character: needs, small memory, add-only character sheet | R |
| 3eyes_iii, article on X "Pino - An Autonomous AI bird living in a small town on the internet" (could not be opened; search summary only) | Model tiers, fallbacks, memory files | S |
| algorithmswithpeter, reel "Stop paying for APIs" (18 Oct 2026); the list it matches, public-apis/public-apis on GitHub, README counted 12 Nov 2026 (2,378 services, 52 categories, 29 MCP servers) | Free data services as tools for an assistant | R |
| itisjiwan, reel on Infinity (26 Oct 2026); AWS Open Source blog, *Introducing Infinity: a runtime for extreme agent concurrency* (23 Oct 2026); The Agent Report, *AWS Infinity Fits 75,000 Idle Agents in 8 GB — Until You Count the Turns*; PBX Science and datastudios.org write-ups | Agents put down at tool calls and picked up again | S |
| Dr. Alvaro Cintas, weekly AI news reel (Instagram, Nov 2026): Hy-MT2, Qwen-Image-2.1-Turbo, REA, Alook, PhotoCraft, MiMo-V2.6-Pro; caption read 14 Nov 2026 | News; one lead | 10 | S |
| NVIDIA: the 580 driver branch is the last for Maxwell, Pascal and Volta (2025 notice; NVIDIA developer forum, Jan 2026: V100 ignored by 590) | Volta's set-up | 11 | S |
| Kumbong, Khare, Mlauzi, Woen, Ding, Buchanan, Arora, Mirhoseini, Ré. *Next-Concept Modeling: Fast, Parallel Coarse-to-Fine Text Generation.* arXiv 2610.14162 (Oct 2026); Hazy Research blog, 12 Oct 2026; code github.com/HazyResearch/ncm (MIT). Abstract, blog and README read 16 Nov 2026 | Coarse-to-fine generation | 01 | S |
| Floorplan, github.com/haydenschmitty/floorplan (README, plugin manifest and package.json read 14 Nov 2026; MIT, v0.8.0); named by a comment under the gittested reel | Codebase maps | 10 | S |
| Obscura, github.com/h4ckf0r0day/obscura (README read 14 Nov 2026; Apache-2.0); named by the top comment under the prompts_backlog reel, not by the reel | Headless browser for agents, in Rust | 03 | S |
| Lightpanda, github.com/lightpanda-io/browser (README read 14 Nov 2026; AGPL-3.0); reel by prompts_backlog (5 Nov 2026), which doesn't name it | Headless browser for agents | 03 | S |
| Makazhan, A. *Exact Layer Streaming: LoRA Fine-Tuning of an 8B Model on a 4 GB Laptop GPU*, v3, Zenodo 2026, doi 10.5281/zenodo.21918325; the Soup README, github.com/MakazhanAlpamys/Soup (v0.77.2, read 14 Nov 2026); reel by martintrainhard (1 Sep 2026) | Layer streaming for training | 06 | S |
| champmack, reel "Claude can now watch YouTube videos for you and learn any skill" (5 Nov 2026), caption only; the skill it offers was not seen | Learning from videos | C |

## Self-improvement research pass (21 Nov 2026; for 06 section 10)

| Source | Topic | File | Status |
|---|---|---|---|
| Agrawal et al., *GEPA: Reflective Prompt Evolution Can Outperform Reinforcement Learning*, arXiv 2507.19457; github.com/gepa-ai/gepa | Prompt optimisation | 06 | S |
| Sarukkai et al., *Self-Generated In-Context Examples Improve LLM Agents*, arXiv 2505.00234 | Experience reuse | 06 | S |
| Ouyang et al., *ReasoningBank*, arXiv 2509.25140; Google Research blog | Lessons from failures | 06 | S |
| *Training-Free GRPO*, arXiv 2510.08191 | Lessons from group comparison | 06 | S |
| Wang et al., *Agent Workflow Memory*, arXiv 2409.07429; Suzgun et al., *Dynamic Cheatsheet*, arXiv 2504.07952 | Experience reuse | 06 | C |
| Lin et al., *Sleep-time Compute*, arXiv 2504.13171 | Idle-time thinking | 06 | C |
| Robeyns et al., SICA, arXiv 2504.15228; Zhang et al., *Darwin Gödel Machine*, arXiv 2505.22954 | Self-modifying agents | 06 | S |
| Li et al., S*, arXiv 2502.14382; Brown et al., *Large Language Monkeys*, arXiv 2407.21787 | Best-of-n with checkers | 06 | C |
| Thinking Machines, *On-Policy Distillation* (blog, 2025) | Distillation | 06 | R |
| *Reinforcement Learning for Reasoning in Small LLMs*, arXiv 2503.16219; Yue et al., arXiv 2504.13837; *Spurious Rewards* and its contamination critique, arXiv 2507.10532 | RL on small models | 06 | S |
| Shenfeld et al., *RL's Razor*, arXiv 2509.04259 | Forgetting | 06 | S |
| Qian et al., *ToolRL*, arXiv 2504.13958 | Tool-use RL | 06 | S |
| Ethayarajh et al., KTO, arXiv 2402.01306 | Preference training | 06 | C |
| Panickssery et al., *LLM Evaluators Recognize and Favor Their Own Generations*, arXiv 2404.13076 | Self-preference | 06 | S |
| Hamidieh et al., arXiv 2604.17112; Gorbett and Jana, arXiv 2603.25450 | Cross-model disagreement | 06 | S |
| Zhong et al., *ImpossibleBench*, arXiv 2510.20270; EvilGenie critique, arXiv 2511.21654 | Reward hacking | 06 | S |
| METR, *Recent frontier models are reward hacking* (5 Jun 2025) | Reward hacking | 06 | S |
| Anthropic, *Natural emergent misalignment from reward hacking*, arXiv 2511.18397 | Reward hacking | 06 | S |
| Subramaniam et al., *Multiagent Finetuning*, arXiv 2501.05707 | AIs training each other | 06 | S |
| vLLM forum, *Support for V100 (sm_70) on vLLM 0.20* | Volta's set-up | 06 | S |

## Hardware outlook (21 Nov 2026; for 01 section 11)

| Source | Topic | File | Status |
|---|---|---|---|
| Tom's Hardware, *JEDEC publishes first LPDDR6 standard* (Jul 2025); SamMobile on the Galaxy S27 Ultra's LPDDR6 (28 Mar 2026) | LPDDR6 | 01 | S |
| Guru3D and PC Games Hardware on DDR6 timing (2026) | DDR6 | 01 | S |
| TechPowerUp, *AMD confirms AM5 compatibility with Olympic Ridge* (26 Aug 2026); Tom's Hardware on AM5 support through 2029, and on Nova Lake's schedule | Platforms | 01 | S |
| Tom's Hardware and PC Gamer on DDR5 prices (Nov 2026) | Memory prices | 01 | S |
| Tom's Hardware on AMD Ryzen AI Halo and on DGX Spark's price rise; ServeTheHome on GB10 prices (Oct 2026); llama.cpp discussion 16578 and NVIDIA forum on Spark vs Strix Halo | Unified-memory boxes | 01 | S |
| hardware-corner.net M5 Max benchmarks (2026); Tom's Hardware on Medusa Halo and Gorgon Halo | Apple and AMD APUs | 01 | S |
| TechPowerUp on RTX 50 Super (17 Jul 2026) and RTX 60 timing (21 Sep 2026); TweakTown on RTX PRO 6000 pricing (Aug 2026); llama.cpp discussion 19890 and runaihome.com on the R9700 | GPUs | 01 | S |
| runaihome.com on used RTX 4090s; openclawdc.com on used V100 32 GB (Nov 2026) | Used cards | 01 | S |
| Tom's Hardware on PCIe 6 SSDs; llama.cpp discussion 23324; LMSYS blog, SGLang SSD expert pack (29 Aug 2026) | Disks and streaming | 01 | S |
| NVIDIA developer blog on architecture support; LocalAI issue 9948 | Volta's software | 01, 11 | S |
| sudoingX, qwen38-mtp tables (GitHub, Aug 2026); NVIDIA forum, *Qwen3.8-27B at 256K on a 24 GB Blackwell* (18 Aug 2026); dev.to, *Three months of speed-up experiments on a 3090 Ti* (18 May 2026) | MTP depth | 01 | S |
| llama.cpp `docs/speculative.md`; runaihome.com DFlash2 guide (7 Sep 2026); huggingface.co/z-lab/Qwen3.8-27B-DFlash2 | New drafters | 01 | S |
| insiderllm.com, FP4 inference guide (30 Sep 2026); atomic.chat, EXL3 vs GGUF (Sep 2026) | NVFP4, ExLlamaV3 | 01 | S |
| github.com/TheTom/turboquant_plus; llama.cpp PR 21089 | KV cache rotation | 01 | S |
| ai-digest and insiderllm.com on Qwen3.6-35B-A3B; Google blog on Gemma 4 | Models | 01 | S |
| Kyutai Pocket TTS README; tts-bench (5uck1ess.github.io); Picovoice TTS benchmark | Fast TTS | 01, 07 | S |
| nvidia/nemotron-speech-streaming-en-0.6b model card; arXiv 2604.14493; kyutai.org/stt; arXiv 2602.12241 (Moonshine v2) | Streaming STT | 01, 07 | S |
| antoinezambelli/forge issue 54 (reasoning budget hangs); AdaptThink and Mid-Think (2026) | Thinking budgets | 01 | S |
| Fan et al., *Language Models Can Rewrite Their Own Weights*, arXiv 2611.21885 (v2, 18 Nov 2026); Better Stack short youtube.com/shorts/VyzoltTI_NA | Self-editing weights | 06 | R |
| Nous Research, *Hermes Agent* README and docs (github.com/NousResearch/hermes-agent, hermes-agent.nousresearch.com/docs); saulius.io audit (Apr 2026); arXiv 2608.12851 (*Practice Makes Unsafe: Skill Misevolution*, v2 Oct 2026) | Self-improving agent: memory, skills, curator | 06 | R/S |

## Research pass of 23 Nov 2026 (for 06 section 13)

| Source | Topic | Used in | Status |
|---|---|---|---|
| Mittal, *Did You Forget What I Asked? Prospective Memory Failures in LLMs*, arXiv 2603.23530; Laban et al., arXiv 2505.06120; arXiv 2605.12922 | Rules fading, trailing reminders | 06 | R / S |
| Zhu, Lim, Kan, *When Models Edit Too Much*, arXiv 2609.04061; CROCODIL arXiv 2609.03894 | Doing more than asked; RL vs SFT | 06 | R / S |
| CURE arXiv 2506.03136; Sol-Ver arXiv 2502.14948; arXiv 2411.05010; arXiv 2506.18315; arXiv 2509.20837 | Self-tests, small RL for code | 06 | S |
| MemoryAgentBench arXiv 2507.05257; ConvoMem arXiv 2511.10523; Penfield Labs LoCoMo audit (substack) | Memory benchmarks | 05, 06 | R / S |
| *Learning by Doing* (Zep Agent Skills) arXiv 2611.01386; MemoryGraft arXiv 2512.16962; EvoBreak arXiv 2608.01759; arXiv 2608.08303, 2608.05563 | Skill curation, memory poisoning | 06 | R / S |
| Bowyer et al. arXiv 2503.01747; Miller arXiv 2411.00640; arXiv 2512.21326 | Error bars on small evals | 02, 06 | R / S |
| sudoingX/qwen38-mtp (GitHub); dev.to rosgluk Qwen 27B MTP on 16 GB; llama.cpp PR 22673; Unsloth GGUF benchmarks | MTP, KV quantisation, quants | 01, 06 | R / S |

## Research pass, 23 Nov 2026 (night): MoE, LoRA teams and forgetting, agent auditing

| Source | Topic | Used in | Status |
|---|---|---|---|
| Jelassi et al. *Mixture of Parrots: Experts improve memorization more than reasoning*, arXiv 2410.19034 (ICLR 2025) | MoE and reasoning | 01 | S |
| Abnar et al. *Parameters vs FLOPs: scaling laws for optimal sparsity in MoE*, arXiv 2501.12370 | Sparsity and reasoning | 01 | S |
| Nakamura et al., arXiv 2508.18672 (ICLR 2026) | Over-sparse MoE: memorisation vs reasoning | 01 | S |
| llama.cpp PR #29887 (`--moe-cache-mib`), PR #22673 (MTP), PR #23398 (Gemma 4 MTP); server and fit-params READMEs | Offload, caching, drafting | 01 | S |
| Doctor-Shotgun, *llama.cpp MoE offload guide*, huggingface.co/blog/Doctor-Shotgun/llamacpp-moe-offload-guide | `-ot`, `--n-cpu-moe` | 01 | S |
| Model cards: Qwen3.6-35B-A3B, Qwen3.8-27B, Gemma 4 26B-A4B and 31B; Unsloth Gemma 4 QAT page | Makers' scores | 01 | C |
| hackmd.io/@thc1006 (Qwen3.8-27B MTP on a 3090); dev.to/rosgluk (MTP on 16 GB); qiita.com/rS_alonewolf (Gemma 4 QAT on a 5070 Ti) | Measured speeds | 01 | S |
| Gekhman et al. *Does fine-tuning LLMs on new knowledge encourage hallucinations?*, arXiv 2405.05904 | Facts in fine-tuning | 06 | S |
| Biderman et al. *LoRA Learns Less and Forgets Less*, arXiv 2405.09673; Thinking Machines, *LoRA Without Regret* (2025) | LoRA capacity and forgetting | 06 | S |
| Dong et al. *How abilities in LLMs are affected by SFT data composition*, arXiv 2310.05492 | Data mixing | 06 | S |
| Yang et al. *Self-Distillation Fine-Tuning* (SDFT), arXiv 2402.13669 | Keeping skills while fine-tuning | 06 | S |
| Gudibande et al. *The False Promise of Imitating Proprietary LLMs*, arXiv 2305.15717; Chen et al., arXiv 2410.15226 | One teacher, data diversity | 06 | S |
| Dou et al. *LoRAMoE*, arXiv 2312.09979; Ostapenko et al. *Arrow*, arXiv 2405.11157; Huang et al. *LoraHub*, arXiv 2307.13269; Kong et al. *LoRA-Switch*, arXiv 2405.17741 | Teams of add-ons | 06, 12 | S |
| Apple, *Introducing Apple's On-Device and Server Foundation Models* (2024) | Swapped task adapters on device | 06 | C |
| Greenblatt et al. *AI Control*, arXiv 2312.06942; Bhatt et al. *Ctrl-Z*, arXiv 2504.10374; SHADE-Arena, arXiv 2506.15740 | Monitoring agents | 12 | S |
| OpenAI, *How we monitor internal coding agents* (Mar 2026); Anthropic, *Claude Code auto mode* (engineering post) | Monitors in production | 12 | C |
| Terekhov et al., arXiv 2510.09462; Nasr, Carlini et al. *The Attacker Moves Second*, arXiv 2510.09023; Remedios et al., arXiv 2609.19587 | Injection against monitors | 12 | S |
| Hines et al. *Spotlighting*, arXiv 2403.14720; Debenedetti et al. *CaMeL*, arXiv 2503.18813 | Designs that resist injection | 12 | S |
| Schneier and Kelsey 1998; Crosby and Wallach, USENIX Security 2009 | Tamper-evident logs | 12 | B |
| CVE-2025-53773 (embracethered.com); Nx "s1ngularity" (wiz.io); Replit incident (oecd.ai); OWASP Top 10 for Agentic Applications (Dec 2025) | Incidents and guidance | 12 | S |
| Vectra, *2023 State of Threat Detection*; Prometheus Alertmanager docs; Google SRE book, ch. 6 | Alert fatigue | 12 | S |

## AREX-2's method (26 Nov 2026; for 06 section 15)

| Source | Topic | Used in | Status |
|---|---|---|---|
| BAAI, *AREX-2* paper, arXiv 2609.38288 (29 Sep 2026; HTML v1 read in full) | Rounds of submit, score, revise; imitation training on long improvement runs; the MLE-bench Lite ladder | 06 | R (its numbers: C) |
| BAAI, AREX-2 model card (huggingface.co/BAAI/AREX-2) and repo VectorSpaceLab/AREX-2 (README, docs/evaluation/configuration.md, data/README.md) | Settings of the research loop; the coding harness not released | 06 | R |
| Lu et al., *AREX*, arXiv 2607.21461; OpenMLE, arXiv 2607.28568 | The earlier recipe and the MLE protocol AREX-2 builds on | 06 | S (cited, not read) |

## Models passing memory instead of text, and checking a rebuild by its pixels (26 Nov 2026; for 11 section 11 and Fractal academia 3.103)

| Source | Topic | Used in | Status |
|---|---|---|---|
| Alabdulkareem, Tenison, Zhang, Zhu, Katz, Gutfreund, *Swarm Telepathy: Prefill-Free KV-Cache Transfer Across Families*, arXiv 2610.15095; repo github.com/Ar-Kareem/SwaT (README read in full) | One model's KV-cache translated into another family's by a ~300M mapper; >90% of the receiver's text score kept; +40% and 4× against text summaries at matched budgets | 11 | R (its numbers: C) |
| Post on X by @HowToPrompt__, 25 Nov 2026 | How we heard of SwaT; it overstates ("telepathy", "crush text") | 11 | S |
| Cache-to-Cache, arXiv 2510.03215; a closed-form linear KV mapping, arXiv 2608.03893 | Earlier work on passing caches between models | 11 | S (cited, not read) |
| storytold, *Craft Anything* (github.com/storytold/craft-anything, v0.6.1, 12 Nov 2026, Apache-2.0/MIT; README read in full) | Study → build → check → refine; the check compares a rebuild with the original at three widths by 16-pixel tile colours and SSIM | Fractal 3.103 | R |
| Wang, Bovik, Sheikh, Simoncelli, *Image quality assessment: from error visibility to structural similarity*, IEEE TIP 2004 | SSIM, the detail measure | Fractal 3.103 | B |

## Dr. Zero: a proposer and a solver that train each other (26 Nov 2026; for 06 section 16)

| Source | Topic | Used in | Status |
|---|---|---|---|
| Yue et al. (Meta Superintelligence Labs, UIUC), *Dr. Zero: Self-Evolving Search Agents without Training Data*, arXiv 2601.07055 (Jan 2026; v2 Jul 2026); repo github.com/facebookresearch/drzero (README read in full; non-commercial licence) | A proposer writes hard-but-solvable search questions, a solver learns to answer them by RL; HRPO groups questions by number of hops; matches a supervised search agent at 3B | 06 | R (its numbers: C) |
| *Dr. Free: You Don't Need Difficulty Rewards for Self-Evolving Search Agents*, arXiv 2609.33565 | The critique: the proposer's answers can sit in its seed passages, so questions may be answerable without search | 06 | S (abstract only) |
| YouTube short by @betterstack, about Nov 2026 ("Meta just made a massive AI breakthrough") | How we heard of it; no captions or description, identified from its proposer and solver diagram | 06 | S |

## Night research pass, 27 Nov 2026 (for 01 s14, 05 s9, 06 s17, 08 s7, 12 s10; report `Fractal\reports\Night research for Lattice leads.md`)

| Source | Topic | Used in | Status |
|---|---|---|---|
| Microsoft Learn, *Using cross-adapter resources in a hybrid system*; Microsoft DirectX blog, *GPUs in the Task Manager* | When Windows re-decides the display GPU; per-process GPU memory over-counts | 01 | R |
| github.com/anthropics/claude-code issue #56805 (May 2026) | An Electron app ignoring Windows' per-app GPU choice on a 9950X + 5070 Ti | 01 | R |
| KGP Talkie, *Qwen 3.8 27B llama.cpp speed settings*; github.com/sudoingX/qwen38-mtp | MTP draft length sweeps, p-min, ngram-mod | 01 | R |
| llama.cpp docs/speculative.md; PR #23269; issues #23184, #30276; janhq/jan PR #9186 | Speculative types, parallel MTP, spill on Windows, recurrent-state copies | 01 | R |
| dev.to/pastgengamer (multi-stream throughput); NVIDIA Developer Forums MTP thread; Paul's Programming Notes (16 GB Qwen 3.8) | Batching against drafting; 16 GB fit | 01 | R |
| Wccftech, iGPU display cable and VRAM (Oct 2026) | Reddit claims of VRAM freed by the iGPU move | 01 | C |
| Gutiérrez et al. *HippoRAG 2*, arXiv 2502.14802 | Embedding-seeded walk; ablations | 05 | R |
| Vera et al. *EmbeddingGemma*, arXiv 2509.20354; huggingface.co/google/embeddinggemma-300m | Prompts, dimensions, quantisation, no float16 | 05 | R |
| Bruch et al. *An analysis of fusion functions for hybrid retrieval*, arXiv 2210.11934 | RRF against weighted fusion | 05 | R |
| Weller et al., EACL 2024 Findings; LongMemEval, arXiv 2410.10813; arXiv 2609.11646 | Query expansion; keys per note; abstention by score shape | 05 | S |
| Sarukkai et al. *Self-generated in-context examples*, arXiv 2505.00234 (NeurIPS 2025) | Banks of own successes, curated | 06 | R |
| arXiv 2606.15017 (budget-matched memory study); arXiv 2609.39148 (self-evolved skills on held-out tasks); arXiv 2604.14004 (transfer in coding agents) | Fair controls for memory and skills | 06 | S |
| ReasoningBank, arXiv 2509.25140; ACE, arXiv 2510.04618 | Cards from failures; small edits, not rewrites | 06 | R |
| AREX-2, arXiv 2609.38288; orcarouter.ai on its release | Rounds, skills, training on progress steps; weights disputed | 06 | R, C |
| arXiv 2407.04549; arXiv 2606.14179; ReST-EM, arXiv 2312.06585; arXiv 2607.21612 | Self-judging inflation; data mixing; self-training rounds; LoRA against full | 06 | S |
| Design2Code, arXiv 2403.03163; FullFront, arXiv 2505.17399; UI2Code^N, arXiv 2511.08195 | Page metrics people agree with | 08 | R |
| DCGen, arXiv 2406.16386; ReLook, arXiv 2510.11498; Visual-ERM, arXiv 2603.13224 | Error kinds, revision loops, ranked differences | 08 | R |
| *When Thinking Fails*, arXiv 2505.11423; Lewis-Lim et al., arXiv 2510.21007 | Self-judged and confidence gating against an oracle | 12 | R |
| DART, arXiv 2606.23181; Qwen3 technical report, arXiv 2505.09388; arXiv 2510.22977; arXiv 2503.01747 | Draft agreement; thinking budgets; tool hallucination; small-sample error bars | 12 | S, R |

## Gemini 4 Neon and ECC (27 Nov 2026; for 12 s11 and 03 s15)

| Source | Topic | Used in | Status |
|---|---|---|---|
| Google DeepMind, *Gemini 4 Neon model card*, deepmind.google/models/model-cards/gemini-4-neon (18 Nov 2026); Two Minute Papers, "DeepMind's New AI Is Way Too Good To Be Free" (YouTube, 27 Nov 2026) | A cloud frontier model's claims and safety notes | 12 | C |
| affaan-m, *ECC (Everything Claude Code)*, github.com/affaan-m/ECC (MIT); skillwars.ai Instagram reel (2 Nov 2026) | A packaged agent team for Claude Code | 03 | C |

## Looped transformers (28 Nov 2026; for 01 s15 and 13 *Looped transformers*)

| Source | Topic | Used in | Status |
|---|---|---|---|
| Sebastian Raschka, post on X, 25 Nov 2026 (x.com/rasbt/status/2125249956495953973) | How we heard of it: "5 looped transformers" in his gallery after GLM-5.4 | 01 | S (not opened: X refused the request; text as passed on with the link) |
| Raschka, *LLM Architecture Gallery* (sebastianraschka.com/llm-architecture-gallery/): model cards for Ouro-Thinking 2.6B, Nanbeige 4.2 3B, Dory1.0 4B, Inkling 2 Mini and GLM-5.4, and its *Looped Transformer* page (.../looped-depth-sharing/), read 28 Nov 2026 | The five looped models: layers, passes, KV per token, training, licences | 01, 13 | R |
| Zhu, Wang, Hua et al. (ByteDance), *Scaling Latent Reasoning via Looped Language Models* (Ouro), arXiv 2510.25741 (v1 29 Oct 2025) | Looped LMs pre-trained at 7.7T tokens; learned exit; KV reuse (Table 14); about 2 bits per parameter | 01, 13 | R (its numbers: C) |
| Geiping, McLeish, Jain, Kirchenbauer et al., *Scaling up Test-Time Compute with Latent Reasoning: A Recurrent Depth Approach*, arXiv 2502.05171 (Feb 2025) | Recurrent depth; 3.5B on 800B tokens | 01, 13 | S (abstract only) |
| Dehghani et al., *Universal Transformers*, arXiv 1807.03819 (2018); Bae et al., *Mixture-of-Recursions*, arXiv 2507.10524 (2025) | Shared depth with per-token halting; per-token recursion depth by a router | 13 | B (cited through the gallery, not read) |
| Z.ai, *GLM-5.4* overview (docs.z.ai/guides/llm/glm-5.4); blog z.ai/blog/glm-5.4 did not load here | 28 layers looped twice, per-pass gates, hybrid KV cache, index reuse, 30B ablation, availability | 01, 13 | R (its numbers: C) |
| Nanbeige LLM Lab (BOSS Zhipin), *Nanbeige4.2-3B: Unlocking Agentic Capabilities in a Compact Model*, arXiv 2607.22083 (section 2.1); README at huggingface.co/Nanbeige/Nanbeige4.2-3B | Two passes; "approximately 75%" token efficiency; scratch against conversion; KV sharing; scores | 01, 13 | R (numbers: C) |
| NVIDIA, *Nemotron-Labs Dory1.0-4B* model card (huggingface.co/nvidia/NVIDIA-Nemotron-Labs-Dory1.0-4B-BF16) | 1 to 4 loops at load time; last-loop KV; scores per loop count | 01, 13 | R (numbers: C) |
| Thinking Machines Lab, *Inkling 2 Mini* release (thinkingmachines.ai/news/inkling-2-mini/) and model card; Unsloth's GGUF README and Mainline_Support README (huggingface.co/unsloth/Inkling-2-Mini-GGUF) | Layers 7–18 run three times; 5.4B per token; benchmark table; file sizes and KLD; b12611 needed | 01, 13 | R (numbers: C) |
| llama.cpp: `src/llama-arch.cpp` on master (28 Nov 2026); PRs #25994 (Nanbeige4.2, merged 27 Jul 2026), #32217 and #32694 (Inkling 2, merged), #32695 (draft), #33058 (open), #29823 (Ouro, open), #30306 (Dory, open); issues #32910 and #32778 (open) | Which looped models llama.cpp runs; bugs open on 27 Nov 2026 | 01 | R |

## Self-Improvement Memory (28 Nov 2026; for 06 s18 and 13 *A harness optimiser with a memory of what was tried*)

| Source | Topic | Used in | Status |
|---|---|---|---|
| Yu, Xia, Pan, Tang, Liu, Yu, Jiang, Chen, Xue, Yu (Google Cloud AI, Google DeepMind, Penn State), *Self-Improvement Memory Enables Continual Recursive Self-Improvement*, arXiv 2611.18856 (v1, 13 Nov 2026; HTML read: sections 3 to 5, Tables 1 to 5 and 7, appendices B, C.1, D, limitations, ethics) | A record of harness edits by root cause, with predictions and outcomes, carried across benchmarks and models; +2.36 in ten paired coding runs; a unified harness for three models | 06, 13 | R (its numbers: C) |
| Xia et al., *RRSI: Regularized Recursive Self-Improvement of Agent Harnesses*, arXiv 2609.24972; github.com/google-research/rrsi (Apache 2.0; README read) | The earlier Google loop SIM builds on: capped edits, full edit history, noise floor, pruning | 06, 13 | S (README only; its numbers: C) |
| Meta-Harness (Lee et al., 2026); AHE (Lin et al., 2026) | Harness search over code and traces; edit-level predictions checked against outcomes | 06 | S (cited through the SIM paper, not read) |
| AI Search, "Google cracks recursive self improvement" (YouTube, 26 Nov 2026) | How we heard of it | 06 | S (title and chapters only) |

## Magnitude (10 Dec 2026; for 01 s16)

| Source | Topic | Used in | Status |
|---|---|---|---|
| Udinmwen, *Expensive AI workstations may be in trouble: this GitHub project turns SSD storage into a secret weapon for running massive LLMs on cheap devices*, TechRadar Pro, 9 Dec 2026 | How we heard of it; the "64 GB MacBook, 180B, 56 tok/s" headline | 01 | S (press; the X post in its picture not opened) |
| Magnitude, github.com/magnitudedev/magnitude: README, `inference/README.md`, repo record (Apache-2.0, Rust, last push 9 Dec 2026) | Card, RAM and SSD tiers for MoE experts; prefetch; direct read-only reads; per-chip kernel tuning; drafters; agent features | 01 | R (its claims: C) |
| Magnitude benchmarks, magnitude.dev/benchmarks (v0.3.20, 7 Dec 2026) | Prompt and writing speeds for six MoE models on seven machines | 01 | R (numbers: C) |
| Noles, *Magnitude Uses Your SSD to Run AI Models Bigger Than Your Memory*, The Neuron, 25 Nov 2026 | Press summary with older version numbers (41 and 17 tok/s) | 01 | R |

## The Apple Neural Engine (10 Dec 2026; for 01 s17)

| Source | Topic | Used in | Status |
|---|---|---|---|
| Hirna, post on X, 16 Oct 2026 (x.com/HirnaMariya/status/2110732701300920595), quoting Krivoblotsky, 15 Oct 2026 | How we heard of it | 01 | R |
| MacPaw Research, *LLM inference on the Apple Neural Engine* (research.macpaw.com/projects/neural-engine) | LFM2.5-2.6B on the ANE through Core AI; energy, latency, battery and heat against MLX; tree verification; split attention; a router on the ANE | 01 | R (numbers: C) |

## Analog in-memory attention (10 Dec 2026; for 01 s18)

| Source | Topic | Used in | Status |
|---|---|---|---|
| Superman (@thesupermannx), post on X, 9 Dec 2026 (x.com/thesupermannx/status/2130608315483005025) | How we heard of it; its "100x H100, 10,000x power" claim is not in the paper | 01 | R |
| Leroux et al., *Analog in-memory computing attention mechanism for fast and energy-efficient large language models*, arXiv 2409.19315 (Forschungszentrum Jülich) | Gain-cell analog attention; simulated, GPT-2 124M, sliding window 1,024; up to 100x latency and 10^5 energy for attention vs RTX 4090 / Jetson Nano | 01 | S |

## Cloud planner, local worker (11 Dec 2026; for 03 s17)

| Source | Topic | Used in | Status |
|---|---|---|---|
| bebu (@bebuu_ai), post on X, 10 Dec 2026 (x.com/bebuu_ai/status/2130652983771938954), with posts of 5, 7 and 9 Dec | Claude Fable 5.2 plans, local Qwen 4 35B writes through an MCP server; ~8 % of a 5-hour limit, 1.73M tokens | 03 | R (numbers self-reported) |
| Nav (@xnavkum), reply on X, 10 Dec 2026 | What stops a local worker deleting things | 03 | R |

## Documents before code (11 Dec 2026; for 04 s9)

| Source | Topic | Used in | Status |
|---|---|---|---|
| crissasystems, Instagram reel, 18 Nov 2026 (instagram.com/reel/Df3t8XeB0xw) | Product requirements, architecture and data, AI agent instructions, design system before any code | 04 | R |

## Anthropic's harness audit (11 Dec 2026; for 03 s18)

| Source | Topic | Used in | Status |
|---|---|---|---|
| stridejosh.ai and joshfpocock, Instagram reel, 10 Dec 2026 (instagram.com/reel/DgxH4rxunr3) | How we heard of it | 03 | R |
| Lance Martin, *Unhobbling agent harnesses*, Anthropic, 8 Dec 2026 (claude.dev/blog/unhobbling-agent-harnesses) | Nine harness habits, their measured costs, `/doctor prompt-audit`, `/claude-api prompt-audit` and `harness-audit` | 03, Emerald 7 | S |
| AgentsPulse summary, 9 Dec 2026 (agentspulse.github.io/tutorials/unhobbling-agent-harnesses) | Audits propose a diff | 03 | R (not checked against the primary) |

### Claude Code advisor
| Source | What we took | Used in | Kind |
|---|---|---|---|
| brainbiteshqq, Instagram reel, 11 Dec 2026 (instagram.com/reel/DgxoXNiNAOp) | How we heard of it | 03 | R |
| Anthropic, Claude Code docs, *Advisor* (code.claude.com/docs/en/advisor) | How `/advisor` works, pairs, billing, experimental | 03 | S |
| Anthropic, API docs, *Advisor tool* (platform.claude.com/docs/en/agents-and-tools/tool-use/advisor-tool) | Sonnet + Opus advisor matched Sonnet default effort at lower cost | 03 | S |
| Anthropic, Claude Code docs, *Subagents* (code.claude.com/docs/en/sub-agents) | Subagent `model:` and `CLAUDE_CODE_SUBAGENT_MODEL` | 03 | S |

## Training on GGUF files (12 Dec 2026; for 06 s19)

| Source | Topic | Used in | Status |
|---|---|---|---|
| Unsloth AI, post on X, 12 Dec 2026 (x.com/UnslothAI/status/2131392441144205573) | How we heard of it: GGUF training, Qwen4 on 8 GB VRAM, SSD, RAM and engram offloading | 06 | R |
| Unsloth, *Train and Fine-tune GGUFs* (unsloth.ai/docs/get-started/fine-tuning-llms-guide/gguf-training) | Packed GGUF training, offload Auto, VRAM budget, loss against BF16, FP8 and NF4, per-card speeds, adapter export and llama.cpp `--lora` | 06 | S (numbers C) |
| unslothai/unsloth README on GitHub, read 12 Dec 2026 | Licences (core Apache-2.0, Studio UI AGPL-3.0), latest release "Qwen4 GGUF training + Monitor" | 06 | S |

## Same model, four engines; Basalt (12 Dec 2026; for 01 s19)

| Source | Topic | Used in | Status |
|---|---|---|---|
| Bartosz Ratajewski (brt.pl), post and chart, tested 7–10 Dec 2026 (pasted by the user) | Qwen4-35B-A3B on an RTX 4070 12 GB: LM Studio 15.4, llama-server MTP 77.4, Strata 113.6, Basalt RTX 40 131.6 tok/s; quality against Claude Sonnet on subsets | 01, 06 | R |
| jesdga95/basalt on GitHub: README, docs/models/qwen38-27b.md, docs/precision/qwen38-27b.md, docs/models/qwen4-35b-a3b.md, docs/platforms.md (read 12 Dec 2026) | Blackwell engine forked from Strata; 27B pack 16.0 / 14.0 GiB; Windows quality not measured; Python server | 01 | S (numbers C) |
| FahadAlAlawi/basalt-RTX40 and KurrynDev13/Basalt-Ada (search results only) | RTX 40 ports | 01 | R |
| Gurnee et al. (Anthropic), *Verbalizable Representations Form a Global Workspace in Language Models*, arXiv 2607.15495 (16 Jul 2026); blog anthropic.com/research/global-workspace via LessWrong (6 Jul 2026) | The J-lens: J_l = averaged Jacobian of the final layer to layer l; readout softmax(W_U norm(J_l h)); J-space a few dozen concepts, under a tenth of activity; swap 88% vs 5% | 02 | S (later sections summarised by a helper) |
| github.com/anthropics/jacobian-lens (Apache-2.0, reference code, not maintained) | Python/PyTorch fitting; ~100 prompts usable, 1,000 x 128 in the paper | 02 | S |
| Yan, Ding et al. (Alibaba), *Short Horizons and Sparse Concepts: a Mathematical View of the Readout in the J-lens*, arXiv 2608.25347 (26 Aug 2026) | Reproduced on Qwen3-8B; early-layer failure explained; top 10-20% positions improve it | 02 | S |
| huggingface.co/neuronpedia/jacobian-lens and neuronpedia.org/jlens (read 12 Dec 2026) | Ready lenses for ~45 open models, 108 GB in all; gpt-oss-20b 382 MB, qwen3-1.7b 227 MB; none for Qwen3.8-27B | 02 | C (sizes read on the page) |
| pragmaticcoder.ai, Instagram reel "First LLMs took over. Then Jev. Now CDMs" (21 Oct 2026; read 13 Dec 2026) | The owner's link; caption only, "comment CDM" bait | 12 | R |
| scaledown.ai, and Advance Intelligence, "ScaleDown launches Constrained Decoding Models" (13 Oct 2026) | Classify, Extract, Summarize (plus Compress); 200x faster, 467x cheaper, $0.05/M input (vendor figures) | 12 | C (vendor) |
| ibl.ai, "Constrained Decoding Models Are Not a New Architecture"; Remio on langchain-scaledown | Product name for an old trick; input over-billing, about 2x gpt-5-nano per classification | 12 | S |
| Wikipedia "Jev (AI model)"; TrueFoundry "TypeSafe AI's Jev"; DigitalOcean "What is Jev" | Released 15 Sep 2026, schema in, typed values with calibrated confidence out; 193.6x / 444.6x are TypeSafe's figures | 12 | S |
| huggingface.co/openbmb/MiniCPM5-15B-A2.5B (model card, released 3 Dec 2026; read 13 Dec 2026), via the owner's link to a Hugging Models post on X | 15B total, 2.5B active, 160 experts, 524K context, Apache-2.0; AA-Index 11, CMO 2026 123/126; 52 tok/s on iPhone 18 Pro Max (maker's figures) | 12 | C (maker) |
| AgentsPulse "MiniCPM5-15B-A2.5B Benchmarks"; artificial.kz guide (search summaries only) | First on 22 of 36 of the maker's MoE comparisons (maker's table) | 12 | R |

## GrindPilot: teaching games less, and what Minecraft agents teach (23 Nov – 13 Dec 2026; for 02 s4.1, 03 s8.1, 08 s3.1, 10)

Full source lists: `D:\Games\HoYoPlay\games\Grind Pilot\reports\Zero teaching game agents.md`, `D:\Games\HoYoPlay\games\Grind Pilot\reports\Minecraft lessons for GrindPilot.md` and `D:\Games\HoYoPlay\games\Grind Pilot\reports\Minecraft agent lessons for PoE2.md`, with notes in `D:\Games\HoYoPlay\games\Grind Pilot\research_notes\`. Read by research helpers; the numbers are the authors' own.

| Source | Topic | Used in | Status |
|---|---|---|---|
| Baker et al. (OpenAI), *Video PreTraining (VPT)*, arXiv 2206.11795 | An inverse dynamics model labels unlabelled video with actions; 20 Hz control | 03, 10 | S (numbers C) |
| Wang et al., *Voyager*, arXiv 2305.16291 | A skill library kept only after self-verification; without it results fell 73 %, with a random curriculum 93 % | 03 | S (numbers C) |
| Hafner et al., *DreamerV3*, arXiv 2301.04104; *Dreamer 4*, arXiv 2509.24527 | World models: diamonds in 0.4 % of episodes from scratch; Dreamer 4 from about 2,500 hours of offline play | 03 | S (numbers C) |
| Fan et al., *MineDojo / MineCLIP*, arXiv 2206.08853; STEVE-1 2306.00937; JARVIS-1 2311.05997; Optimus-1 2408.03615; Plan4MC 2303.16563; DECKARD 2301.12050; GITM 2305.17144 | Minecraft agents: reward from video-text match, instruction following, memory, skill graphs | 03 | S |
| huggingface.co/nvidia/NitroGen and arXiv 2601.02427 | 493M gamepad action model over 1,000+ games; NVIDIA non-commercial licence; speed not published | 10 | C (maker) |
| huggingface.co/Qwen/Qwen3-VL-2B-Instruct-GGUF | The 2B vision model GrindPilot measured (Q4_K_M + Q8_0 picture encoder) | 08 | R (measured here) |
| huggingface.co/microsoft/OmniParser-v2.0 | UI icon detector; the v3 weights MIT, the older ones AGPL | 10 | S |
| MaaFramework; March7thAssistant; OneDragon (GPL); AzurLaneAutoScript and StarRailCopilot | Community game bots whose screen maps GrindPilot imports as data | 03 | R (files read; code never run) |
| Game-TARS (arXiv 2510.23691), Cradle (BAAI), SIMA 2 (DeepMind) | General game and GUI agents; none fits a small local budget | 03 | S |
| A post pasted by the owner, 13 Dec 2026 (no link or author given), with two dsbench screenshots | Qwen3.8-Flash-Next IQ3_S on HP Z840 (2× E5-2697A v4, 128 GB DDR4-2133, RTX 2060 + M5000): Strata 28.32 to ds-moe 45.62 tok/s at 4K; MTP skip on suffix, sm_75 defaults, PEER_HOT_AT 2850 + pcie_frac 0.15 + NUMA 0.525 | 01 | R (one user) |
| github.com/JuneYaooo/rea-video (README read 13 Dec 2026; the owner's screenshot) | Shot-by-shot video breakdown, VIDEO.md layered output, Claude Code/Codex plugin, Python 3.10+ and ffmpeg, optional Gemini/Doubao; unboxing example 35% AI offline vs 97% live after agent review | 03 | S (maker) |
| github.com/Jakeschincariol/replica-skill (read and installed 13 Dec 2026; reel by Andi Xiong on Facebook) | Eleven app-rebuilding Claude skills, MIT, Python standard-library helpers | 03 | S |
| arxiv.org/abs/2603.16021 (v2, read 13 Dec 2026); github.com/RinDig/icm-architect; reel by Jake Van Clief on Facebook | ICM / Model Workspace Protocol: folder structure as agent architecture; practitioner reports, token estimates, no controlled test | 03 | S |
| github.com/PurpleDoubleD/locally-uncensored (v3.1.6, read 13 Dec 2026); post by Pinoyfreecoder on Facebook | All-in-one local AI studio: chat, coding agent with diff first, agent and MCP, voice, images and video, phone access; AGPL-3.0 | 03 | S |
| Facebook group "Open Source, Local LLM & AI Agent", post of 14 Dec 2026 (RTX 4060 Ti 8 GB, Swift Qwen4-35B-A3B, Strata, 104.5 tok/s) | The prompt for 01 s21 | 01 | R (user report) |
| huggingface.co model cards of 27 Qwen4-35B-A3B builds (ISTA-DASLab GSQ-RCO, oracomputing Ora, ukisai Swift, unsloth, bartowski, ggml-org, Basalt, Strata, NInfer and others; read 14 Dec 2026) | Sizes, engines and the uploaders' own benchmarks used to score each family | 01 | S (makers) |
