#!/usr/bin/env python3
"""Writer-swap arms (曹 2026-11-30「用rag 找到的数据在kb 里面的 然后又是咱们的两种model 做 deepseek 还有 gpt」).

Same KB evidence, different writer. For each of the 239 eApple questions, the EXACT prompt AppleMind's writer received
(analysis/eapple_prior_lane_20261028/calls/<qid>/v3p2/initial/writer_prompt.txt — written by run_call.py from
`_writer_prompt(packet)`, i.e. the answer contract + the frozen retrieved KB evidence) is sent unchanged, as one user
message, to:
  ds_kb   deepseek-v4-pro (default thinking; same model + settings as the closed-book DeepSeek arm)
  gpt_kb  gpt-5-mini, reasoning effort high (same as the closed-book GPT arm)
No new retrieval, no system prompt. The answer is the writer JSON's "answer" field, parsed with the same rule as
rag/hybrid.py:_json_from_text (whole text, else first '{' to last '}'), and stripped, as compose_and_verify does.
A reply that does not parse is a FAILURE and is recorded, never replaced (AppleMind's deterministic fallback is not
reproduced). Keys from .env, never printed. 402 / insufficient balance / insufficient_quota -> stop at once (rule 5).
    python3 run.py ds_kb|gpt_kb [-j N] [--limit N] [--lean]

--lean (曹 2026-11-30, to cut DeepSeek cost after two balance stops): the answer contract, question and stage skeleton are
unchanged, but each EVIDENCE item keeps only id, sentence and provenance {source_title, source_kind, tier, year}
(structured_claims, conditions, domain, score, slot, asked, statement, source_id, source_locator dropped). Recorded per
question as request.json "prompt_variant"; questions answered before the switch keep the full prompt (caveat).
"""
import json, re, sys, time, urllib.request, urllib.error
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
LANE = ROOT / "analysis/eapple_prior_lane_20261028/calls"
ENV = dict(l.split("=", 1) for l in (ROOT / ".env").read_text().splitlines() if "=" in l and not l.startswith("#"))
KEYS = {k: v.strip().strip('"').strip("'") for k, v in ENV.items()}
QIDS = sorted(json.loads((ROOT / "analysis/agrigpt_eapple_20261030/answers_raw.json").read_text()))
STOP = False
ANSI_RE = re.compile(r"\x1b\[[0-9;?]*[ -/]*[@-~]")
CONTROL_RE = re.compile(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]")


def parse(text):
    text = CONTROL_RE.sub("", ANSI_RE.sub("", text).replace("\x1b", "")).strip()
    try:
        return json.loads(text, strict=False)
    except json.JSONDecodeError:
        pass
    a, b = text.find("{"), text.rfind("}")
    if a >= 0 and b > a:
        return json.loads(text[a:b + 1], strict=False)
    raise ValueError("writer did not return JSON")


def post(url, body, headers):
    for attempt in range(6):
        req = urllib.request.Request(url, data=json.dumps(body).encode(), headers=headers)
        try:
            with urllib.request.urlopen(req, timeout=1800) as r:
                return json.load(r)
        except urllib.error.HTTPError as e:
            msg = e.read().decode()[:500]
            if e.code == 402 or "Insufficient Balance" in msg or "insufficient_quota" in msg:
                raise SystemExit(f"OUT OF CREDITS: {msg}")
            if e.code in (429, 500, 502, 503) and attempt < 5:
                time.sleep(10 * 2 ** attempt); continue
            raise RuntimeError(f"HTTP {e.code}: {msg}")
        except (urllib.error.URLError, TimeoutError):
            if attempt < 5:
                time.sleep(10 * 2 ** attempt); continue
            raise


def call_ds(prompt):
    body = {"model": "deepseek-v4-pro", "messages": [{"role": "user", "content": prompt}], "max_tokens": MAX_OUT,
            "stream": False}
    r = post("https://api.deepseek.com/chat/completions", body,
             {"Authorization": f"Bearer {KEYS['DEEPSEEK_API_KEY']}", "Content-Type": "application/json"})
    ch = (r.get("choices") or [{}])[0]
    ok = ch.get("finish_reason") == "stop"
    return body, r, (ch.get("message") or {}).get("content") or "", ok, r.get("usage"), r.get("model")


