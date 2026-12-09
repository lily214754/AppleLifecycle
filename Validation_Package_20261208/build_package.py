"""Validation package for the paper's \\section{Validation} (曹 2026-12-08). Folders are named after the parts of that
section; files after the rows of its Table tab:results. READ-ONLY over the existing runs: nothing is re-run, re-judged
or re-embedded, and every figure is recomputed from per-question rows and ASSERTED equal to the paper before zipping.

  python3 analysis/validation_package_20261208/build_package.py      -> Validation_Package_20261208/ + .zip

  Lifecycle KB/                     index agent-schema-20261026-110703.sqlite (the one the KB runs retrieved from):
                                    288,175 claims / 178,628 fragments / 3,264 sources. Private farm records excluded.
  Baselines and Comparison Setup/   per system: the EXACT text sent per question + each call's request.json copied
                                    byte-for-byte; KB prompts rebuilt by the run script's own lean_prompt() where the
                                    call recorded prompt_variant=lean_evidence, every length == recorded prompt_chars.
  Dataset/                          239 judged questions (e203 NO_CORE never judged), 1,357 ground-truth claims (684 core).
  Metrics/                          judge + web-review briefs (byte-identical across all six judge rounds), scoring code.
  Results/                          one CSV per system + all systems, claim-level judgments, results table.
"""
import ast, csv, gzip, hashlib, json, shutil, sqlite3, sys, zipfile
from datetime import datetime
from pathlib import Path

P = Path(__file__).resolve().parent
ROOT = P.parents[1]
A = ROOT / "analysis"
OUT = P / "Validation_Package_20261208"
INDEX = ROOT / "apple_kb_structured_rag/index/agent-schema-20261026-110703.sqlite"
D_KB, D_SETUP, D_DATA, D_MET, D_RES = (OUT / n for n in ("Lifecycle KB", "Baselines and Comparison Setup", "Dataset",
                                                          "Metrics", "Results"))

# arm -> (paper label, answer root, call subfolder, judge round holding its L3 judgments, scores.json holding its rows,
#         run script)
ARMS = {
    "agri":      ("AgriGPT", "agrigpt_eapple_20261030", "agri", "agrigpt_judge_v2_20261109", "kbswap_judge_v2_20261130", None),
    "gpt":       ("GPT-5-mini", "gpt5mini_eapple_20261124", "gpt", "gpt5mini_judge_v2_20261124", "kbswap_judge_v2_20261130", "gpt5mini_eapple_20261124/run.py"),
    "gpt_kb":    ("GPT-5-mini + Lifecycle KB", "kb_writer_swap_20261130", "gpt_kb", "kbswap_judge_v2_20261130", "kbswap_judge_v2_20261130", "kb_writer_swap_20261130/run.py"),
    "deepseek":  ("DeepSeek-V4-Pro", "deepseek_eapple_20261124", "deepseek", "deepseek_judge_v2_20261125", "kbswap_judge_v2_20261130", "deepseek_eapple_20261124/run.py"),
    "ds_kb":     ("DeepSeek-V4-Pro + Lifecycle KB", "kb_writer_swap_20261130", "ds_kb", "kbswap_judge_v2_20261130", "kbswap_judge_v2_20261130", "kb_writer_swap_20261130/run.py"),
    "claude_cb": ("Claude Opus 5.5", "claude_closedbook_eapple_20261130", "claude_cb", "claudecb_judge_v2_20261130", "kbswap_judge_v2_20261130", "claude_closedbook_eapple_20261130/run.py"),
    "claude_kb": ("Claude Opus 5.5 + Lifecycle KB", "kb_writer_swap_20261130", "claude_kb", "claudekb_judge_v2_20261203", "claudekb_judge_v2_20261203", "kb_writer_swap_20261130/run.py"),
}
KB_ARMS = {"gpt_kb", "ds_kb", "claude_kb"}
ORDER = ["agri", "gpt", "gpt_kb", "deepseek", "ds_kb", "claude_cb", "claude_kb"]
PAIRS = [("gpt", "gpt_kb"), ("deepseek", "ds_kb"), ("claude_cb", "claude_kb")]
# The paper's Table tab:results, typed ONCE so the build fails if any recomputed figure differs.
PAPER = {"agri": (0.833, 0.709, 0.796, 56.1, 81, 18), "gpt": (0.595, 0.647, 0.611, 51.3, 69, 32),
         "gpt_kb": (0.847, 0.709, 0.806, 62.1, 98, 4), "deepseek": (0.640, 0.682, 0.652, 56.0, 77, 25),
         "ds_kb": (0.869, 0.704, 0.820, 62.0, 104, 9), "claude_cb": (0.692, 0.671, 0.686, 68.3, 119, 22),
         "claude_kb": (0.904, 0.722, 0.850, 65.5, 110, 7)}
