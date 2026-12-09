#!/usr/bin/env python3
"""DeepSeek closed-book arm on the same 239 eApple questions AgriGPT answered (曹 2026-11-24「还有用deepseek的 问」).
Same shape as analysis/gpt5mini_eapple_20261124/run.py: plain question, no system prompt, no KB evidence; saves
calls/<qid>/deepseek/initial/{request,answer,timing,raw}.json + answers.json + RUN_SUMMARY.json. Resumable.
Model: deepseek-v4-pro (the pro model this key lists; checked at start via /models, no silent fallback).
DEEPSEEK_API_KEY from .env (never printed). 402 / insufficient balance -> stop at once (rule 5)."""
import json, sys, time, urllib.request, urllib.error
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
KEY = next((l.split("=", 1)[1].strip().strip('"').strip("'") for l in (ROOT / ".env").read_text().splitlines()
            if l.startswith("DEEPSEEK_API_KEY=")), None)
if not KEY:
    raise SystemExit("DEEPSEEK_API_KEY not in .env")
QIDS = set(json.loads((ROOT / "analysis/agrigpt_eapple_20261030/answers_raw.json").read_text()))
BANK = {r["qid"]: r["question"] for f in ("question200.json", "question_ext48_20261027.json")
        for r in json.loads((ROOT / "evaluation/eapple_pdf/bank" / f).read_text())}
H = {"Authorization": f"Bearer {KEY}", "Content-Type": "application/json"}
STOP = False


def pick_model():
    with urllib.request.urlopen(urllib.request.Request("https://api.deepseek.com/models", headers=H), timeout=60) as r:
        ids = [m["id"] for m in json.load(r)["data"]]
    # 2026-11-25: this key lists ['deepseek-flash', 'deepseek-v4-pro'] (no deepseek-reasoner). The first run fell back to
    # ids[0] = flash; 17 answers set aside in _set_aside_flash_20261125/. Prefer the pro model; never fall back silently.
    for m in ("deepseek-v4-pro", "deepseek-reasoner"):
        if m in ids:
            return m, ids
    raise SystemExit(f"no preferred model in {ids}")


MODEL = None


def call(q):
    body = {"model": MODEL, "messages": [{"role": "user", "content": q}], "max_tokens": 32000, "stream": False}
    for attempt in range(6):
        req = urllib.request.Request("https://api.deepseek.com/chat/completions", data=json.dumps(body).encode(), headers=H)
        try:
            with urllib.request.urlopen(req, timeout=1200) as r:
                return body, json.load(r)
        except urllib.error.HTTPError as e:
            msg = e.read().decode()[:500]
            if e.code == 402 or "Insufficient Balance" in msg:
                raise SystemExit(f"OUT OF CREDITS: {msg}")
            if e.code in (429, 500, 502, 503) and attempt < 5:
                time.sleep(10 * 2 ** attempt); continue
            raise RuntimeError(f"HTTP {e.code}: {msg}")
        except (urllib.error.URLError, TimeoutError):
            if attempt < 5:
                time.sleep(10 * 2 ** attempt); continue
            raise


def one(qid):
    global STOP
    d = HERE / "calls" / qid / "deepseek" / "initial"
    if STOP or (d / "answer.json").exists():
        return qid, "skip"
    d.mkdir(parents=True, exist_ok=True)
    t0 = time.time()
    try:
        body, resp = call(BANK[qid])
    except SystemExit as e:
        STOP = True; return qid, str(e)
    except Exception as e:  # noqa: BLE001
        return qid, f"FAIL {e!r}"[:300]
    ch = (resp.get("choices") or [{}])[0]
    text = (ch.get("message") or {}).get("content") or ""
    if ch.get("finish_reason") != "stop" or not text.strip():
        (d / "raw_failed.json").write_text(json.dumps(resp, ensure_ascii=False, indent=1))
        return qid, f"FAIL finish={ch.get('finish_reason')}"
    (d / "request.json").write_text(json.dumps({"qid": qid, "question": BANK[qid], "arm": "deepseek", "turn": "initial",
                                                "model": MODEL, "body": body}, ensure_ascii=False, indent=1))
    (d / "raw.json").write_text(json.dumps(resp, ensure_ascii=False, indent=1))
    (d / "timing.json").write_text(json.dumps({"seconds": round(time.time() - t0, 1), "usage": resp.get("usage"),
                                               "model_returned": resp.get("model")}, indent=1))
    (d / "answer.json").write_text(json.dumps({"answer": text}, ensure_ascii=False, indent=1))
    return qid, "ok"


def main():
    global MODEL
    MODEL, ids = pick_model()
    print("models", ids, "-> using", MODEL, flush=True)
    j = int(sys.argv[1]) if len(sys.argv) > 1 else 8
    qids = sorted(QIDS)
    with ThreadPoolExecutor(j) as ex:
        for n, (q, s) in enumerate(ex.map(one, qids), 1):
            if s != "skip":
                print(n, q, s, flush=True)
    ans, usage = {}, {"prompt_tokens": 0, "completion_tokens": 0, "reasoning_tokens": 0}
    for q in qids:
        a = HERE / "calls" / q / "deepseek/initial/answer.json"
        if a.exists():
            ans[q] = json.loads(a.read_text())["answer"]
            u = json.loads((a.parent / "timing.json").read_text())["usage"] or {}
            usage["prompt_tokens"] += u.get("prompt_tokens", 0); usage["completion_tokens"] += u.get("completion_tokens", 0)
            usage["reasoning_tokens"] += (u.get("completion_tokens_details") or {}).get("reasoning_tokens", 0)
    (HERE / "answers.json").write_text(json.dumps(ans, ensure_ascii=False, indent=1))
    (HERE / "RUN_SUMMARY.json").write_text(json.dumps({"model": MODEL, "questions": len(qids), "answered": len(ans),
                                                       "missing": sorted(set(qids) - set(ans)), "usage": usage}, indent=1))
    print(json.dumps({"answered": len(ans), "of": len(qids), "usage": usage}))


if __name__ == "__main__":
    main()
