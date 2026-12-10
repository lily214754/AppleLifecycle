"""Validation package for the paper's \\section{Validation}. Folders are named after the parts of that
section; files after the rows of its Table tab:results. READ-ONLY over the existing runs: nothing is re-run, re-judged
or re-embedded, and every figure is recomputed from per-question rows and ASSERTED equal to the paper before zipping.

  python3 build_package.py   (run from its folder under analysis/ in the KB repository)   -> Validation_Package/ + .zip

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
from pathlib import Path

P = Path(__file__).resolve().parent
ROOT = P.parents[1]
A = ROOT / "analysis"
OUT = P / "Validation_Package"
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
def page_url(q):
    """The eApples web page a question was written from: the link in its saved copy whose address matches the
    page title (the saved copies also link to other pages, authors and share buttons)."""
    import difflib, re, unicodedata                                     # noqa: PLC0415
    from urllib.parse import parse_qs, urlparse                         # noqa: PLC0415
    import fitz                                                          # noqa: PLC0415  PyMuPDF
    src = BANK[q]["source"]
    slug = lambda t: re.sub(r"[^a-z0-9]+", "-", unicodedata.normalize("NFKD", t).encode("ascii", "ignore").decode()
                            .lower().replace("&", "").replace("'", "").replace("\u2019", "")).strip("-")
    cands = []
    for page in fitz.open(src["source_path"]):
        for link in page.get_links():
            u = link.get("uri") or ""
            for v in [u] + [x for k in ("u", "url") for x in parse_qs(urlparse(u).query).get(k, [])]:
                path = urlparse(v).path.strip("/")
                if "apples.extension.org" in urlparse(v).netloc and path and "/" not in path \
                        and not path.startswith(("author", "category", "tag", "wp-")):
                    cands.append(v.split("#")[0].split("?")[0])
    want = slug(src["filename"][:-4])
    return max(dict.fromkeys(cands),
               key=lambda u: difflib.SequenceMatcher(None, want, urlparse(u).path.strip("/")).ratio())


BANK = {q["qid"]: q for f in ("question200.json", "question_ext48_20261027.json")
        for q in json.loads((ROOT / "evaluation/eapple_pdf/bank" / f).read_text())}


def source_passages(q, g):
    """The PDF text the reference answer was written from, copied unchanged from the question bank: the question's
    source passages (e001-e200), or the source quote of each kept ground-truth claim (e201 onwards)."""
    b = BANK[q]
    if b.get("source_passages"):
        return [p["text"] for p in b["source_passages"]]
    keep = {a["id"] for a in g["atoms"]}
    out = []
    for a in b["gold_atoms"]:
        if a["id"] in keep and a.get("source_quote") and a["source_quote"] not in out:
            out.append(a["source_quote"])
    return out


def dataset(qids, gold):
    qrows, arows = [], []
    for q in qids:
        g = gold[q]
        name = page_url(q)
        core = [a for a in g["atoms"] if a["role"] == "core"]
        qrows.append([q, g["question"], name, g["gold_answer"], "\n\n".join(source_passages(q, g)), len(g["atoms"]),
                      len(core)])
        arows += [[q, a["id"], a["role"], a["text"]] for a in g["atoms"]]
    write_csv(D_DATA / "eApples benchmark questions.csv",
              ["qid", "question", "eapples_page_url", "reference_answer", "source_passages", "n_ground_truth_claims",
               "n_core"], qrows)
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
    # rows: per-system counts are in `report`; the README text below matches them.
    (D_SETUP / "README.md").write_text("""# Baselines and Comparison Setup: what each system was sent

There is one folder per system, named as in the results table. Each folder has:

- `prompts/<qid>.txt`: the exact text the model received for that question
- `request_records/<qid>.json`: the record of that call, copied as is
- `run.py`: the script that made the calls (AgriGPT has none; it was asked through ChatGPT)

Nothing in these folders was written or edited for the package.