RESULT_COLS = ["system", "model", "qid", "question", "answer",
               "core_ground_truth_claims", "n_core", "n_core_covered", "covered_core_claims", "missing_core_claims",
               "complete_core_answer", "core_contradicted", "contradicted_core_claims",
               "n_detail_covered", "n_detail", "TP", "FP", "FN", "FC", "SS", "ACC", "agrigpt_share_link"]


def jdump(path, obj):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(obj, ensure_ascii=False, indent=1))


def write_csv(path, header, rows):
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f); w.writerow(header); w.writerows(rows)


def model_of(req, call):
    """The model that wrote the answer, from what the call recorded (never assumed)."""
    body = req.get("body_without_prompt") or {}
    if isinstance(body, str):
        body = ast.literal_eval(body)
    if body.get("model"):
        return body["model"]
    cmd = body.get("command") or []
    if "--model" in cmd:
        return cmd[cmd.index("--model") + 1]
    if req.get("model"):
        return req["model"]
    raw = call / "raw.json"
    if raw.exists():
        r = json.loads(raw.read_text())
        if isinstance(r, dict):
            return r.get("model") or next(iter(r.get("modelUsage") or {}), None)
    return "AgriGPT (ChatGPT custom GPT)" if req.get("arm") == "agri" else None


# ---------------------------------------------------------------------------------------------- Dataset
def dataset(qids, gold):
    sys.path.insert(0, str(A / "eapple_embed_ab_20261026"))
    import judge_io                                                     # noqa: PLC0415  source page text
    qrows, arows = [], []
    (D_DATA / "eApples source pages").mkdir(parents=True, exist_ok=True)
    for q in qids:
        g = gold[q]
        src = judge_io.source_text(q)
        first = src.splitlines()[0] if src.startswith("SOURCE:") else ""
        name = first[len("SOURCE: "):].rsplit(" sha256 ", 1)[0] if first else ""
        (D_DATA / "eApples source pages" / f"{q}.txt").write_text(src)
        core = [a for a in g["atoms"] if a["role"] == "core"]
        qrows.append([q, g["question"], name, g["gold_answer"], len(g["atoms"]), len(core)])
        arows += [[q, a["id"], a["role"], a["text"]] for a in g["atoms"]]
    write_csv(D_DATA / "eApples benchmark questions.csv",
              ["qid", "question", "eapples_source_page", "reference_answer", "n_ground_truth_claims", "n_core"], qrows)
    write_csv(D_DATA / "ground-truth claims.csv", ["qid", "claim_id", "role", "claim"], arows)
    jdump(D_DATA / "ground-truth claims (judge copy).json", {q: gold[q] for q in qids})
    n, c = len(arows), sum(r[2] == "core" for r in arows)
    assert (len(qids), n, c) == (239, 1357, 684), (len(qids), n, c)
    return {"questions": len(qids), "claims": n, "core": c, "detail": n - c}


