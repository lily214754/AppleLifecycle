#!/usr/bin/env python3
"""Claude closed-book arm = Lin et al. 2026 Table 6 "Only-LLM", with the SAME writer command as AppleMind v3p2
(`claude -p`, analysis/eapple_prior_lane_20261028). 曹 2026-11-30「Claude 闭卷，不给 KB 做这个」.

Same shape as analysis/deepseek_eapple_20261124/run.py: the question verbatim, no system prompt, no KB evidence,
no web. Isolation is structural, not a promise: the CLI runs from an EMPTY directory outside the repo with
--tools "" (no file/bash/web tools), --strict-mcp-config (no MCP servers), --setting-sources "" (no project/user
settings, so no repo CLAUDE.md) and --no-session-persistence. Every call's model is read from modelUsage and must
equal EXPECTED_MODEL — the October v3p2 writer recorded only "claude -p", so a silent model change would make this
arm not the same writer. Saves calls/<qid>/claude_cb/initial/{request,answer,timing,raw}.json + answers.json +
RUN_SUMMARY.json. Resumable.  python3 run.py [-j 6]"""
import json, subprocess, sys, time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
CWD = Path("/private/tmp/claude-501/-Users-choya-Thesis-application-Make-source-complete/"
           "b73b5085-8457-46d2-b738-aee4217d7d74/scratchpad/closedbook_cwd")
EXPECTED_MODEL = "claude-opus-5-5"
CMD = ["claude", "-p", "--tools", "", "--strict-mcp-config", "--setting-sources", "", "--no-session-persistence",
       "--output-format", "stream-json", "--verbose"]
QIDS = set(json.loads((ROOT / "analysis/agrigpt_eapple_20261030/answers_raw.json").read_text()))
BANK = {r["qid"]: r["question"] for f in ("question200.json", "question_ext48_20261027.json")
        for r in json.loads((ROOT / "evaluation/eapple_pdf/bank" / f).read_text())}
STOP = False


def call(q):
    last = None
    for attempt in range(4):
        p = subprocess.run(CMD, input=q, capture_output=True, text=True, cwd=CWD, timeout=900)
        try:
            events = [json.loads(l) for l in p.stdout.splitlines() if l.strip()]
            r = next(e for e in reversed(events) if e.get("type") == "result")
        except (json.JSONDecodeError, StopIteration):
            last = f"no result event rc={p.returncode} {p.stderr[:300]}"; time.sleep(15 * 2 ** attempt); continue
        # isolation evidence from the stream itself: the init event must declare NO tools, and no tool_use block may occur
        inits = [e.get("tools") for e in events if e.get("type") == "system" and e.get("subtype") == "init"]
        tool_uses = [c.get("name") for e in events if e.get("type") == "assistant"
                     for c in (e.get("message") or {}).get("content") or [] if isinstance(c, dict) and c.get("type") == "tool_use"]
        r = {**r, "_init_tools": inits, "_tool_uses": tool_uses}
        if r.get("is_error") or r.get("subtype") != "success" or not (r.get("result") or "").strip():
            last = f"error {r.get('subtype')} {r.get('api_error_status')} {str(r.get('result'))[:200]}"
            time.sleep(15 * 2 ** attempt); continue
        return r
    raise RuntimeError(last)


def one(qid):
    global STOP
    d = HERE / "calls" / qid / "claude_cb" / "initial"
    if STOP or (d / "answer.json").exists():
        return qid, "skip"
    d.mkdir(parents=True, exist_ok=True)
    t0 = time.time()
    try:
        r = call(BANK[qid])
    except Exception as e:  # noqa: BLE001
        return qid, f"FAIL {e!r}"[:300]
    models = sorted((r.get("modelUsage") or {}).keys())
    # num_turns may be 2 when the CLI auto-resumes a cut-off stream (seen on e026/e043/e045, raw_refused.json kept);
    # that is not tool use. Tool use is judged from the stream: init tools must be [] and no tool_use may appear.
    sut = (r.get("usage") or {}).get("server_tool_use") or {}
    tools_used = (not r["_init_tools"] or any(t for t in r["_init_tools"]) or r["_tool_uses"]
                  or sut.get("web_search_requests") or sut.get("web_fetch_requests"))
    if models != [EXPECTED_MODEL] or tools_used:
        STOP = True
        (d / "raw_refused.json").write_text(json.dumps(r, ensure_ascii=False, indent=1))
        return qid, f"STOP model={models} init_tools={r['_init_tools']} tool_uses={r['_tool_uses']}"
    (d / "request.json").write_text(json.dumps({"qid": qid, "question": BANK[qid], "arm": "claude_cb", "turn": "initial",
                                                "command": CMD, "cwd": str(CWD), "model": models[0]}, ensure_ascii=False, indent=1))
    (d / "raw.json").write_text(json.dumps(r, ensure_ascii=False, indent=1))
    (d / "timing.json").write_text(json.dumps({"seconds": round(time.time() - t0, 1), "usage": r.get("usage"),
                                               "cost_usd_list": r.get("total_cost_usd")}, indent=1))
    (d / "answer.json").write_text(json.dumps({"answer": r["result"]}, ensure_ascii=False, indent=1))
    return qid, "ok"


def main():
    CWD.mkdir(parents=True, exist_ok=True)
    assert not any(CWD.iterdir()), f"{CWD} must be empty"
    j = int(sys.argv[sys.argv.index("-j") + 1]) if "-j" in sys.argv else 6
    qids = sorted(QIDS)
    assert len(qids) == 239 and all(q in BANK for q in qids)
    with ThreadPoolExecutor(j) as ex:
        for n, (q, s) in enumerate(ex.map(one, qids), 1):
            if s != "skip":
                print(n, q, s, flush=True)
    ans, cost, out_tok = {}, 0.0, 0
    for q in qids:
        a = HERE / "calls" / q / "claude_cb/initial/answer.json"
        if a.exists():
            ans[q] = json.loads(a.read_text())["answer"]
            t = json.loads((a.parent / "timing.json").read_text())
            cost += t.get("cost_usd_list") or 0; out_tok += (t.get("usage") or {}).get("output_tokens", 0)
    words = sorted(len(v.split()) for v in ans.values())
    (HERE / "answers.json").write_text(json.dumps(ans, ensure_ascii=False, indent=1))
    (HERE / "RUN_SUMMARY.json").write_text(json.dumps({
        "model": EXPECTED_MODEL, "command": CMD, "questions": len(qids), "answered": len(ans),
        "missing": sorted(set(qids) - set(ans)), "output_tokens": out_tok, "cost_usd_list_upper_bound": round(cost, 2),
        "median_words": words[len(words) // 2] if words else None}, indent=1))
    print(json.dumps({"answered": len(ans), "of": len(qids), "cost_usd_list": round(cost, 2)}))


if __name__ == "__main__":
    main()