def call_gpt(prompt):
    body = {"model": "gpt-5-mini", "input": prompt, "reasoning": {"effort": "high"}, "max_output_tokens": MAX_OUT}
    r = post("https://api.openai.com/v1/responses", body,
             {"Authorization": f"Bearer {KEYS['OPENAI_API_KEY']}", "Content-Type": "application/json"})
    text = "".join(c.get("text", "") for o in r.get("output", []) if o.get("type") == "message"
                   for c in o.get("content", []))
    return body, r, text, r.get("status") == "completed", r.get("usage"), r.get("model")


# claude_kb (曹 2026-12-03「AppleMind 当时的写手模型没有被记录下来 … 那你就用opus 5.5 重新跑一次」): the October v3p2 writer
# recorded only "claude -p", so its model is an inference. This arm sends the SAME frozen writer_prompt.txt to `claude -p`
# with the model PINNED and asserted from modelUsage. Isolation as in claude_closedbook_eapple_20261130/run.py: empty cwd,
# no tools / MCP / settings. CAVEAT: the October call ran `claude -p` with defaults (tools/cwd unrecorded); no AppleMind
# post-processing here, as for the other swap arms.
CLAUDE_MODEL = "claude-opus-5-5"
CLAUDE_CWD = Path("/private/tmp/claude-501/-Users-choya-Thesis-application-Make-source-complete/"
                  "9341be35-4a70-414a-8632-e778207ba6fd/scratchpad/claude_kb_cwd")
CLAUDE_CMD = ["claude", "-p", "--model", CLAUDE_MODEL, "--tools", "", "--strict-mcp-config", "--setting-sources", "",
              "--no-session-persistence", "--output-format", "stream-json", "--verbose"]


def call_claude(prompt):
    import subprocess
    CLAUDE_CWD.mkdir(parents=True, exist_ok=True)
    last = None
    for attempt in range(4):
        p = subprocess.run(CLAUDE_CMD, input=prompt, capture_output=True, text=True, cwd=CLAUDE_CWD, timeout=1200)
        try:
            events = [json.loads(l) for l in p.stdout.splitlines() if l.strip()]
            r = next(e for e in reversed(events) if e.get("type") == "result")
        except (json.JSONDecodeError, StopIteration):
            last = f"no result event rc={p.returncode} {p.stderr[:300]}"; time.sleep(15 * 2 ** attempt); continue
        if r.get("is_error") or r.get("subtype") != "success" or not (r.get("result") or "").strip():
            last = f"error {r.get('subtype')} {r.get('api_error_status')} {str(r.get('result'))[:200]}"
            if "credit" in str(r.get("result")).lower():
                raise SystemExit(f"OUT OF CREDITS: {r.get('result')}")
            time.sleep(15 * 2 ** attempt); continue
        inits = [e.get("tools") for e in events if e.get("type") == "system" and e.get("subtype") == "init"]
        tool_uses = [c.get("name") for e in events if e.get("type") == "assistant"
                     for c in (e.get("message") or {}).get("content") or [] if isinstance(c, dict) and c.get("type") == "tool_use"]
        models = sorted((r.get("modelUsage") or {}).keys())
        if models != [CLAUDE_MODEL] or any(t for t in inits) or not inits or tool_uses:
            raise SystemExit(f"STOP isolation/model check failed: models={models} init_tools={inits} tool_uses={tool_uses}")
        body = {"command": CLAUDE_CMD, "cwd": str(CLAUDE_CWD)}
        usage = dict(r.get("usage") or {}, cost_usd_list=r.get("total_cost_usd"))
        return body, r, r["result"], True, usage, models[0]
    raise RuntimeError(last)


ARMS = {"ds_kb": call_ds, "gpt_kb": call_gpt, "claude_kb": call_claude}
MAX_OUT = int(sys.argv[sys.argv.index("--max-out") + 1]) if "--max-out" in sys.argv else 32000
# 曹 2026-11-30「要」: questions that hit the 32000 output cap (reasoning used it all) are retried ONCE with --max-out 64000;
# recorded per question in request.json body_without_prompt; differs from the closed-book arms (caveat).


LEAN = "--lean" in sys.argv
PROV_KEEP = ("source_title", "source_kind", "tier", "year")