# ---------------------------------------------------------------------------------------------- Lifecycle KB
def kb():
    D_KB.mkdir(parents=True, exist_ok=True)
    db = sqlite3.connect(f"file:{INDEX}?mode=ro", uri=True)
    meta = dict(db.execute("select key, value from meta"))
    fcols = [r[1] for r in db.execute("pragma table_info(fragments)")]
    JSONF = {"stage_codes", "cultivar", "rootstock", "target_agent", "active_ingredient", "product", "source_locator",
             "dimensions", "modules"}
    nf = 0
    with gzip.open(D_KB / "fragments.jsonl.gz", "wt", encoding="utf-8") as f:
        for row in db.execute("select * from fragments order by fragment_id"):
            rec = dict(zip(fcols, row))
            for k in JSONF:
                if isinstance(rec.get(k), str) and rec[k][:1] in "[{":
                    try:
                        rec[k] = json.loads(rec[k])
                    except ValueError:
                        pass
            f.write(json.dumps(rec, ensure_ascii=False) + "\n"); nf += 1
    nc, mods = 0, {}
    with gzip.open(D_KB / "claims.jsonl.gz", "wt", encoding="utf-8") as f:
        for cid, fid, mod, sc in db.execute("select claim_id, fragment_id, module, structured_claims from claims order by claim_id"):
            recs = json.loads(sc) if sc else []
            rec = recs[0] if len(recs) == 1 else {"records": recs}       # the stored TOKM claim record(s)
            f.write(json.dumps({"claim_id": cid, "fragment_id": fid, "module": mod, "record": rec}, ensure_ascii=False) + "\n")
            nc += 1; mods[mod] = mods.get(mod, 0) + 1
    ns = db.execute("select count(distinct source_id) from fragments").fetchone()[0]
    write_csv(D_KB / "sources.csv", ["source_id", "source_title", "source_kind", "tier", "year", "fragments"],
              db.execute("select source_id, max(source_title), max(source_kind), max(tier), max(year), count(*) "
                         "from fragments group by source_id order by source_id"))
    assert (nc, nf, ns) == (288175, 178628, 3264), (nc, nf, ns)
    for s in ("CLAIM_SCHEMA.md", "FRAGMENT_SCHEMA.md", "STAGE_SPEC.md"):
        if (ROOT / "spec" / s).exists():
            shutil.copy(ROOT / "spec" / s, D_KB / s)
    stats = {"index": INDEX.name, "built": json.loads(meta["generated_at"]), "claims": nc, "fragments": nf,
             "sources": ns, "claims_by_TOKM_module": mods, "farm_records": "not exported (private pilot-farm data)"}
    jdump(D_KB / "KB_STATS.json", stats)
    return stats