| System | Prompt sent (239 questions) |
|---|---|
| AgriGPT | 239 × the question, typed into AgriGPT (a ChatGPT custom GPT) |
| GPT-5-mini | 239 × the question only |
| GPT-5-mini + Lifecycle KB | 239 × full prompt (142 of these calls did not record the prompt form) |
| DeepSeek-V4-Pro | 239 × the question only |
| DeepSeek-V4-Pro + Lifecycle KB | 57 × full prompt (form not recorded); 182 × short prompt |
| Claude Opus 5.5 | 239 × the question only |
| Claude Opus 5.5 + Lifecycle KB | 239 × full prompt |

- **Without the KB** (GPT-5-mini, DeepSeek-V4-Pro, Claude Opus 5.5): the question only. No system prompt,
  no instructions, no evidence. Every prompt was checked to equal the question.
- **AgriGPT**: the question typed into the AgriGPT custom GPT on ChatGPT. Its own instructions are not
  public. The share link is in each request record and in `Results/AgriGPT.csv`.
- **With the KB** (+ Lifecycle KB): one message with the answer instructions, `QUESTION: …` and the
  evidence found in the KB (`EVIDENCE: […]`). All three models got the same evidence for each question.
  - *Full prompt*: each evidence item with all its fields.
  - *Short prompt* (182 DeepSeek questions, to cut cost): each evidence item cut down to its id, sentence,
    and source title, kind, tier and year, by `lean_prompt()` in `run.py`.
  - Calls that did not record the form were made before the short prompt existed, so they are full.
  - Each prompt file's length matches the `prompt_chars` the run recorded.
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


BRIEF_TIDY = {
    "JUDGE_BRIEF.md": [('# Lane A A/B judge brief — one first answer per packet, v3 rule (2026-10-28)', "# Judge brief: one answer per packet"),
                       (' Make each quote a whole clause that names its subject where the answer does — do not cut the\n   subject off (added 2026-10-28 after e016/e022: SS embeds the quotes, so a subject-less quote lowers\n   SS with the answer unchanged; e016/e022 were judged before this line, both arms alike).',
                        ' Make each quote a whole clause that names its subject where the answer does — do not cut the\n   subject off (SS embeds the quotes, so a quote without its subject lowers SS).')],
    "WEB_REVIEW_BRIEF.md": [('# Web review brief — authoritative-source support for remaining unsupported claims (2026-11-04)\n\nOwner (曹, 2026-11-04): 「允许你用网络review 进一步检查」. Two earlier steps left these claims unsupported: the first-pass\njudge (one designated source) and the evidence review (the KB evidence retrieved for the question). You now check each\nclaim against the open web. The claims come from answers to apple-orchard questions; you are not told who wrote them.\n\n',
                             '# Web review brief: checking unsupported claims against authoritative sources\n\nThese claims were left unsupported by two earlier steps: the first judge (one source page) and the\nevidence review (the KB evidence found for the question). You now check each claim on the open web.\nThe claims come from answers to apple-orchard questions; you are not told who wrote them.\n\n')],
}

METRICS_README = """# Metrics

Each answer is split into single-fact claims and compared with the ground-truth claims for its question.

- **TP**: an answer claim backed by the source page or by an authoritative source
- **FP**: an answer claim that is unsupported or contradicted
- **FN**: a ground-truth claim the answer leaves out

For each question i (answer ŷ_i, reference answer y_i):

```
FC_i  = 2·TP_i / (2·TP_i + FP_i + FN_i)
SS_i  = cos(e(ŷ_i), e(y_i))
ACC_i = 0.7·FC_i + 0.3·SS_i
```

- `e` is the sentence-transformers model all-MiniLM-L6-v2, applied to the answer's scored claims and to the
  reference answer.
- A system's score is the mean over all 239 questions.
- **Core coverage** = core claims covered / 684 (all core claims).
- **Complete core answer** = every core claim covered and none contradicted.
- **Core-contradicted answer** = the answer contradicts at least one core claim.

## How answers were judged

1. Claude judges label every answer claim TP, FP or EXCLUDED (off-topic or out of scope), using the
   ground-truth claims and the source page (`JUDGE_BRIEF.md`). Judges do not know which system wrote
   the answer.
2. Claims still unsupported after step 1 are checked against authoritative web sources
   (`WEB_REVIEW_BRIEF.md`). The reported scores include this step.

Every judge run used the same two briefs. In the copies here only the title lines and dated notes were
tidied. One rule in `JUDGE_BRIEF.md` (a quote must keep its subject) was added after questions e016 and
e022 had been judged; both systems in each compared pair were judged the same way.

## Files

- `JUDGE_BRIEF.md`: instructions for the judges
- `WEB_REVIEW_BRIEF.md`: instructions for the web check
- `RAG_ANSWER_EVALUATION.md`: the full evaluation rules
- `judge_and_score.py`: the scoring code
"""

