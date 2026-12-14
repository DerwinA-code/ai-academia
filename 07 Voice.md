# 07 Voice

Speech in and speech out for personal assistants. Sources: Fractal's academia 3.17; Ruby's `docs\RESEARCH.md`,
`docs\VOICE_SHORTLIST.md` and `Ruby voice\README.md`; the phone-voice training of 9–10 Nov 2026
(`E:\Fractal AI project\runtime\experiments\2026-11-09\ruby_phone_voice\`).

**A limit worth stating:** the AI doing this work cannot hear audio. Every quality claim below is either a measurement
(pitch, melody span, Whisper transcription, timing) or the user's own judgement by ear.

---

## 1. Speech to text

- **whisper.cpp on the CPU:** small.en takes about 3 s per clip in English.
- **For other languages,** large-v3-turbo is needed: Spanish/French word error 0 % vs **58 %** with small.en.
- **Streaming ears and turn-taking** (not yet measured): Silero VAD (start and stop of speech), Smart Turn v3 (has the
  speaker *finished* or only paused?), Moonshine streaming (transcribes while you speak).
- **Put known names back before the model reads the words** (Ruby, 11 Nov 2026; **Built**, phrase-tested, not yet
  measured on real speech). A phone's recogniser splits names it doesn't know ("tail scale", "wire guard"), and a
  small model then answers about tails. The assistant already holds the right spellings (facts about the user, the
  installed apps), so two or three words whose letters spell a known name are joined first. Guards that mattered:
  never change a single word; allow one letter out only for long names; join app names only where an app is meant
  ("take one note" is not OneNote); log every change. Fractal academia 3.32.

**How we know.**
- small.en about 3 s a clip; large-v3-turbo 0 % against 58 % word error for Spanish/French: our measurement, Fractal academia 3.17. Result file not kept.
- Silero VAD, Smart Turn v3, Moonshine streaming: outside source, "Voice models on Hugging Face/PyPI: Kokoro, Silero VAD, Smart Turn v3, Moonshine, Qwen3-TTS, Chatterbox Turbo, Breeze TTS 2, CosyVoice2, OmniVoice, Kyutai TTS, Parakeet" (S). Not measured here.
- Putting known names back: our build, Fractal academia 3.32. Phrase-tested only; not measured on real speech.

**Proof.**
- Code: `Ruby\app\android\page_app.js`
- Results: phrase tests `Fractal\runtime\experiments\tests\ruby_rules_unit.js`
- Check it yourself: `node Fractal\runtime\experiments\tests\ruby_rules_unit.js`
- Not kept: the clips and transcripts behind the 3 s and 58 % figures.

**The idea behind it:** [Speech synthesis and the latency budget](https://derwina-code.github.io/ai-academia/Study%20hub.html#voice)


## 2. The latency budget

- **Measured:** a non-streaming voice reply took about **27 s to first sound**, 77 % of it the text-to-speech (about 21 s of 27; corrected 24 Nov: was ~90 %).
- Streaming every stage at once (ears, model and voice running together) is what gets a reply under ~0.5 s; run them
  one after another and it's several seconds.
- **"Two speeds" architecture:** a small, fast **interaction model** keeps the conversation going and handles the UI,
  while a big model does reasoning in the background.
  - Thinking Machines' "interaction models" (May 2026, press coverage): full duplex, ~200 ms micro-turns, a claimed
    ~0.4 s response.
  - Kyutai Unmute: streaming STT and TTS around any text LLM; claims under 1 s, third parties report 0.4–0.75 s; needs a
    16 GB CUDA card and Linux.
  - Pipecat and LiveKit Agents run STT, LLM and TTS as concurrent streams with interruption handling.
  - Huw Prosser's JARVIS (his blog, 12 May 2026): 3 offline models trained on synthetic data, namely a small, heavily
    RL'ed interaction model, a slow but smart large model and a fast TTS, all on a MacBook Pro M1 32 GB. It took him
    years.
- **Run time on this PC:** Qwen3-TTS 1.7B through `llama-tts` on the CPU takes ~11 s for 6 s of audio, or ~3 s a
  sentence on the GPU, and ~12–15 s when the 27B fills the GPU. Speaking in pieces (make the next while one plays)
  hides some of it.

**How we know.**
- About 27 s to first sound, 77 % of it the voice (four questions: 17–36 s to first sound, the voice 72–80 % of each): our measurement, `Fractal\runtime\experiments\2026-11-08\ruby_phase0_results.json` (`tts_first_piece_s` against `today_first_sound_s`), script `Fractal\runtime\experiments\2026-11-08\ruby_phase0.py`; also in `Ruby\docs\RESEARCH.md` (open item 1) and `Ruby\docs\VOICE_SHORTLIST.md` ("Phase 0"). Corrected 24 Nov: was ~90 % and "result file not kept".
- Streaming every stage gets under ~0.5 s; Pipecat and LiveKit run stages as concurrent streams; Unmute's claims and third-party 0.4–0.75 s: outside sources, "Kyutai Unmute; Pipecat; LiveKit Agents (turn detection)" (S) and "BentoML, Picovoice and findskill.ai TTS round-ups; channel.tel latency budget" (S).
- Interaction models, ~200 ms micro-turns, ~0.4 s: outside source, "Thinking Machines "interaction models" (press coverage)" (S).
- JARVIS, three offline models on an M1: outside source, "Huw Prosser, "Some thoughts on JARVIS" (huwprosser.com, 12 May 2026), Rose reels" (R).
- Qwen3-TTS 1.7B on the CPU ~11 s for 6 s of audio: our measurement, Fractal academia 3.17. The ~3 s a sentence on the GPU and 12–15 s beside the 27B: source not recorded (not found in any project record). Result files not kept.

**Proof.**
- Not kept: the timing runs behind 11 s, 3 s and 12–15 s (the 27 s is in `ruby_phase0_results.json`); the numbers are from the records named above.

**The idea behind it:** [Speech synthesis and the latency budget](https://derwina-code.github.io/ai-academia/Study%20hub.html#voice)


## 3. Text-to-speech landscape (claims, Nov 2026)

| Model | Licence | Claimed speed | Note |
|---|---|---|---|
| Qwen3-TTS (0.6B/1.7B; VoiceDesign, CustomVoice, Base) | Apache-2.0 | ~97 ms streaming | Designs a voice from a written description |
| Breeze TTS 2 (3B) | Weights and outputs **non-commercial** | < 40 ms on an H100 | Reported #1 open-weight; Linux, ~7.7–14.4 GB VRAM |
| Chatterbox Turbo (Resemble) | MIT | ~75 ms | Adds an inaudible watermark; pins an old torch |
| Kokoro 82M | Apache-2.0 | ~3.7 s to first audio on CPU (Picovoice test) | Tiny; can sit beside a big model |
| CosyVoice2 0.5B | Apache-2.0 | ~150 ms streaming | Hard to install on Windows |
| OmniVoice (k2-fsa) | Code Apache-2.0, weights **CC-BY-NC** | — | VoiceStudio's default |
| Fish Audio S2, Voxtral 4B | Non-commercial | — | Left out |
| Kyutai TTS / Pocket TTS | CC-BY-4.0 | Pocket ~1.7 s first audio on CPU | Pocket is made for CPUs |

The speed figures use different definitions and hardware. **Measure time to first audio yourself**, with the model
loaded, on your own card, beside whatever else must stay loaded.

**How we know.**
- Every row is a maker's or reviewer's claim, not our measurement: "Voice models on Hugging Face/PyPI: Kokoro, Silero VAD, Smart Turn v3, Moonshine, Qwen3-TTS, Chatterbox Turbo, Breeze TTS 2, CosyVoice2, OmniVoice, Kyutai TTS, Parakeet" (S, speeds C); "BentoML, Picovoice and findskill.ai TTS round-ups; channel.tel latency budget" (S) for Kokoro's 3.7 s; "Kyutai Pocket TTS README; tts-bench (5uck1ess.github.io); Picovoice TTS benchmark" (S) for Pocket.
- OmniVoice as VoiceStudio's default: "VoiceStudio (debpalash/VoiceStudio)" (S).
- Breeze TTS 2's licence, size and VRAM: our reading of its model page, `Ruby\docs\VOICE_SHORTLIST.md` ("checked 8 Nov").
- Fish Audio S2 and Voxtral 4B: source not recorded (not in References.md).

**Proof.**
- Results: `Ruby\docs\VOICE_SHORTLIST.md`, `Ruby\docs\RESEARCH.md` (the shortlist this table was drawn from)

**The idea behind it:** [Speech synthesis and the latency budget](https://derwina-code.github.io/ai-academia/Study%20hub.html#voice)


## 4. Designing a voice from words (no cloning)

**Measured with Qwen3-TTS VoiceDesign plus a Base model that copies a reference clip:**
- **Design gives character; the reference clip decides delivery.** The everyday voice copies whatever reference it is
  given, *including how it was read*. A neutral 13 s reading gives a flat voice (~6.7 semitones per phrase). A
  **performed** reference (the waking-up lines) lifts the melody to **8.4–10.6 semitones**, which is the target band.
- **Pitch can't be pinned by the reference or by prompts.** The same reference and sentence gave 174–194 Hz across
  three runs, because the model samples its pitch. Prompt experiments carried only 0–70 % of a requested shift.
- **Hold the register after synthesis instead:** measure each utterance's median pitch and shift it onto a target with
  TD-PSOLA, keeping formants. Measured: **173.9–194.3 Hz before, 196.7–198.3 Hz after**, ~0.2 s per sentence, and
  skipped when already within 0.15 semitones.
- **Both are needed:** the reference gives movement and the lock gives register. With both, three designed voices sat
  at 198–200 Hz and 8.4–10.6 semitones.
- **Measure a target from a reference performance as numbers only,** without keeping the audio: one reel's
  "waking up" reply opened ~210 Hz, dipped to ~155 and ended ~200; phrases fell ~8–10 semitones.
- **Built-in OS voices make bad references.** Windows' UK voices aren't natural, and a clone inherited that.
- **Check by transcription:** every tuned clip was transcribed back with Whisper word for word.
- **Speed:** designing on the CPU takes 28–95 s for 5–13 s of audio; cloning a reference with the Base model, 9–19 s.

**How we know.**
- All figures are our measurements (Fractal academia 3.17), written up in `Ruby\Ruby voice\README.md` and `Ruby\docs\VOICE_SHORTLIST.md`:
  - neutral 6.7 semitones against performed 8.4–10.6, and 198–200 Hz with both: `Ruby\Ruby voice\README.md`;
  - 174–194 Hz across three runs, prompts carrying 0–70 %, and the pitch lock 173.9–194.3 Hz before, 196.7–198.3 Hz after, ~0.2 s, 0.15 semitones: `Ruby\docs\VOICE_SHORTLIST.md`;
  - the reel's reply ~210 Hz, ~155, ~200: `Ruby\docs\VOICE_SHORTLIST.md` (numbers only, no audio kept);
  - 28–95 s designing on the CPU: `Ruby\docs\VOICE_SHORTLIST.md`. The 9–19 s for cloning: source not recorded.
- Whisper read-back and the Windows-voice failure: Fractal academia 3.17; result files not kept.

**Proof.**
- Code: `Fractal\fractal\ruby\rubyvoice.py` (`pitch_lock`)
- Results: the three designed voices, `Ruby\Ruby voice\d1`, `Ruby\Ruby voice\d2`, `Ruby\Ruby voice\d3`
- Not kept: per-clip pitch measurements as data files; the figures live in the two documents above.

**The idea behind it:** [Speech synthesis and the latency budget](https://derwina-code.github.io/ai-academia/Study%20hub.html#voice)


## 5. Licences and consent

- **Never clone a real person's voice without their permission,** including voices from creators' videos. Measuring a
  delivery's pitch and pace as numbers is fine; collecting the audio to copy is not.
- **A voice derived from a non-commercial model's output is non-commercial too.** A blend built from a Breeze demo
  clip is for personal use only; a voice designed from words with Apache-2.0 Qwen3-TTS is safe to use commercially.
- **Read the weights' licence, not just the code's.** Several projects pair Apache-2.0 code with non-commercial
  weights (OmniVoice, Breeze).

**How we know.**
- Never cloning a real voice without permission, and measuring a delivery as numbers only: the project's own rule (decision); date and the user's words not recorded here. Applied in `Ruby\docs\VOICE_SHORTLIST.md` (the reel measured as numbers).
- Licences of OmniVoice and Breeze (non-commercial weights) and Qwen3-TTS (Apache-2.0): outside sources, "Voice models on Hugging Face/PyPI: Kokoro, Silero VAD, Smart Turn v3, Moonshine, Qwen3-TTS, Chatterbox Turbo, Breeze TTS 2, CosyVoice2, OmniVoice, Kyutai TTS, Parakeet" (S) and "VoiceStudio (debpalash/VoiceStudio)" (S); Breeze checked in `Ruby\docs\VOICE_SHORTLIST.md`.
- That a voice derived from non-commercial output stays non-commercial: our reading of those licences; not legal advice, source not recorded beyond them.

**The idea behind it:** none of the listed techniques; read the weights' licence and keep consent before any voice is copied.


## 6. Training a small on-device voice (in progress, 10 Nov 2026)

**Goal:** the phone speaks in the user's chosen designed voice ("d1") with no PC, using a small Piper (VITS) voice
fine-tuned from a stock English voice ("Cori").

**Data pipeline, measured:**
- **2,041 lines** spoken by the designed voice on the PC (the teacher), each held to 200 Hz by the pitch lock.
- **Whisper filter:** 11 clips dropped for wrong words.
- **Speaking-rate filter:** 81 clips dropped as too fast or too slow.
- **Kept: 1,950 clips, 2.48 h.** A spot-check of 25 kept clips found the pitch steady at about 200 Hz; across all kept clips `prep_report.json` gives a median of 180 Hz (10th–90th 164–207 Hz) (corrected 24 Nov: the 200 Hz stood alone).
- An earlier test run of 286 clips dropped 13 (1 wrong words, 12 odd rate).
- This is the voice version of distillation (06, section 4): a big model teaches a small one by example.

**Training, partial results:**
- **1,000 rounds** planned at ~28 s per round, pausing while the GPU is used for games.
- After **49 rounds** the voice already sat about halfway between the stock voice and the teacher, at **195 Hz**, with
  Whisper understanding **97 %** of words.
- The error score on held-out teacher clips kept falling.
- **Release gate:** the full measurement plus the user's blind listening test. The results will be added here.

**How we know.**
- 2,041 lines, 11 dropped for words, 81 for rate, 1,950 kept, 2.48 h: our measurement, in `E:\Fractal AI project\runtime\experiments\2026-11-09\ruby_phone_voice\prep_report.json` (it matches).
- The 25-clip spot-check at ~200 Hz and the 286-clip test run: source not recorded (not found in a kept file). Note `prep_report.json` gives the kept clips' median as 180 Hz (10th–90th 164–207 Hz), not 200 Hz.
- 49 rounds, 195 Hz, 97 % words: measured during training; not in any project record, only in this file's earlier copy. Training logs kept (below).
- Fine-tuning a Piper voice: outside source, "Piper (piper1-gpl) training docs" (R).
- What happened next: Ruby academia 3.4–3.6.

**Proof.**
- Results: `E:\Fractal AI project\runtime\experiments\2026-11-09\ruby_phone_voice\prep_report.json`, training logs `E:\Fractal AI project\runtime\experiments\2026-11-09\ruby_phone_voice\runs\d1lock\train.log` and `runner.log` in the same folder
- Code: `E:\Fractal AI project\runtime\experiments\2026-11-09\ruby_phone_voice\prep.py`, `piper_fit.py`, `train_runner.py` (same folder)
- Not kept: the release-gate listening test (never run here).

**The idea behind it:** [Distillation into a small model](https://derwina-code.github.io/ai-academia/Study%20hub.html#distill), [Speech synthesis and the latency budget](https://derwina-code.github.io/ai-academia/Study%20hub.html#voice)


## 7a. Conversation speed: how others solve it, and the mistake made here (22 Nov 2026)

**In short:** working voice systems get fast first sound by streaming. They keep the voice model loaded, feed it one
sentence at a time and play the first chunk while the rest is made. Here the speed problem was instead "solved" twice
by copying an expressive voice into a small Piper student (Fractal academia 3.66, Odysseus academia 3.12). The user
judged Odysseus's copy "very poor". Stop making Piper students of expressive voices.

**Why the copy failed.**
- **The slowness wasn't the voice model.** Chatterbox through the `llama-tts` command line loads the model (~1 s) and
  reads the reference (~1 s) for every line, then makes the whole line before any sound. That's how 9.5 s for a 3.3 s
  line happened, not the model's own speed (Resemble claims ~75 ms first audio on a GPU; one listing says ~470 ms).
- **A small Piper (VITS) voice can't carry drama.** It is non-autoregressive and small, and the literature links
  both to flat prosody (StyleTTS-ZS; arXiv 2603.24116). Odysseus's copy had 1.8 h of lines and Piper's own warning:
  only ~34 vocoder passes where ~150 are wanted. The swells and pauses the user picked X for are exactly what it loses.
- **Nobody listened early.** Epoch 49 was ready at 13:11; the first listen came after about 13 hours of CPU and card
  time. A 10-minute blind check at epoch 49 would have stopped it (the "prove quality first" rule).

**What working systems do** (practitioner reports and vendor claims; measure on this PC before trusting any number):

1. **Stream the model's reply in sentences.** Flush each finished sentence to the voice (Pipecat's
   SentenceAggregator; the Rust `adk-audio` chunker). One report: the model's share of first audio fell from ~1,100 ms
   to ~250 ms.
2. **Keep the voice loaded and warm.** One report: first chunk ~480 ms to ~90 ms after warming the connection.
3. **Use a voice built to stream** (first chunk, not the whole line):

| Voice | Copies a reference | Where | First audio (claimed) | Licence |
|---|---|---|---|---|
| Qwen3-TTS 1.7B | Yes (3 s) | GPU | ~97-150 ms (Alibaba's report) | Apache-2.0 |
| CosyVoice 3 | Yes | GPU | ~150 ms | Apache-2.0 |
| Chatterbox Turbo (350M) | Yes | GPU | ~75 ms (vendor) / ~470 ms (a listing) | MIT |
| Kyutai Pocket TTS (100M) | Yes (gated weights) | **CPU, 2 cores** | ~200 ms (README) | CC-BY-4.0 |
| NeuTTS Air (0.7B, GGUF) | Yes (3 s) | CPU | ~2.4x real time on a Ryzen 9 HX 370 | check before use |
| Kokoro 82M | No | CPU/GPU | ~300 ms GPU, < 1 s M3 CPU | Apache-2.0 |

4. **Skip thinking on conversational turns.** One local assistant reports ~5x faster first text.

**What this means on this PC.** The card holds Fractal's 27B, so a voice runs on the CPU unless the MoE move (Fractal
academia 3.70) frees room.
- **Pocket TTS is the CPU candidate that copies a voice, and it's already on disk.** Measured 21 Nov:
  - reads the text in ~0.1 s;
  - 11-21 ms per audio step;
  - 3.4-4.5x real time;
  - as a loaded server, ~0.2 s to first sound (estimated, not measured end to end).
  - Copying X needs the gated weights: the user's Hugging Face account and Kyutai's terms, the user's decision.
    Unofficial ungated mirrors exist; don't use them.
- **Chatterbox kept loaded and streaming** keeps X exactly. Measure whether its first chunk on the CPU, for a short
  first phrase, fits in ~1-2 s, or whether its ~0.7 GB fits on the card beside the model.

**Measured the same night (Odysseus academia 3.13):** Pocket TTS 3.3.0, kept loaded on the Ryzen 5 7600 and copying
voice X from its reference clip, starts in **0.078-0.101 s**. A 6-12 s line is fully made in 0.7-1.6 s. Whisper
reads all six lines back right. One catch: the default 50-token chunk cut a 23-word line at exactly 12.0 s; 25-token
chunks fix it. **Blind listen: the user picked Chatterbox X over it.** Fast and accurate is not enough when the voice
was chosen for its delivery; the copy must sound like the pick.

**Chatterbox Turbo itself, measured (Odysseus academia 3.14).**

| | CPU (Ryzen 5 7600) | Card (RTX 5070 Ti) |
|---|---|---|
| Speed against real time | 0.67x: slower than it plays, mostly the vocoder; ruled out for conversation | 6-8.6x |
| Short phrase | 3.0 s | 0.47 s |
| 8.7 s line | — | 1.05 s |
| Card memory | — | 2.4 GB at `-c 2048` |

- Reading the reference clip costs 3-4 s per run, so a runner must stay loaded and keep it.
- The card's speed comes only with that kept-loaded runner, and it has to share the card with the chat model.
- **Built (Odysseus academia 3.15):** `llama-tts-serve`, the runner kept loaded, with the speaker encode cached.
  - Whole lines in 0.49-1.01 s; short phrases in 0.19-0.20 s.
  - About 2.5 GB of card memory.
  - It fits beside gpt-oss-20b at 32K if it loads first, because llama-server's `fit` then takes what's left.

**Rule from this:**
- Before training anything for speed, measure where the time goes: loading, prompt, whole-line versus first-chunk.
- Try streaming and keeping the model loaded first.
- If a smaller voice is still needed, blind-check the first saved round before letting the rest run.

Sources: [Cekura open-source TTS 2026](https://www.cekura.ai/blogs/open-source-tts),
[Fora Soft streaming TTS](https://www.forasoft.com/learn/ai-for-video-engineering/articles-ai/streaming-tts-kokoro-elevenlabs-turbo-openai-tts),
[Qwen3-TTS report](https://arxiv.org/pdf/2601.15621), [Resemble Chatterbox Turbo](https://www.resemble.ai/learn/models/chatterbox-turbo),
[Picovoice Chatterbox Turbo benchmark](https://picovoice.ai/docs/benchmark/tts-chatterbox-tts-turbo/),
[Pocket TTS](https://github.com/kyutai-labs/pocket-tts), [Pocket TTS review](https://dev.to/andrew-ooo/pocket-tts-review-kyutais-100m-cpu-voice-cloner-2026-40lb),
[NeuTTS Air](https://github.com/neuphonic/neuTTS), [sentence streaming](https://dev.to/toddsullivan/i-made-my-voice-agent-feel-faster-by-streaming-sentences-not-audio-4jej),
[two seconds of silence](https://dev.to/realmarcuschen/the-caller-heard-silence-for-two-seconds-before-the-agent-spoke-21m1),
[cascaded voice agents (arXiv 2603.05413)](https://arxiv.org/html/2603.05413), [StyleTTS-ZS](https://arxiv.org/html/2409.10058v1).

**How we know.**
- The failed Piper copy, the user's "very poor", the 13 hours before a listen: Odysseus academia 3.12 (with Fractal academia 3.66 for Fractal's own copy). Results `Fractal\runtime\experiments\2026-11-22\odysseus_fast\timing_final.json`.
- 9.5 s for a 3.3 s line through `llama-tts`: Odysseus academia 3.14–3.15.
- Pocket TTS on 21 Nov (0.1 s, 11–21 ms a step, 3.4–4.5x): Fractal academia 3.66; result files not kept beyond two stock clips in `Fractal\runtime\experiments\2026-11-21\voice_pocket`.
- Pocket TTS kept loaded, 0.078–0.101 s, 25-token chunks, the blind pick: Odysseus academia 3.13; `Fractal\runtime\experiments\2026-11-22\odysseus_pocket\timing.json`.
- Chatterbox on CPU and card (0.67x, 6–8.6x, 2.4 GB): Odysseus academia 3.14; logs `Fractal\runtime\experiments\2026-11-22\odysseus_chatter\gpu\c2048.log` and `mem.log` in that folder.
- `llama-tts-serve`, 0.49–1.01 s, 0.19–0.20 s, ~2.5 GB: Odysseus academia 3.15; `Fractal\runtime\experiments\2026-11-22\odysseus_chatter\serve\serve.log`.
- What working systems do, the voice table and the first-audio claims: outside sources "Kyutai Unmute; Pipecat; LiveKit Agents (turn detection)" (S), "Voice models on Hugging Face/PyPI: ..." (S, speeds C), "Kyutai Pocket TTS README; tts-bench (5uck1ess.github.io); Picovoice TTS benchmark" (S), "BentoML, Picovoice and findskill.ai TTS round-ups; channel.tel latency budget" (S). Cekura, Fora Soft, the Qwen3-TTS report, NeuTTS Air, the dev.to posts, StyleTTS-ZS and arXiv 2603.24116 / 2603.05413 are linked in the section's own Sources line but are not in References.md.

**Proof.**
- Results: `Fractal\runtime\experiments\2026-11-22\odysseus_pocket\timing.json`, `Fractal\runtime\experiments\2026-11-22\odysseus_chatter\serve\serve.log`, `Fractal\runtime\experiments\2026-11-22\odysseus_fast\timing_final.json`
- Code: `Fractal\runtime\llama-src\tools\tts\tts-serve.cpp`
- Not kept: the 21 Nov Pocket timings (only the numbers in Fractal academia 3.66).

**The idea behind it:** [Speech synthesis and the latency budget](https://derwina-code.github.io/ai-academia/Study%20hub.html#voice), [Distillation into a small model](https://derwina-code.github.io/ai-academia/Study%20hub.html#distill)


## 7. The test, the same for every voice

1. **Speed:** time to first audio and real-time factor for 6 fixed sentences, loaded, on the target hardware.
2. **Memory:** VRAM and RAM while loaded.
3. **Blind listening:** the same 6 sentences (plain; a number and a name; a long sentence; amused; a touch of sass;
   concerned), unlabelled and shuffled; rank first, reveal names after.
4. **Then the full loop:** end of the user's speech to first sound, against the target (≤ 0.8 s).

**How we know.**
- A method, not a result. The ≤ 0.8 s target: the user's goal in `Ruby\docs\VOICE_SHORTLIST.md` ("first sound ≤ 0.8 s after you stop speaking").
- Used as written in Odysseus academia 3.13–3.14 (six fixed lines, loaded, blind pick).

**The idea behind it:** [Speech synthesis and the latency budget](https://derwina-code.github.io/ai-academia/Study%20hub.html#voice)


## 8. GPT Live against Ruby: the gap, and the local road to it (read 9 Dec 2026; nothing measured here yet)

**The owner (9 Dec 2026):** "research into gpt live and see if we can make ruby as good as that. Because that's the
quality we should be going for."

**In short.**
- GPT Live is OpenAI's voice model inside ChatGPT Voice. It listens and speaks at the same time, and it hands hard
  questions to a big text model in the background while it keeps talking.
- Measured by an outside lab, it starts answering in about **1.1 s**, very steadily, and almost never stops for noise
  it should ignore.
- Ruby today is a walkie-talkie: press, speak, wait, hear. Her last end-to-end timing (8 Nov) was **27 s** to first
  sound. That number is old: the voice has been sped up a lot since, but nobody has timed the whole loop again.
- About 1 s to first sound, interruptions, and a voice the owner likes **can be matched locally** with pieces that
  exist today. GPT Live's "brain behind the voice" (GPT-5.5 and later), its noise handling and its many languages
  **cannot** be matched on one 16 GB card yet.
- First step: time today's loop (no download), then a short blind listen comparing today's loop with an open
  full-duplex model on the PC.

### 8.1 What GPT Live is (as of 9 Dec 2026)

**Name and version.** "GPT-Live". It launched in ChatGPT on 8 Jul 2026 as GPT-Live-1 and GPT-Live-1 mini (the free
tier gets mini). GPT-Live-1.1 and a small "Quip" model followed on 15 Oct 2026. It reached the API on 10 Sep 2026 at
$0.05 a minute for the voice layer. The older Advanced and Standard voice modes retire on **11 Dec 2026**.

**Words used below.**
- **Full duplex:** listening and speaking at the same moment, like a phone call. The opposite is **turn-taking**
  (a walkie-talkie: one side at a time).
- **Barge-in:** you start talking while the AI is talking, and it stops to listen.
- **Backchannel:** the small "mhm", "yeah", "got it" a listener makes without taking a turn.
- **Cascade:** three separate models in a row: speech to text, a text model, then text to speech.
- **Native speech-to-speech:** one model that takes in sound and puts out sound.

| Quality | What GPT Live does | Status |
|---|---|---|
| How it is built | "Full duplex ... a single model that reasons over incoming and outgoing audio together"; it decides "many times per second" whether to speak, listen, pause or call a tool. Search, deep thinking and tools are **handed to a big text model** in the background (GPT-5.5 at launch; GPT-5.6 or GPT-6 Astra since Sep). OpenAI does not say if text is used inside the voice model. The separate turn detector was removed from the audio path. Audio goes over WebRTC; the server side was rewritten from Python to Go. | Maker's description |
| Time to first sound | OpenAI gives **no latency number**, only "sub-second responsiveness" as the aim. Agora measured it (iPhone 13, Plus account, 9 Jul 2026, 30 tries per test, read off recorded waveforms): about **1.1 s** to its first sound after you stop. Only **205 ms** faster than Advanced Voice at the median, but very steady: the slowest 10 % were only 104 ms slower than the middle, against Advanced Voice's 2,318 ms. | **Measured** (third party; Agora sells voice infrastructure) |
| Interruption | Barge-in worked 30 of 30 times. It took about **1.4 s** to go quiet, about 0.5 s *slower* than Advanced Voice. Background talk made it stop **0 of 30** times (Advanced 20 of 30). It cut in on a pause once in 60 tries (Advanced 22). It waits if you pause to think. | **Measured** (same test) |
| Bad network | With 10 % of packets lost on the way up, it slowed by 314 ms (Advanced: 2,448 ms). | **Measured** (same test) |
| Backchannels | "mhmm", "yeah", "got it" while you talk. | Maker's claim |
| Voice and emotion | 9 preset voices in ChatGPT, 12 in the API; custom voices only through sales; no copying of real people. "Expressive", style set by the prompt. Since 31 Jul its audio carries an invisible SynthID watermark. People preferred it "strongly" over Advanced Voice in 5–10 minute conversations (no numbers given). | Maker's claim |
| Camera and screen | **Not in GPT Live.** OpenAI's 10 Nov note: live video and screen sharing stay on Advanced Voice "until GPT-Live has this capability". Photos and files can be sent during a call. | Maker's notes |
| Memory and tools in a call | Search, memory, files, Projects (from 7 Aug), plugins (from 23 Sep), weather/sport cards; in the API, tools run through the background model. On Full-Duplex-Bench it scores 30 points above GPT-Realtime-2.1. | Maker's claim |
| Languages | "Optimized for some of the most popular ChatGPT languages"; others may sound accented. 1.1 added voices for French, German, Hindi, Japanese, Korean and Mexican Spanish. No count is published. | Maker's claim |
| Limits | Daily voice limits by plan (for example Plus 3 hours a day); a cloud service. | Maker's notes |

**The key lesson for Lattice:** GPT Live is not one giant model that does everything. It is a **fast talker in front
of a slow thinker**. That is the same "two speeds" idea already written down in section 2, and it is the shape Ruby can
copy.

### 8.2 Where Ruby stands, quality by quality

How Ruby works today (read from her code and records, 9 Dec):
- **Ears:** you press the mic; the phone's own Android recogniser (`SpeechRecognizer`) turns speech to text. The app
  does not ask it to stay offline, so the phone may send the audio to Google. That is a quiet break of the "local
  only" rule worth checking. *(Corrected by step 0, 8.5: the app does ask it to prefer offline; it does not force it.)*
- **Brain:** v5 (1.7B) on the phone, plus the facts card; harder work passes to Fractal (27B on the PC) or Odysseus.
- **Mouth:** Ruby's own window is **text only** since app 1.4 (12 Nov, the owner's choice then). The Fractal and
  Odysseus windows speak: the phone asks the PC's gateway for each piece (the first sentence, then the rest), and the
  PC sends back a **whole WAV file per piece**, made by Pocket TTS on the CPU (Fractal's voice, the owner's blind pick).

| GPT Live quality | Ruby now | The local road | Can we match it here? |
|---|---|---|---|
| ~1.1 s to first sound, steady | Last end-to-end measure 27 s (8 Nov). Since then: Pocket makes a short line in 0.88 s whole, starts in 0.08–0.10 s when streamed (PC); v5's first word 0.82 s (PC test of the phone code). The whole phone loop has **never been re-timed**. | Stream every stage: turn detector, streaming ears, the brain's first sentence, Pocket's first chunk sent to the phone as it is made. Estimated budget: 0.2–0.3 s to decide you've finished + ~0.13 s for the ears to catch up + 0.3–0.8 s for a first sentence + 0.1 s first voice chunk + 0.05–0.15 s network ≈ **0.8–1.4 s**. | **Yes, likely** (an estimate until measured) |
| Barge-in, ~1.4 s to go quiet | None: she can't hear while talking. | Keep the mic open while she speaks; a voice-activity detector (Silero VAD) hears you and stops the playback; echo cancellation stops her hearing herself. | **Yes**, and probably faster than 1.4 s (stopping a local speaker is quick) |
| Doesn't stop for background talk (0/30) | Not relevant yet (push to talk). | Smart Turn v3 plus echo cancellation; on the phone, Android's voice-call audio mode switches on the phone's own echo and noise cancelling. | **Partly.** OpenAI trained on far more noisy audio; expect more false stops. Measure. |
| Full duplex, backchannels | Turn-taking only. | (a) Fake it well with a cascade: listen all the time, short "mhm" clips at pauses. (b) A true full-duplex open model on the PC card (8.3). | (a) yes; (b) yes on the PC, only with Fractal's 27B unloaded |
| Natural, emotional voice | Pocket TTS, the owner's blind pick; Ruby's app already tags each sentence with a mood. | Keep Pocket; feed the mood tags to how lines are said. A full-duplex model would mean a new voice, so it must win a blind listen first. | **Yes for the voice the owner picked**; GPT Live's delivery is still the bar to test against |
| Camera / screen | None in conversation. | MiniCPM-o 4.5 sees video at one frame a second while talking, on the PC. | Possible on the PC; GPT Live itself doesn't do this yet |
| Memory | Facts card, journal, Fractal's sleep. | Keep. The talker reads the same card. | **Yes** |
| Tools in a call | Phone actions, her hands, hand-off to Fractal. | Talker says "let me check" and hands the job to v5/Fractal/Odysseus, then speaks the answer: GPT Live's own pattern. | **Yes**, simpler and slower brains |
| Brain quality behind the voice | v5 1.7B on the phone; 27B on the PC. | No change possible on this hardware. | **No.** GPT-5.5/6-class thinking is far beyond a 27B. |
| Many languages | English. | Kyutai STT does English and French; Haru-4B speaks 9 languages. | **Mostly no** for now |
| Works anywhere | Away from home only over Tailscale to the PC. | The fast loop needs the PC. A phone-only fall-back keeps text, plus streaming ears on the phone (sherpa-onnx, already in the app). | **No** for full duplex on the phone alone: no open full-duplex model is small enough for a phone CPU |

### 8.3 The open pieces, late 2026 (claims unless marked; none measured here)

**True full-duplex models** (one model hears and speaks at once):

| Model | Size / card memory | Licence | Languages | Notable | Rust or C++ route |
|---|---|---|---|---|---|
| **MiniCPM-o 4.5** (OpenBMB, Feb 2026) | 9B (Qwen3-8B inside); Q4_K_M ~9 GB, Q8_0 ~13 GB on an NVIDIA card | Apache-2.0 weights | English and Chinese speech | Assistant-tuned; **sees video** (a frame a second) while talking; decides once a second whether to speak; copies a voice from a clip; under 550 ms to first audio on an RTX 4090 (maker) | **llama.cpp-omni** (C++, MIT, Windows installers), runs as a server like our llama-server |
| **Haru-4B** (higurashi, 12–13 Nov 2026) | 4B (Qwen3.5-4B inside); ~12 GB | Apache-2.0 | 9 | 133 ms steps; copies a voice from a 3 s–3 min clip; **a base model**: its makers say it "does not follow instructions the way an assistant does" and is not a reliable source of facts | speech.cpp (C++ GGUF, outside project); main code is PyTorch, Mac-first |
| **Moshi** (Kyutai, 2024) | 7B; ~24 GB in PyTorch, q8 in Rust | CC-BY-4.0 weights | English | 160 ms in theory, ~200 ms on an L4; two fixed voices; no tools; weak brain | **Rust (candle) with CUDA**, Apache; Windows not officially supported |
| **PersonaPlex-7B** (NVIDIA, Jan 2026) | 7B (built on Moshi) | NVIDIA Open Model License, gated | English | Takes a role prompt and a voice prompt; turn-taking 0.17, interruption 0.24 on Full-Duplex-Bench (released model) | PyTorch, Linux; Moshi's Rust might carry it (untested) |
| NemotronLabs VoiceChat (arXiv, Sep 2026) | not stated | weights not confirmed | — | Tool calls while talking (82.5 % tool choice) | — (a lead only) |
| Haru-122B, Raon-9B, Sophon 32B, Qwen3-Omni | 14 GB+ with 48–64 GB RAM, or 80 GB cards; Raon non-commercial | — | — | Too big for this PC or the wrong licence | — |

**A streaming cascade** (separate parts, the Kyutai Unmute way):

| Part | Candidate | Facts | Rust route |
|---|---|---|---|
| Hears that you're talking | Silero VAD | Tiny, MIT, ONNX | `ort` (ONNX Runtime from Rust) |
| Decides you've *finished* | Smart Turn v3 | 8M parameters, 8 MB int8 ONNX, BSD-2, reads the sound not the words; ~12 ms on a CPU (maker's blog) | `ort` |
| Streaming ears (PC) | Kyutai STT 1B | English and French, 0.5 s delay, its own "has finished" detector; ~0.125 s after you stop with the "flush trick" | **Kyutai's Rust server** (what Unmute uses) |
| Streaming ears (PC or phone) | NVIDIA Nemotron Speech Streaming 0.6B; whisper.cpp for a fall-back | 80 ms chunks, 0.56 s delay on a CPU in int4 (section 1 of 01) | ONNX via `ort`; whisper.cpp already here |
| Streaming ears (phone, offline) | sherpa-onnx streaming models | sherpa-onnx 2.0.1 is **already inside Ruby's app** (used for the old on-phone voice) | on the phone, Java/C++ |
| Mouth | Pocket TTS (kept) | Starts in 0.078–0.101 s kept loaded (measured here, 22 Nov); the owner's pick | already in Rust (`pocket.rs`); a Rust port of Pocket exists (01, s12) |
| Echo cancelling, phone | Android's voice-call audio mode (`VOICE_COMMUNICATION`) and `AcousticEchoCanceler` | Built into Android; quality varies by phone | Java in the app |
| Echo cancelling, PC | WebRTC's audio processing | Used by every browser call | Rust bindings exist (check before use) |

**What does not fit, honestly.**
- **Card room.** Fractal's 27B fills the 16 GB card. Every full-duplex model above needs 9–13 GB, so it can only run
  when Fractal's model is unloaded (the way Odysseus already swaps in), and a game throws it off. The cascade parts are
  small and mostly run on the CPU, so they can live beside the 27B.
- **Brain.** The open full-duplex models carry 4–9B brains. They chat; they don't know the owner or do careful work.
  So, like GPT Live, any of them must hand real questions to v5 or Fractal. Haru-4B can't even follow a system prompt.
- **Phone alone.** None of these runs on a phone in real time. The phone is the microphone and speaker; the PC is the
  talker. Away from Tailscale, Ruby falls back to text or to the slower on-phone loop.
- **Noise and languages.** OpenAI's 0 of 30 false stops comes from huge training data; open turn detectors will do
  worse. Match English first.
- **Python.** Haru and PersonaPlex are PyTorch/Python projects. A one-off listening test with upstream code is not
  "new Lattice Python", but anything kept must run through C++ (llama.cpp-omni, speech.cpp) or Rust (candle,
  `ort`, Kyutai's server).
- **Voice copying.** MiniCPM-o and Haru copy a voice from a clip. Using the d1 clip (a designed voice, already copied by
  Pocket with the owner's yes) is fine; never a real person's voice without the owner's yes.

### 8.4 Recommended order

Each step has its bar written **before** it runs, as the rules ask.

| # | Step | Why | Cost | How we know it beats today |
|---|---|---|---|---|
| 0 | **Time today's loop.** Ten fixed questions spoken to the phone (Fractal window, at home and over Tailscale), recorded on two tracks like Agora's test; read end-of-speech to first sound off the waveform. Also check whether the phone's recogniser sends audio off the phone. | The 27 s baseline is a month old; nothing can "beat" a number we don't have. | ~1 h, no download | Gives the baseline: median and slowest-10 % first sound |
| 1 | **The blind proof (short).** Six fixed user lines (spoken by a stock Pocket voice, not a real person) played into (A) today's loop and (B) MiniCPM-o 4.5 Q4_K_M through llama.cpp-omni on the card, with Fractal's model unloaded. Record both. The owner listens on the PC, shuffled and unlabelled, and ranks "feels like a real conversation". Plus one 5-minute live chat with B, interrupting it on purpose. | Proves by ear whether full duplex is worth the work before any build. | Download needs the owner's yes: MiniCPM-o 4.5 GGUF (~8 GB) and llama.cpp-omni's Windows build (size to confirm). ~half a day. | B wins the blind rank, and its first sound and barge-in stop are measured off the waveform against step 0 |
| 2 | **Streaming talker in Rust (cascade).** Silero VAD + Smart Turn v3 through `ort`, Kyutai STT through its Rust server, first sentence of the brain's reply straight to Pocket, Pocket's chunks streamed to the phone instead of whole WAVs, barge-in that stops playback. | Gets most of GPT Live's feel while keeping the owner's voice and Fractal's brain, and fits beside the 27B. | Two downloads (Kyutai STT 1B ~2 GB, Smart Turn 8 MB; confirm sizes), 2–4 days of build | Bars: median first sound ≤ 1.0 s, slowest 10 % ≤ 1.5 s, barge-in quiet ≤ 0.5 s, false stops ≤ 3 of 60, Whisper hears ≥ 95 % of words; then a blind listen against step 1's winner |
| 3 | **Phone side.** One open audio stream (Opus over the gateway) with the voice-call mode and echo cancelling on; Ruby's own window gets a voice again only if the owner wants it (it was switched off by choice). | Full duplex needs the phone to hear while it plays. | ~2 days; no download | Same bars as step 2, measured on the phone, at home and over Tailscale |
| 4 | **Hand-off while talking.** The talker answers small talk itself and says "let me check" while v5/Fractal/Odysseus work, then speaks the result. | GPT Live's own trick for being both fast and smart. | ~1–2 days | Talk exam and recall exam no worse than v5 alone; first sound unchanged |
| 5 | **Backchannels and moods.** Short "mhm" at long pauses; the mood tags shape Pocket's delivery. | The "it's listening" feeling. | ~1 day | Blind listen: with against without |
| 6 | **A full-duplex model as the talker** (only if step 1 won). MiniCPM-o (sees the camera) or Haru (9 languages, base model) on the PC when Fractal sleeps; permanently on **Volta** once it runs (added to its saved-up list). | True overlap and camera conversation. | Card time; swaps with Fractal's model | Beats step 2's loop in a blind listen and on the same bars |

**Status.** Read only: nothing downloaded, installed or measured. The first step waits for the owner's go.

**How we did it.**
1. Read OpenAI's own pages on GPT Live: the launch post (8 Jul 2026, updated 31 Jul), the engineering post on its
   voice system, the API launch (10 Sep 2026) and the ChatGPT release notes up to 10 Nov 2026.
2. Read the one independent measurement found: Agora's waveform test of 9–10 Jul 2026 (iPhone 13, n = 30 a condition).
3. Read Ruby's code paths: the recogniser in `MainActivity.java` (`startListening`, no offline flag), the voice call
   in `Gateway.java` (`speak`, whole audio back), `talk()` (text only since 1.4), `chunks()` and `fSay()` in
   `page_app.js`; and Fractal academia 3.77 for Pocket's timings.
4. Read the model cards and READMEs of MiniCPM-o 4.5, llama.cpp-omni, Haru, Moshi, PersonaPlex (and its paper),
   Smart Turn v3 and Kyutai STT, and the vdf.ai round-up of open speech-to-speech models (23 Nov 2026).
5. The latency budget in 8.2 is our own sum of the parts' claimed and measured times; it is an estimate.

**Proof.**
- Read (Ruby's code): `Ruby\app\android\src\com\fractal\ruby\MainActivity.java` (`startListening`), `Ruby\app\android\src\com\fractal\ruby\Gateway.java` (`speak`), `Ruby\app\android\page_app.js` (`talk`, `chunks`, `fSay`); sherpa-onnx in `Ruby\app\android\libs\sherpa-onnx-jvm-2.0.1.jar`
- Our earlier numbers: 27 s in `Fractal\runtime\experiments\2026-11-08\ruby_phase0_results.json`; Pocket 0.078–0.101 s in `Fractal\runtime\experiments\2026-11-22\odysseus_pocket\timing.json`; 0.88 s whole line from Fractal academia 3.77 (no file kept); v5's 0.82 s from Ruby academia 3.22
- Outside sources (read 9 Dec 2026, not measured here):
  [Introducing GPT-Live](https://openai.com/index/introducing-gpt-live/),
  [Continuous voice interaction with GPT-Live](https://openai.com/index/continuous-voice-interaction-with-gpt-live/),
  [GPT-Live-1 in the API](https://openai.com/index/introducing-gpt-live-1-in-the-api/),
  [ChatGPT release notes](https://help.openai.com/en/articles/6825453-chatgpt-release-notes),
  [Agora: OpenAI didn't publish GPT-Live's latency, so we measured it](https://prod.agora.io/en/blog/openai-didnt-publish-gpt-lives-latency-so-we-measured-it),
  [MiniCPM-o 4.5](https://huggingface.co/openbmb/MiniCPM-o-4_5), [llama.cpp-omni](https://github.com/tc-mb/llama.cpp-omni),
  [Haru](https://github.com/higurashi-ai/Haru), [Moshi](https://github.com/kyutai-labs/moshi),
  [PersonaPlex](https://github.com/NVIDIA/personaplex) and [its paper](https://arxiv.org/abs/2602.06053),
  [NemotronLabs VoiceChat](https://arxiv.org/abs/2609.21967), [Smart Turn v3](https://huggingface.co/pipecat-ai/smart-turn-v3),
  [Kyutai STT](https://kyutai.org/stt), [vdf.ai: open speech-to-speech models compared](https://vdf.ai/blog/open-source-speech-to-speech-models/)
- Not checked: Kyutai STT's and Silero's exact licences and sizes (confirm on their cards before any download); whether the phone's recogniser really sends audio off the phone; NemotronLabs VoiceChat's weights.
- Decision source: the owner's words quoted at the top (9 Dec 2026).

**The idea behind it:** [Speech synthesis and the latency budget](https://derwina-code.github.io/ai-academia/Study%20hub.html#voice)

### 8.5 Step 0 results (9 Dec 2026)

**The owner (9 Dec 2026):** "you can do step 0".

**In short.**
- **The PC can't be timed end to end tonight.** Fractal's model was unloaded (only Cold-Fusion's was on the card),
  so nothing was started. Also, the gateway only answers a paired phone: its token lives on the phone, so the PC
  can't call it "as the phone" without pairing a test device (that needs the owner's yes).
- **The voice part is quick and is not the problem.** Pocket TTS makes a short line in **0.77 s** (median), and
  its first sound is ready after **0.08 s**. But the loop waits for the whole line before sending anything.
- **The big waits are the ears and the brain.** The phone waits about 2.5 to 5 s after you stop talking before it
  even sends the question. Then the PC sends the reply only once it's complete. In the phone's own records
  (12 to 24 Nov, real questions) that took **16 s** (median).
- **The recogniser:** the app *asks* the phone to work offline, but doesn't *force* it. Whether your voice
  leaves the phone depends on the phone's speech service. A quick airplane-mode test on the phone answers it (below).

**What was measured on the PC (9 Dec 2026, 20:35).** Ten fixed short reply lines were sent to the Pocket TTS that
Studio already runs (on this PC, port 8012), the same request Studio makes. The settings had no effects or pitch lock, so
Studio's own work on top of this is only resampling.

| Stage | Median | Slowest | Note |
|---|---|---|---|
| Time to first reply text | **blocked** | **blocked** | Fractal's model unloaded; the fixed questions are saved for the phone run |
| Pocket: first audio byte | 0.080 s | 0.301 s | The slowest was the first call; the other nine were 0.068 to 0.102 s |
| Pocket: whole line | 0.766 s | 0.909 s | This is what the phone waits for today |
| Audio length | 3.52 s | 4.60 s | About 4.6 times faster than real time |
| Gateway door, PC to itself (TLS + answer, `/ruby/hello`) | 0.0067 s | 0.039 s | The phone adds Wi-Fi or Tailscale on top |

**The phone's own records** (its diagnostics, sent to the PC at each touch base; real, varied questions, not the fixed ten):

| Stage | n | Median | Slowest | Where |
|---|---|---|---|---|
| Question sent → reply on screen | 15 | 16.0 s | 38.9 s | App 1.4.1 to 1.8, 12 to 24 Nov, Wi-Fi and Tailscale |
| Reply on screen → first line of voice ready | 3 | 1.43 s | 1.98 s | App 1.8, 24 Nov, Wi-Fi (0.21, 1.43, 1.98 s) |

**Where the waits add up (read from the code).**
1. **Ears, about 2.5 to 5 s after you stop.** The recogniser is asked to wait for 2.0 to 2.5 s of silence
   (`MainActivity.java:543-545`). After each phrase, the page then keeps listening for another 2.5 s in case you go
   on (`page_app.js:1374`, `:1412`). Tapping the dot skips the page's wait.
2. **Brain, the whole reply first.** `/ruby/chat` holds the line until Studio has finished the whole reply. It checks
   every 250 ms, for up to 25 s (`gateway/mod.rs:639`, `chat_wait` 25). After that, the phone asks again every 1.2 s
   (`page_app.js:1968`). The text is not streamed.
3. **Voice, whole files.** Making the voice only starts once the whole reply exists (`gateway/mod.rs:546-548`).
   Studio waits for Pocket's whole line, even though Pocket streams it (`pocket.rs:253-268`). The phone
   reads the whole WAV before it plays a sound (`Gateway.java:411-413`, `MainActivity.java:1159-1170`). The rest of
   the reply is one second piece, made while the first plays (`page_app.js:209`, `:1914`).
4. **Every request opens a new pinned HTTPS line** (`Gateway.java:111-135`). On the PC that costs under 0.01 s;
   over Tailscale it is more (not measured).

So even with a fast brain, today's loop would be about 2.5 to 5 s of ears, plus the whole reply, plus about 0.8 to
2 s of voice. Streaming Pocket's first chunk alone would save about 0.7 s. The ears and the brain are where the
seconds are.

**The recogniser: on the phone or not.** `MainActivity.java:540` sets `RecognizerIntent.EXTRA_PREFER_OFFLINE`
to `true`. But `MainActivity.java:518` uses `SpeechRecognizer.createSpeechRecognizer(this)`, which is the phone's default
speech service, not `createOnDeviceSpeechRecognizer` (Android 12+), which is the call that guarantees the
recogniser stays on the phone. So the app asks for offline but does not force it. If the phone has no offline
English pack, or its service ignores the request, the audio can go to the service's servers. The app's own
`RubyRecognitionService` only refuses politely; it is not used to listen. Fix for later (a code change, not done
here): `createOnDeviceSpeechRecognizer` when the phone offers it, and an error message instead of a silent fall-back.

**Left for the owner: the phone part (about 1 hour, nothing to install).**
1. On the PC: wake Fractal (the Fractal window says it's awake), no game running, no other Studio chat.
2. **Recogniser check (2 min):** on the phone, turn on airplane mode with Wi-Fi off. Open the Fractal window, tap
   the mic and say anything. If the words appear, the phone can hear you offline. Then turn airplane mode off. (This
   shows an offline pack exists. Only the code fix above guarantees it is always used.)
3. Put a second device (another phone's voice recorder, or the PC's mic) between you and the phone, so one
   recording hears both your voice and Fractal's.
4. Fractal window, voice on, at home on Wi-Fi. Speak the ten questions in
   `Ruby\scripts\voice-baseline\questions.txt`, one at a time. **Don't tap the dot.** Wait until Fractal has finished
   speaking, then count 5 before the next one.
5. Do the same ten again with Tailscale (Wi-Fi off, mobile data on).
6. Copy the recordings to `E:\Project Lattice\Ruby\data\voice-baseline\` and touch base from the phone. Claude reads
   end of your speech → Fractal's first sound off the waveform. The phone's own diagnostics then split each delay
   into its stages (reply time, voice-ready time).

**How we did it.**
1. Checked the PC first: `working.json` was `{}`, no game, and `game-guard --state` said Fractal's model ("local")
   was unloaded, with Cold-Fusion's loaded. So no chat was sent and nothing was started or restarted.
2. Read the loop's code from end to end: the phone (`MainActivity.java`, `Gateway.java`, `page_app.js`), the gateway
   (`Fractal\rust\src\gateway\mod.rs`, `bridge.rs`), and Studio's voice (`parts\studio\src\ruby\bridge.rs`,
   `parts\voice\src\ruby_voice\rubyvoice.rs`, `pocket.rs`).
3. Timed Pocket with a PowerShell helper (`Ruby\scripts\voice-baseline\pocket-stage.ps1`; .NET HttpClient,
   reading the stream as it arrives). Timed the gateway door with curl on `/ruby/hello`, which needs no token.
   No key or token was read, printed or stored.
4. Collected the phone's own timings from `Ruby\data\journal\diag-*.jsonl` ("window reply after", "voice: line ready").

**Proof.**
- Results: `Ruby\scripts\voice-baseline\pocket-stage-results.json` (all ten rows); the helper `pocket-stage.ps1`;
  the questions `questions.txt`
- The phone's records: `Ruby\data\journal\diag-2026-11-1*.jsonl` and `diag-2026-11-2*.jsonl`
- Not checked: the time to the first reply text on the fixed questions (model unloaded); the gateway's whole path,
  including `/ruby/speak` (needs a paired device); timings over Tailscale; whether the phone's speech service
  really sends audio off the phone.

**The idea behind it:** [Speech synthesis and the latency budget](https://derwina-code.github.io/ai-academia/Study%20hub.html#voice)



## 9. The "Meet GPT-Live" video: what it says, and what stands behind it (read 10 Dec 2026; nothing measured here)

**The owner (9 Dec 2026)** shared https://www.youtube.com/watch?v=87DwPZhcdTQ and asked for any research or academia behind it.

**In short.**
- The video is OpenAI's launch video "Meet GPT-Live" (July 2026). It is marketing. It adds **no new numbers** beyond section 8.
- The page itself exposed only its title. No description, chapters or transcript could be read (YouTube was read as notes only; nothing downloaded). What the video says is taken from press coverage of it (MediaPost, The Register: three presenters explaining that GPT-Live is "full duplex", listening and speaking at once).
- The research behind "full duplex" is real and open. The main papers are Moshi (the first real-time full-duplex model, 160 ms in theory, 200 ms in practice, claimed by its authors) and Full-Duplex-Bench (the test for pausing, backchannels, turn-taking and interruptions).
- **Worth trying for Lattice? Only the step already in section 8:** time today's Ruby loop (free, no download), then a short blind listen against one open full-duplex model on the PC. No new download without the owner's yes.

### 9.1 Claims in the video against sources

| Claim in the video | Primary source | Status |
|---|---|---|
| Full duplex: listens and speaks at once | OpenAI launch post and engineering post (already in 8.1) | Maker's claim; design is explained, no numbers |
| Feels like talking to a person | None; OpenAI says people preferred it, no numbers | Claim |
| Fast and steady | Agora's waveform test (about 1.1 s, 30 tries a test) | **Measured by an outside lab**, one phone, one account |
| Interrupt it any time | Same Agora test: 30 of 30 barge-ins worked, about 1.4 s to go quiet | **Measured** |

### 9.2 Research and open work behind the idea

- **Moshi** (Kyutai, arXiv 2410.00037, Sep 2024): models its own speech and the user's speech as two parallel streams, so there are no explicit turns. 160 ms in theory, 200 ms in practice (authors' figures, not run here).
- **Full-Duplex-Bench** (arXiv 2503.04721, Mar 2025, ASRU 2025): automatic, repeatable scores for pause handling, backchannels, turn-taking and interruption. It is the same test OpenAI quotes, so it is our test too.
- **PersonaPlex** (NVIDIA, arXiv 2602.06053): Moshi-based, takes a role and a voice prompt (already in 8.3).
- Open models, licences and sizes are listed in 8.3. Nothing new was found for 9 that changes that table.

### 9.3 What it means for Lattice

- **Ruby's voice:** the video confirms the target (steady first sound near 1 s, interruption) but not how to reach it. The road is still section 8.2: stream every stage, keep the mic open, stop playback on barge-in.
- **Fractal:** no change. A full-duplex model on the PC competes with the 27B for the 16 GB card, so the Studio rule that games and chats come first applies.
- **Volta (V100, later):** the first place a second, always-loaded voice model could sit without taking the card from Fractal. Add to Volta's saved-up list: "test full-duplex model (MiniCPM-o 4.5) there".
- **Cost:** reading and timing today's loop: free. One full-duplex model: about 9 to 13 GB of download (needs the owner's yes), plus a blind listen. Measure against today's loop as the baseline first; keep only if it wins.
- **Not checked:** the video's own words (no transcript read); GPT-Live's claims beyond section 8; any of the papers' numbers on this hardware.

**How we did it.**
1. Read the watch page with a web reader (title only exposed); no video, audio or transcript download.
2. Searched the web for coverage of the video (MediaPost, The Register, Digital Trends, StartupHub) to learn what it presents.
3. Read the arXiv abstracts of Moshi and Full-Duplex-Bench.
4. Compared the claims to section 8, which already holds the OpenAI pages and Agora's test.

**Proof.**
- Outside sources (read 10 Dec 2026, not measured here): [the video](https://www.youtube.com/watch?v=87DwPZhcdTQ),
  [MediaPost on the launch video](https://www.mediapost.com/publications/article/416390/openai-releases-voice-model-that-can-think-reason.html) (could not be opened here; known from the search snippet),
  [The Register](https://www.theregister.com/a/5268841),
  [Moshi, arXiv 2410.00037](https://arxiv.org/abs/2410.00037),
  [Full-Duplex-Bench, arXiv 2503.04721](https://arxiv.org/abs/2503.04721),
  [PersonaPlex, arXiv 2602.06053](https://arxiv.org/abs/2602.06053),
  [Introducing GPT-Live](https://openai.com/index/introducing-gpt-live/)
- Backup of this file before the edit: `E:\AI academia\07 Voice.bak-yt.md`
- Not kept: the video's transcript (not read, by the YouTube rule); the Register page was not opened, only seen in search results.
- Decision source: the owner's words quoted at the top (9 Dec 2026).

**The idea behind it:** [Speech synthesis and the latency budget](https://derwina-code.github.io/ai-academia/Study%20hub.html#voice)