# ---------------------------------------------------------------------------------------------- Baselines and Comparison Setup
def setup(qids):
    """The prompts exactly as sent — nothing written or edited here."""
    src = (A / "kb_writer_swap_20261130/run.py").read_text()
    g = {"json": json}
    exec(src[src.index("PROV_KEEP ="):src.index("def one(")], g)        # the run script's own lean_prompt, unmodified
    lean = g["lean_prompt"]
    agri_raw = json.loads((A / "agrigpt_eapple_20261030/answers_raw.json").read_text())
    report = {}
    for arm in ORDER:
        label, ans_root, sub, _, _, run = ARMS[arm]
        pd = D_SETUP / label
        (pd / "request_records").mkdir(parents=True, exist_ok=True)
        (pd / "prompts").mkdir(exist_ok=True)
        variants = {}
        for q in qids:
            call = A / ans_root / "calls" / q / sub / "initial"
            shutil.copy(call / "request.json", pd / "request_records" / f"{q}.json")
            req = json.loads((call / "request.json").read_text())
            if arm in KB_ARMS:
                full = (A / "eapple_prior_lane_20261028/calls" / q / "v3p2/initial/writer_prompt.txt").read_text()
                v = req.get("prompt_variant") or "full (variant not recorded; before the --lean switch)"
                sent = lean(full) if req.get("prompt_variant") == "lean_evidence" else full
                assert len(sent) == int(req["prompt_chars"]), (arm, q)
            elif arm == "agri":
                t = agri_raw[q] if isinstance(agri_raw[q], str) else json.dumps(agri_raw[q])
                body = t.split("\n", 1)[1]
                sent = body[:body.index("\nAnswer\n")].strip()
                v = "question typed into AgriGPT (ChatGPT custom GPT)"
            else:
                if "body" in req:
                    b = ast.literal_eval(req["body"]) if isinstance(req["body"], str) else req["body"]
                    sent = b.get("input") or b["messages"][0]["content"]
                else:
                    sent = req["question"]                                # run.py sends BANK[qid] on stdin
                v = "question only"
            if arm not in KB_ARMS:
                assert sent.strip() == req.get("question", sent).strip(), (arm, q)
            variants[v] = variants.get(v, 0) + 1
            (pd / "prompts" / f"{q}.txt").write_text(sent)
        if run:
            shutil.copy(A / run, pd / "run.py")
        report[label] = variants
    rows = "\n".join(f"| {k} | " + "; ".join(f"{n} × {v}" for v, n in vs.items()) + " |" for k, vs in report.items())
    (D_SETUP / "README.md").write_text(f"""# Baselines and Comparison Setup — prompts exactly as sent

One folder per system, named as in the results table. `prompts/<qid>.txt` is the text that system's model received for
that question; `request_records/<qid>.json` is that call's own request record, copied unchanged; `run.py` is the script
that made the calls (none for AgriGPT, which was queried through ChatGPT). Nothing here was written or edited for the
package.

| system | prompt sent (count over {len(qids)} questions) |
|---|---|
{rows}

- **GPT-5-mini, DeepSeek-V4-Pro, Claude Opus 5.5 (without KB)**: the question only — no system prompt, no instruction,
  no evidence (checked: prompt == question for every question).
- **AgriGPT**: the question typed into the AgriGPT custom GPT on ChatGPT (its own instructions are not public); the share
  link is in each request record and in `Results/AgriGPT.csv`.
- **… + Lifecycle KB**: one user message with the answer instructions, `QUESTION: …` and the retrieved KB evidence
  (`EVIDENCE: […]`); the same retrieved evidence for all three LLMs. For DeepSeek-V4-Pro + Lifecycle KB, 182 questions
  were sent the *lean_evidence* form (each evidence item reduced to id, sentence and source title/kind/tier/year by
  `run.py`'s `lean_prompt()`, used to cut cost); every other KB prompt is the full form. Each file's length equals the
  `prompt_chars` recorded by the run.
""")
    print("prompts:", report)
    return report