RULES = """# Evaluation rules

The rules used to build the benchmark and score answers. The formulas are in `README.md`; the
instructions the judges followed are in `JUDGE_BRIEF.md` and `WEB_REVIEW_BRIEF.md`.

## 1. Source and scope

Questions and reference answers come from the original eXtension Apples Community of Practice pages.
Each reference answer keeps its source page and the exact passage it came from. All relevant text,
tables and figures on the page were checked, not only the extracted text.

Some content is out of scope. It is left out of the reference answers, and the same content in a system's
answer is marked EXCLUDED, so it counts neither for nor against the system:

- content that is not about apples, page navigation, publishing details, and institution history
- one-off records tied to a place, planting or year, such as single trial results, rankings and NC-140
  trial findings
- named field programmes, demonstrations, and breeding or release history
- cider, juice and processing uses (fresh-apple facts that only mention processing are kept)

General apple traits, mechanisms, risks, thresholds and recommendations are kept, with their conditions.
A year, number or region alone is not a reason to exclude something. A mixed claim is split: the general
part is kept and the case-specific part is excluded.

The same scope rules apply to the reference answers and to every system's answer. Each exclusion is
recorded with its text, rule and reason. Scope is decided by reading, not by keyword matching.

## 2. Reference answers (ground truth)

Each reference answer is split into single-fact claims. Each claim has an id, its text, its role (core or
detail), its source passage, and its conditions (units, cultivar, stage, comparison).

- **Core**: what the question asks for, the main conclusions, and conditions without which the answer
  would be wrong. An explicit sub-question is always core.
- **Detail**: extra numbers, examples, comparisons, mechanisms or steps the question does not require.
  A number the question asks for, or a mechanism, can still be core.

The reference answers were fixed before scoring and were never built from system answers. The systems
never saw them or their source pages. If an answer shows that a reference answer missed something on its
source page, the reference answer is corrected and every system is judged again on the new version.

## 3. Scoring

- **TP**: an answer claim that is supported, with its conditions and wording strength, by the source page
  or by an authoritative source.
- **FP**: an in-scope claim that is unsupported or contradicted. A claim is not marked false just because
  the reference answer does not mention it; it is checked against other authoritative sources first.
- **FN**: a reference claim the answer does not correctly state.
- **EXCLUDED**: out-of-scope or off-topic content. Not counted.

Repeating the same fact in other words earns no extra credit. Mentioning a topic is not the same as
stating the fact.

SS uses the all-MiniLM-L6-v2 sentence encoder. A question with no core claims is a benchmark error and
is fixed before scoring, never dropped after seeing the answers.

## 4. Records

For every question the package keeps the prompt sent, the call record, the answer, every claim with its
verdict and support, and the TP, FP, FN, FC, SS and ACC scores. Claude judges decide what each claim
means; scripts check the judges' quotes and ids and compute the scores. A failed API call is recorded as
a failure, not as missing knowledge.
"""