def lean_prompt(prompt):
    i = prompt.rfind("\nEVIDENCE: ")
    ev = json.loads(prompt[i + len("\nEVIDENCE: "):])
    slim = [{"id": e["id"], "sentence": e["sentence"],
             "provenance": {k: (e.get("provenance") or {}).get(k) for k in PROV_KEEP}} for e in ev]
    return prompt[:i] + "\nEVIDENCE: " + json.dumps(slim, ensure_ascii=False)


def one(arm, qid):
    global STOP
    d = HERE / "calls" / qid / arm / "initial"
    if STOP or (d / "answer.json").exists():
        return qid, "skip"
    if "--skip-failed" in sys.argv and (d / "raw_failed.json").exists():   # retried separately at the end
        return qid, "skip"
    d.mkdir(parents=True, exist_ok=True)
    prompt = (LANE / qid / "v3p2/initial/writer_prompt.txt").read_text()
    if LEAN:
        prompt = lean_prompt(prompt)
    t0 = time.time()
    try:
        body, resp, text, ok, usage, model = ARMS[arm](prompt)
    except SystemExit as e:
        STOP = True; return qid, str(e)
    except Exception as e:  # noqa: BLE001
        return qid, f"FAIL {e!r}"[:300]
    meta = {"seconds": round(time.time() - t0, 1), "usage": usage, "model_returned": model}
    if not ok or not text.strip():
        (d / "raw_failed.json").write_text(json.dumps(resp, ensure_ascii=False, indent=1))
        return qid, "FAIL incomplete"
    try:
        out = parse(text)
        ans = (out.get("answer") or "").strip()
        assert ans, "empty answer field"
    except Exception as e:  # noqa: BLE001
        (d / "raw_failed.json").write_text(json.dumps(resp, ensure_ascii=False, indent=1))
        (d / "timing_failed.json").write_text(json.dumps(meta, indent=1))
        return qid, f"FAIL parse {e!r}"[:200]
    body_rec = {k: v for k, v in body.items() if k not in ("messages", "input")}
    (d / "request.json").write_text(json.dumps({"qid": qid, "arm": arm, "turn": "initial", "body_without_prompt": body_rec,
                                                "prompt_file": str((LANE / qid / "v3p2/initial/writer_prompt.txt")
                                                                   .relative_to(ROOT)),
                                                "prompt_variant": "lean_evidence" if LEAN else "full",
                                                "prompt_chars": len(prompt)}, indent=1))
    (d / "raw.json").write_text(json.dumps(resp, ensure_ascii=False, indent=1))
    (d / "timing.json").write_text(json.dumps(meta, indent=1))
    (d / "answer.json").write_text(json.dumps({"answer": ans, "writer_json": out}, ensure_ascii=False, indent=1))
    return qid, "ok"


def main():
    arm = sys.argv[1]; assert arm in ARMS
    j = int(sys.argv[sys.argv.index("-j") + 1]) if "-j" in sys.argv else 6
    qs = QIDS[:int(sys.argv[sys.argv.index("--limit") + 1])] if "--limit" in sys.argv else QIDS
    if "--reverse" in sys.argv:   # a second worker from the other end, so a running one need not be killed
        qs = qs[::-1]
    assert len(QIDS) == 239
    with ThreadPoolExecutor(j) as ex:
        for n, (q, s) in enumerate(ex.map(lambda q: one(arm, q), qs), 1):
            if s != "skip":
                print(n, q, s, flush=True)
    done = [q for q in QIDS if (HERE / "calls" / q / arm / "initial/answer.json").exists()]
    usage = {}
    for q in done:
        u = json.loads((HERE / "calls" / q / arm / "initial/timing.json").read_text())["usage"] or {}
        for k, v in u.items():
            if isinstance(v, (int, float)):
                usage[k] = usage.get(k, 0) + v
            elif isinstance(v, dict):
                for k2, v2 in v.items():
                    if isinstance(v2, (int, float)):
                        usage[f"{k}.{k2}"] = usage.get(f"{k}.{k2}", 0) + v2
    summ = {"arm": arm, "answered": len(done), "of": len(QIDS), "missing": sorted(set(QIDS) - set(done)), "usage": usage}
    (HERE / f"RUN_SUMMARY_{arm}.json").write_text(json.dumps(summ, indent=1))
    print(json.dumps({k: summ[k] for k in ("arm", "answered", "of")} | {"usage": usage}))


if __name__ == "__main__":
    main()