# ---------------------------------------------------------------------------------------------- Results
def results(qids, gold):
    rows = {}
    for src in {v[4] for v in ARMS.values()}:
        for r in json.loads((A / src / "scores.json").read_text())["rows"]:
            if r["layer"] == "L3":
                rows.setdefault((src, r["arm"]), {})[r["qid"]] = r
    agri_req = {}
    summary, perq, all_rows, mism = {}, {}, [], []
    for arm in ORDER:
        label, ans_root, sub, jsrc, ssrc, _ = ARMS[arm]
        J = json.loads((A / jsrc / "judgments_L3.json").read_text())["L3"]
        R = rows[(ssrc, arm)]
        assert set(R) == set(qids), arm
        out_j, out_rows = [], []
        for q in qids:
            call = A / ans_root / "calls" / q / sub / "initial"
            ans = json.loads((call / "answer.json").read_text())
            req = json.loads((call / "request.json").read_text())
            ann = J[q][arm]
            claims = {}
            for c in ann["claims"]:
                if c["verdict"] != "EXCLUDED":
                    claims.setdefault(c["key"], c)
            atoms = {a["id"]: a for a in gold[q]["atoms"]}
            core = {k for k, a in atoms.items() if a["role"] == "core"}
            cov = set(ann["covered_gold"]) & set(atoms)
            tp = sum(c["verdict"] == "TP" for c in claims.values()); fp = sum(c["verdict"] == "FP" for c in claims.values())
            r = R[q]
            # the judgment must reproduce the scored row
            assert (tp, fp, len(set(atoms) - cov), len(core & cov), bool(ann["core_contradiction"])) == \
                   (r["TP"], r["FP"], r["FN"], r["core_covered"], bool(r["core_contradiction"])), (arm, q)
            contra = [x for x in (ann.get("contradicted_core") or []) if x in core]
            if bool(contra) != bool(ann["core_contradiction"]):
                mism.append((arm, q))
            line = lambda ids: "\n".join(f"{i}: {atoms[i]['text']}" for i in sorted(ids))
            out_j.append({"system": label, "qid": q, "answer_claims": ann["claims"],
                          "covered_ground_truth_claims": sorted(cov), "core_contradiction": ann["core_contradiction"],
                          "contradicted_core": ann.get("contradicted_core") or []})
            out_rows.append([label, model_of(req, call), q, gold[q]["question"], ans["answer"],
                             line(core), len(core), r["core_covered"], line(core & cov), line(core - cov),
                             "yes" if r["core_pass"] else "no", "yes" if r["core_contradiction"] else "no", line(contra),
                             len(cov - core), len(set(atoms) - core),
                             r["TP"], r["FP"], r["FN"], round(r["FC"], 4), round(r["SS"], 4), round(r["ACC"], 4),
                             req.get("source", "")])
        (D_RES / "judgments").mkdir(parents=True, exist_ok=True)
        with open(D_RES / "judgments" / f"{label} - judgments.jsonl", "w", encoding="utf-8") as f:
            f.writelines(json.dumps(x, ensure_ascii=False) + "\n" for x in out_j)
        write_csv(D_RES / f"{label}.csv", RESULT_COLS, out_rows)
        all_rows.extend(out_rows)
        n = len(qids); rs = [R[q] for q in qids]
        s = {"system": label, "N": n, "FC": sum(r["FC"] for r in rs) / n, "SS": sum(r["SS"] for r in rs) / n,
             "ACC": sum(r["ACC"] for r in rs) / n, "core_covered": sum(r["core_covered"] for r in rs),
             "core_coverage_pct": 100 * sum(r["core_covered"] for r in rs) / 684,
             "complete_core_answers": sum(bool(r["core_pass"]) for r in rs),
             "core_contradicted_answers": sum(bool(r["core_contradiction"]) for r in rs),
             "TP": sum(r["TP"] for r in rs), "FP": sum(r["FP"] for r in rs), "FN": sum(r["FN"] for r in rs),
             "judgment_round": jsrc}
        got = (round(s["FC"], 3), round(s["SS"], 3), round(s["ACC"], 3), round(s["core_coverage_pct"], 1),
               s["complete_core_answers"], s["core_contradicted_answers"])
        assert got == PAPER[arm], (arm, got, PAPER[arm])
        summary[arm] = s; perq[arm] = {q: R[q]["ACC"] for q in qids}
    write_csv(D_RES / "all systems.csv", RESULT_COLS, all_rows)
    assert not mism, mism
    # table + paired deltas
    lines = ["| Method | FC | SS | ACC | Core coverage | Complete core answers | Core-contradicted answers |",
             "|---|---|---|---|---|---|---|"]
    for a in ORDER:
        s = summary[a]
        lines.append(f"| {s['system']} | {s['FC']:.3f} | {s['SS']:.3f} | {s['ACC']:.3f} | {s['core_coverage_pct']:.1f}% | "
                     f"{s['complete_core_answers']} | {s['core_contradicted_answers']} |")
    lines += ["", "| Δ with Lifecycle KB (same LLM) | ΔFC | ΔSS | ΔACC | Δcore coverage | Δcomplete | Δcontradicted | "
              "paired ΔACC (se) | questions better / worse |", "|---|---|---|---|---|---|---|---|---|"]
    deltas = {}
    for b, k in PAIRS:
        sb, sk = summary[b], summary[k]
        diffs = [perq[k][q] - perq[b][q] for q in qids]
        n = len(diffs); m = sum(diffs) / n
        se = (sum((x - m) ** 2 for x in diffs) / (n - 1) / n) ** .5
        dd = {"dFC": sk["FC"] - sb["FC"], "dSS": sk["SS"] - sb["SS"], "dACC": sk["ACC"] - sb["ACC"],
              "dcore_coverage_pct": sk["core_coverage_pct"] - sb["core_coverage_pct"],
              "dcomplete": sk["complete_core_answers"] - sb["complete_core_answers"],
              "dcontradicted": sk["core_contradicted_answers"] - sb["core_contradicted_answers"],
              "contradicted_reduction_pct": 100 * (sb["core_contradicted_answers"] - sk["core_contradicted_answers"])
                                            / sb["core_contradicted_answers"],
              "paired_dACC_mean": m, "paired_dACC_se": se,
              "questions_better": sum(x > 0 for x in diffs), "questions_worse": sum(x < 0 for x in diffs)}
        deltas[f"{sk['system']} minus {sb['system']}"] = dd
        lines.append(f"| {sk['system']} − {sb['system']} | {dd['dFC']:+.3f} | {dd['dSS']:+.3f} | {dd['dACC']:+.3f} | "
                     f"{dd['dcore_coverage_pct']:+.1f}% | {dd['dcomplete']:+d} | {dd['dcontradicted']:+d} "
                     f"({-dd['contradicted_reduction_pct']:.1f}%) | {m:+.3f} ({se:.3f}) | "
                     f"{dd['questions_better']} / {dd['questions_worse']} |")
    (D_RES / "results table.md").write_text("\n".join(lines) + "\n")
    jdump(D_RES / "results summary.json", {"systems": {summary[a]["system"]: summary[a] for a in ORDER}, "deltas": deltas})
    write_csv(D_RES / "ACC per question.csv", ["qid"] + [summary[a]["system"] for a in ORDER],
              [[q] + [round(perq[a][q], 6) for a in ORDER] for q in qids])
    return lines


