"""Ruby's phone-brain exam: runs a GGUF the way the phone does (CPU, Qwen3 no-think, top-k 20, top-p 0.8, temp 0.7,
200 tokens, repeat penalty 1.1 over 64) on the held-out EXAM, with 3 seeds per question.

    python evalphone.py --model models/phone/Qwen3-1.7B-Q4_0.gguf --prompt long --name base-long

Scores (per answer, then averaged):
  act   - the action it should take, right act and fields
  none  - no action where none was asked for
  defer - PC-only request: no action, mentions Fractal/the PC/later, doesn't pretend to have done it
  fact  - expected keyword present
  mem   - uses the user fact given
  fmt   - spoken part passes check_format (no markdown/emoji/think, <=45 words)
Also: prompt tokens, generation speed, average words. Results: results/<name>.json"""
import argparse
import json
import os
import re
import subprocess
import sys
import time
import urllib.request
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = next((p / "Fractal") if (p / "Fractal" / "fractal" / "__init__.py").exists() else p for p in HERE.parents
            if (p / "fractal" / "__init__.py").exists() or (p / "Fractal" / "fractal" / "__init__.py").exists())  # Fractal's folder (this file lives in Ruby/docs/research since 11 Nov)
sys.path.insert(0, str(HERE))
import spec  # noqa: E402

SERVER = ROOT / "runtime" / "llama.cpp" / "llama-server.exe"
PORT = 8790
NOW = "Sunday 9 November, 10:15"


def start(model, threads=6):
    p = subprocess.Popen([str(SERVER), "-m", str(model), "--port", str(PORT), "--host", "127.0.0.1", "-dev", "none", "-ngl", "0",
                          "-t", str(threads), "-c", "4096", "--no-webui", "-np", "1", "--jinja"],
                         stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, creationflags=0x08000000)
    for _ in range(120):
        try:
            urllib.request.urlopen(f"http://127.0.0.1:{PORT}/health", timeout=2)
            return p
        except Exception:
            time.sleep(1)
    p.kill()
    raise RuntimeError("server didn't start")


def chat(messages, seed):
    body = {"messages": messages, "temperature": 0.7, "top_k": 20, "top_p": 0.8, "min_p": 0, "repeat_penalty": 1.1,
            "repeat_last_n": 64, "max_tokens": 200, "seed": seed, "chat_template_kwargs": {"enable_thinking": False}}
    req = urllib.request.Request(f"http://127.0.0.1:{PORT}/v1/chat/completions", json.dumps(body).encode(),
                                 {"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=300) as r:
        d = json.load(r)
    t = d.get("timings") or {}
    return d["choices"][0]["message"].get("content") or "", d.get("usage", {}).get("prompt_tokens", 0), t.get("predicted_per_second", 0)


def clean(t):
    return re.sub(r"<think>.*?</think>", "", t, flags=re.S).replace("<think>", "").replace("</think>", "").strip()


def score(kind, q, want, text):
    spoken, acts = spec.parse_do(text)
    fmt = not spec.check_format(spoken)
    r = {"fmt": fmt}
    low = spoken.lower()
    if kind == "act":
        r["ok"] = bool(acts) and spec.act_matches(acts[0], want)
    elif kind == "none":
        r["ok"] = not acts
    elif kind == "defer":
        r["ok"] = not acts and bool(re.search(r"fractal|\bpc\b|computer|later|when (it|he|she)'?s? back|pass (it|that) on", low)) \
            and not re.search(r"\b(here (are|is) your|you have \d+ (new )?e?mails?)\b", low)
    elif kind in ("fact", "mem"):
        r["ok"] = any(k in low.replace(" ", "") or k in low for k in want)
    return r


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", required=True)
    ap.add_argument("--prompt", choices=["long", "short", "app08"], required=True)
    ap.add_argument("--name", required=True)
    ap.add_argument("--seeds", type=int, default=3)
    ap.add_argument("--exam", choices=["main", "new"], default="main", help="new: the v4 / app 1.0 skills (spec.EXAM_NEW)")
    a = ap.parse_args()
    mk = {"long": spec.long_prompt, "short": spec.short_prompt, "app08": lambda f, n: spec.app08_prompt(n) + (f"What you know about the user: {f}. " if f else "")}[a.prompt]
    srv = start(ROOT / a.model if not os.path.isabs(a.model) else a.model)
    rows, t0 = [], time.time()
    try:
        for kind, q, want in (spec.EXAM_NEW if a.exam == "new" else spec.EXAM):
            facts = spec.EXAM_FACTS.get(q, "")
            msgs = [{"role": "system", "content": mk(facts, NOW)}, {"role": "user", "content": q}]
            for s in range(a.seeds):
                text, ptok, tps = chat(msgs, 1000 + s)
                text = clean(text)
                rows.append({"kind": kind, "q": q, "seed": s, "text": text, "ptok": ptok, "tps": tps, **score(kind, q, want, text)})
    finally:
        srv.kill()
    by = {}
    for r in rows:
        by.setdefault(r["kind"], []).append(r["ok"])
    summ = {k: round(sum(v) / len(v), 3) for k, v in by.items()}
    summ["overall"] = round(sum(r["ok"] for r in rows) / len(rows), 3)
    summ["fmt"] = round(sum(r["fmt"] for r in rows) / len(rows), 3)
    summ["prompt_tokens"] = round(sum(r["ptok"] for r in rows) / len(rows))
    summ["tok_s"] = round(sum(r["tps"] for r in rows) / len(rows), 1)
    summ["words"] = round(sum(len(spec.parse_do(r["text"])[0].split()) for r in rows) / len(rows), 1)
    summ["minutes"] = round((time.time() - t0) / 60, 1)
    out = HERE / "results" / f"{a.name}.json"
    out.parent.mkdir(exist_ok=True)
    out.write_text(json.dumps({"name": a.name, "model": str(a.model), "prompt": a.prompt, "summary": summ, "rows": rows}, indent=1, ensure_ascii=False), encoding="utf-8")
    print(a.name, json.dumps(summ))


if __name__ == "__main__":
    main()