# ---------------------------------------------------------------------------------------------- Metrics
def metrics():
    D_MET.mkdir(parents=True, exist_ok=True)
    briefs = {f: hashlib.sha256((A / ARMS[a][3] / f).read_bytes()).hexdigest()
              for a in ORDER for f in ("BRIEF.md", "web/WEB_REVIEW_BRIEF.md")}
    for f in ("BRIEF.md", "web/WEB_REVIEW_BRIEF.md"):
        assert len({hashlib.sha256((A / ARMS[a][3] / f).read_bytes()).hexdigest() for a in ORDER}) == 1, f
    # The briefs are copied as the judges received them, with only the title lines and dated notes tidied.
    for src, dst in (("BRIEF.md", "JUDGE_BRIEF.md"), ("web/WEB_REVIEW_BRIEF.md", "WEB_REVIEW_BRIEF.md")):
        t = (A / "agrigpt_judge_v2_20261109" / src).read_text()
        for old, new in BRIEF_TIDY[dst]:
            assert old in t, (dst, old[:40])
            t = t.replace(old, new)
        (D_MET / dst).write_text(t)
    shutil.copy(A / "kbswap_judge_v2_20261130/judge_k2.py", D_MET / "judge_and_score.py")
    (D_MET / "RAG_ANSWER_EVALUATION.md").write_text(RULES)
    (D_MET / "README.md").write_text(METRICS_README)


README = """# Validation package: Apple Lifecycle KB

This folder holds everything behind the Validation section of the paper: the questions, the reference
answers, what each system was sent, how answers were scored, and the results. Each folder matches a part
of that section, and each system file matches a row of the results table.

All numbers were recomputed from the per-question rows by `build_package.py`. The build stops if any
number differs from the paper.

```
Lifecycle KB/                     the knowledge base the "+ Lifecycle KB" systems searched
Baselines and Comparison Setup/   for each system: the exact prompt per question, the call records, the run script
Dataset/                          the eApples benchmark: questions, reference answers, ground-truth claims
Metrics/                          how FC, SS and ACC are scored, the judge instructions, the scoring code
Results/                          one CSV per system, all systems together, claim-level judgments, results table
```

## Lifecycle KB/

- `claims.jsonl.gz`: {claims_kb:,} claims
- `fragments.jsonl.gz`: {fragments:,} evidence fragments (the source passages the claims come from)
- `sources.csv`: {sources:,} source files
- the schemas, and `KB_STATS.json` with the counts

Private farm records are not included.

## Baselines and Comparison Setup/

What each system was sent for each question. See its README.

## Dataset/

- `eApples benchmark questions.csv`: {questions} questions from 232 eApples web pages (a few pages have more than one
  question). For each: the page it was written from (`eapples_page_url`), the reference answer, and
  `source_passages`, the original page text the reference answer is based on.
  - The reference answers were written from the page, not copied from it. They are what the systems were
    scored against, so they are kept exactly as used.
  - `source_passages` is the page text, unchanged. It was taken from a saved copy of each page, so some
    passages keep text-extraction glitches: letter pairs like "fi" shown as another character
    (`speciCc` = specific), bullet marks (►), or a figure caption inside a sentence.
- `ground-truth claims.csv`: the reference answers split into {claims:,} single-fact claims ({core} core, {detail} detail).
  Core claims are the ones a correct answer must contain; detail claims are extra.

## Results/

`<system>.csv` has one row per question. `all systems.csv` has all {rows:,} rows. Columns:

| Column | Meaning |
|---|---|
| system, model | the row in the results table, and the model that wrote the answer |
| qid, question, answer | the question and the full answer |
| core_ground_truth_claims, n_core | the core claims for this question (`id: text`, one per line) |
| n_core_covered, covered_core_claims, missing_core_claims | which core claims the answer has, and which it misses |
| complete_core_answer | yes = every core claim covered and none contradicted |
| core_contradicted, contradicted_core_claims | yes = the answer contradicts a core claim, and which ones |
| n_detail_covered, n_detail | detail claims covered / total |
| TP, FP, FN, FC, SS, ACC | the scores (see `Metrics/`) |
| agrigpt_share_link | AgriGPT only: the ChatGPT share link the answer was copied from |

Also in `Results/`:

- `judgments/<system> - judgments.jsonl`: every claim in every answer, with its verdict, quote, support and reason
- `results table.md`, `results summary.json`, `ACC per question.csv`

## Results

{table}

Notes:

- Each system was run once.
- Some pairs of systems were scored by different judge runs (see `judgment_round` in `results summary.json`).
- AgriGPT answers were collected through its public ChatGPT page.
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
        table="\n".join(table), claims_kb=st["claims"], fragments=st["fragments"], sources=st["sources"],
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