# ---------------------------------------------------------------------------------------------- Metrics
def metrics():
    D_MET.mkdir(parents=True, exist_ok=True)
    briefs = {f: hashlib.sha256((A / ARMS[a][3] / f).read_bytes()).hexdigest()
              for a in ORDER for f in ("BRIEF.md", "web/WEB_REVIEW_BRIEF.md")}
    for f in ("BRIEF.md", "web/WEB_REVIEW_BRIEF.md"):
        assert len({hashlib.sha256((A / ARMS[a][3] / f).read_bytes()).hexdigest() for a in ORDER}) == 1, f
    shutil.copy(A / "agrigpt_judge_v2_20261109/BRIEF.md", D_MET / "JUDGE_BRIEF.md")
    shutil.copy(A / "agrigpt_judge_v2_20261109/web/WEB_REVIEW_BRIEF.md", D_MET / "WEB_REVIEW_BRIEF.md")
    shutil.copy(A / "kbswap_judge_v2_20261130/judge_k2.py", D_MET / "judge_and_score.py")
    if (ROOT / "spec/RAG_ANSWER_EVALUATION.md").exists():
        shutil.copy(ROOT / "spec/RAG_ANSWER_EVALUATION.md", D_MET / "RAG_ANSWER_EVALUATION.md")
    (D_MET / "README.md").write_text("""# Metrics

Per question i (answer ŷ_i, reference answer y_i):
- FC_i = 2TP_i / (2TP_i + FP_i + FN_i) — TP: answer claims supported; FP: unsupported or contradicted; FN: ground-truth
  claims the answer omits.
- SS_i = cos(e(ŷ_i), e(y_i)), e = sentence-transformers/all-MiniLM-L6-v2 over the answer's scored claims and the
  reference answer.
- ACC_i = 0.7·FC_i + 0.3·SS_i. Each system's score is the mean over N = 239.
- Core coverage = covered core ground-truth claims / 684; complete core answer = every core claim covered and none
  contradicted; core-contradicted answer = the answer contradicts ≥1 core claim.

Verification: blind Claude judges (`JUDGE_BRIEF.md`) label each answer claim TP / FP / EXCLUDED against the ground-truth
claims and the source page; claims beyond the reference were then checked against authoritative web sources
(`WEB_REVIEW_BRIEF.md`; the reported layer, L3). Both briefs are byte-identical across all six judge rounds.
`judge_and_score.py` is the scoring code (formulas above).
""")


