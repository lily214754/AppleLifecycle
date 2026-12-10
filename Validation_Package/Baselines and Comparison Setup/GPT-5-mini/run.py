#!/usr/bin/env python3
"""Ask the same 239 eApple questions AgriGPT answered (analysis/agrigpt_eapple_20261030) to the strongest OpenAI
model this project key can reach (gpt-5-mini, reasoning effort high), plain question, no KB evidence, no system
prompt — a closed-book general-LLM arm. Saves calls/<qid>/gpt/initial/{request,answer,timing,raw}.json and
answers.json. Resumable: a qid with answer.json is skipped. insufficient_quota -> stop at once (rule 5)."""
import json, os, sys, time, urllib.request, urllib.error
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
MODEL, EFFORT = "gpt-5-mini", "high"
for line in (ROOT / ".env").read_text().splitlines():
    if line.startswith("OPENAI_API_KEY="):
        KEY = line.split("=", 1)[1].strip().strip('"').strip("'")
QIDS = set(json.loads((ROOT / "analysis/agrigpt_eapple_20261030/answers_raw.json").read_text()))
BANK = {r["qid"]: r["question"] for f in ("question200.json", "question_ext48_20261027.json")
        for r in json.loads((ROOT / "evaluation/eapple_pdf/bank" / f).read_text())}
assert QIDS <= set(BANK), QIDS - set(BANK)
STOP = False


def call(q):
    body = {"model": MODEL, "input": q, "reasoning": {"effort": EFFORT}, "max_output_tokens": 32000}
    for attempt in range(6):
        req = urllib.request.Request("https://api.openai.com/v1/responses", data=json.dumps(body).encode(),
                                     headers={"Authorization": f"Bearer {KEY}", "Content-Type": "application/json"})
        try:
            with urllib.request.urlopen(req, timeout=900) as r:
                return body, json.load(r)
        except urllib.error.HTTPError as e:
            msg = e.read().decode()[:500]
            if e.code == 402 or "insufficient_quota" in msg:
                raise SystemExit(f"OUT OF CREDITS: {msg}")
            if e.code in (429, 500, 502, 503) and attempt < 5:
                time.sleep(10 * 2 ** attempt); continue
            raise RuntimeError(f"HTTP {e.code}: {msg}")
        except (urllib.error.URLError, TimeoutError) as e:
            if attempt < 5:
                time.sleep(10 * 2 ** attempt); continue
            raise


def one(qid):
    global STOP
    d = HERE / "calls" / qid / "gpt" / "initial"
    if STOP or (d / "answer.json").exists():
        return qid, "skip"
    d.mkdir(parents=True, exist_ok=True)
    t0 = time.time()
    try:
        body, resp = call(BANK[qid])
    except SystemExit as e:
        STOP = True
        return qid, str(e)
    except Exception as e:  # noqa: BLE001
        return qid, f"FAIL {e!r}"[:300]
    text = "".join(c.get("text", "") for o in resp.get("output", []) if o.get("type") == "message"
                   for c in o.get("content", []))
    if resp.get("status") != "completed" or not text.strip():
        (d / "raw_failed.json").write_text(json.dumps(resp, ensure_ascii=False, indent=1))
        return qid, f"FAIL status={resp.get('status')} {resp.get('incomplete_details')}"
    (d / "request.json").write_text(json.dumps({"qid": qid, "question": BANK[qid], "arm": "gpt", "turn": "initial",
                                                "model": MODEL, "reasoning_effort": EFFORT, "body": body},
                                               ensure_ascii=False, indent=1))
    (d / "raw.json").write_text(json.dumps(resp, ensure_ascii=False, indent=1))
    (d / "timing.json").write_text(json.dumps({"seconds": round(time.time() - t0, 1), "usage": resp.get("usage"),
                                               "model_returned": resp.get("model")}, indent=1))
    (d / "answer.json").write_text(json.dumps({"answer": text}, ensure_ascii=False, indent=1))
    return qid, "ok"


def main():
    j = int(sys.argv[1]) if len(sys.argv) > 1 else 8
    qids = sorted(QIDS)
    with ThreadPoolExecutor(j) as ex:
        for n, (q, s) in enumerate(ex.map(one, qids), 1):
            if s != "skip":
                print(n, q, s, flush=True)
    ans, usage = {}, {"input_tokens": 0, "output_tokens": 0, "reasoning_tokens": 0}
    for q in qids:
        a = HERE / "calls" / q / "gpt/initial/answer.json"
        if a.exists():
            ans[q] = json.loads(a.read_text())["answer"]
            u = json.loads((a.parent / "timing.json").read_text())["usage"] or {}
            usage["input_tokens"] += u.get("input_tokens", 0); usage["output_tokens"] += u.get("output_tokens", 0)
            usage["reasoning_tokens"] += (u.get("output_tokens_details") or {}).get("reasoning_tokens", 0)
    (HERE / "answers.json").write_text(json.dumps(ans, ensure_ascii=False, indent=1))
    (HERE / "RUN_SUMMARY.json").write_text(json.dumps({"model": MODEL, "reasoning_effort": EFFORT,
                                                       "questions": len(qids), "answered": len(ans),
                                                       "missing": sorted(set(qids) - set(ans)), "usage": usage},
                                                      indent=1))
    print(json.dumps({"answered": len(ans), "of": len(qids), "usage": usage}))


if __name__ == "__main__":
    main()