README = """# Validation package — apple lifecycle KB

Built {built} by `build_package.py`. Folders follow the parts of the paper's Validation section; system files follow the
rows of its results table. Every figure was recomputed from per-question rows and checked against the paper; the build
stops if any differs.

```
Lifecycle KB/                     the KB the "+ Lifecycle KB" systems retrieved from
Baselines and Comparison Setup/   per system: the exact prompt sent for each question, the call records, the run script
Dataset/                          the eApples benchmark: questions, reference answers, ground-truth claims (core/detail)
Metrics/                          FC / SS / ACC, judge and web-review briefs, scoring code
Results/                          one CSV per system + all systems, claim-level judgments, results table
```

## Lifecycle KB/
`claims.jsonl.gz` ({claims_kb:,} TOKM claims) · `fragments.jsonl.gz` ({fragments:,} evidence fragments) · `sources.csv`
({sources:,} source files) · schemas · `KB_STATS.json`. Exported from index `{index}` (built {kb_built}); private
pilot-farm records excluded.

## Baselines and Comparison Setup/
See its README: what each system was sent, verified against the run records.

## Dataset/
- `eApples benchmark questions.csv` — {questions} questions with their eApples source page and reference answer.
- `ground-truth claims.csv` — the reference answers decomposed into {claims} atomic claims: {core} core, {detail} detail.
- `eApples source pages/<qid>.txt` — the page text each reference answer came from.

## Results/
`<system>.csv` (one row per question) and `all systems.csv` ({rows} rows). Columns:

| column | meaning |
|---|---|
| system, model | the row of the results table, and the LLM that wrote the answer |
| qid, question, answer | the question and the full answer |
| core_ground_truth_claims, n_core | the core claims a complete answer must contain (`id: text`, one per line) |
| n_core_covered, covered_core_claims, missing_core_claims | which core claims the judge found in the answer, which are missing |
| complete_core_answer | yes = every core claim covered and none contradicted |
| core_contradicted, contradicted_core_claims | yes = the answer contradicts a core claim; which ones |
| n_detail_covered, n_detail | detail claims covered / total |
| TP, FP, FN, FC, SS, ACC | claim-level scores (see Metrics/) |
| agrigpt_share_link | AgriGPT only: the ChatGPT share link the answer was captured from |

`judgments/<system> - judgments.jsonl` — every answer claim with verdict, quote, support and reason.
`results table.md` · `results summary.json` · `ACC per question.csv`.

{table}

Caveats: one run per system; for some system pairs the judges differ (`judgment_round` in `results summary.json`);
AgriGPT answers were captured through its public ChatGPT interface.
"""


def main():
    if OUT.exists():
        shutil.rmtree(OUT)
    gold = json.loads((A / "eapple_gold_v2_rescore_20261027/gold_v2.json").read_text())
    qids = sorted(json.loads((A / "agrigpt_judge_v2_20261109/judgments.json").read_text())["L1"])
    ds = dataset(qids, gold); print("dataset", ds)
    st = kb(); print("kb", st)
    setup(qids)
    table = results(qids, gold); print("results: all 7 systems reproduce the paper table")
    metrics()
    shutil.copy(Path(__file__), OUT / "build_package.py")
    (OUT / "README.md").write_text(README.format(
        built=datetime.now().strftime("%Y-%m-%d %H:%M"), table="\n".join(table), index=st["index"],
        kb_built=st["built"], claims_kb=st["claims"], fragments=st["fragments"], sources=st["sources"],
        rows=7 * len(qids), **ds))
    sums = [f"{hashlib.sha256(p.read_bytes()).hexdigest()}  {p.relative_to(OUT)}"
            for p in sorted(OUT.rglob("*")) if p.is_file()]
    (OUT / "SHA256SUMS").write_text("\n".join(sums) + "\n")
    z = P / (OUT.name + ".zip")
    with zipfile.ZipFile(z, "w", zipfile.ZIP_DEFLATED) as zf:
        for p in sorted(OUT.rglob("*")):
            if p.is_file():
                zf.write(p, Path(OUT.name) / p.relative_to(OUT))
    print("zip", z, f"{z.stat().st_size / 1e6:.0f} MB")


if __name__ == "__main__":
    main()
