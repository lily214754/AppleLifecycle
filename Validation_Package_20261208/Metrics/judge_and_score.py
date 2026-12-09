"""Writer-swap arms (analysis/kb_writer_swap_20261130: ds_kb = deepseek-v4-pro, gpt_kb = gpt-5-mini, both writing from
AppleMind's exact frozen writer prompt + KB evidence) under judge_v2 L1/L2/L3 — a copy of
analysis/deepseek_judge_v2_20261125/judge_d2.py with the arm list, paths, seed and agent prefix changed. 曹 2026-11-30.

REUSED UNCHANGED: BRIEF.md (sha256 checked), packet shape, gold v2 + designated source + L2 evidence (the SAME AppleMind
writer evidence every arm's L2 got), `validate()` (imported), the scoring formulas.
Agent grouping: each agent gets 6 questions x BOTH new arms (12 packets, shuffled), so ds_kb vs gpt_kb is judged by the
same agent per question; their Δ against the four earlier arms crosses judges (caveat, as before).

    python3 judge_k2.py emit | ingest | progress | check <ids> ;  <torch python> judge_k2.py score
"""
import hashlib, json, random, statistics, sys
from datetime import datetime, timezone
from pathlib import Path

P = Path(__file__).resolve().parent
ROOT = P.parents[1]
AG2 = ROOT / "analysis/agrigpt_judge_v2_20261109"
SW = ROOT / "analysis/kb_writer_swap_20261130"
D2 = ROOT / "analysis/deepseek_judge_v2_20261125"
G2 = ROOT / "analysis/gpt5mini_judge_v2_20261124"
sys.path.insert(0, str(AG2))
import judge_ag2 as A                                                  # noqa: E402  validate(), answer_dir(), J2
J2 = A.J2
assert hashlib.sha256((P / "BRIEF.md").read_bytes()).hexdigest() == hashlib.sha256((AG2 / "BRIEF.md").read_bytes()).hexdigest()

PK, KEY, JUDGMENTS = P / "packets", P / "_key.json", P / "judgments.json"
ARMS_NEW, LAYERS, PER_AGENT = ("ds_kb", "gpt_kb"), ("L1", "L2"), 12
ARM = "ds_kb"   # only used as a name in score(); see ARMS_NEW
SALT = (P / "_salt.txt").read_text().strip()


def answer_dir(qid, arm):
    return SW / "calls" / qid / arm / "initial" if arm in ARMS_NEW else A.answer_dir(qid, arm)


def emit():
    PK.mkdir(exist_ok=True)
    qids = sorted(json.loads((AG2 / "judgments.json").read_text())["L1"])
    assert len(qids) == 239 and all((answer_dir(q, a) / "answer.json").exists() for q in qids for a in ARMS_NEW), \
        "answers incomplete"
    key, by_layer = {}, {l: {} for l in LAYERS}
    for qid in qids:
        g, src = J2.GOLD[qid], J2.source_text(qid)
        ev = J2.evidence(A.answer_dir(qid, "v3p2"))           # the SAME AppleMind writer evidence every arm's L2 got
        for arm in ARMS_NEW:
            for layer in LAYERS:
                blind = "b" + hashlib.sha256(f"{qid}|{arm}|{layer}|{SALT}".encode()).hexdigest()[:10]
                pk = {"blind_id": blind, "original_question": g["question"],
                      "gold_atoms": [{"id": a["id"], "role": a["role"], "text": a["text"]} for a in g["atoms"]],
                      "designated_source_text": src,
                      "answer": json.loads((answer_dir(qid, arm) / "answer.json").read_text())["answer"],
                      "evidence": ev if layer == "L2" else []}
                (PK / f"{blind}.json").write_text(json.dumps(pk, ensure_ascii=False, indent=1))
                key[blind] = {"qid": qid, "arm": arm, "layer": layer}
                by_layer[layer].setdefault(qid, []).append(blind)
    KEY.write_text(json.dumps(key, indent=1))
    rng, agents = random.Random(20261130), []
    per_q = PER_AGENT // len(ARMS_NEW)
    for layer in LAYERS:
        qs = sorted(by_layer[layer]); rng.shuffle(qs)
        for i in range(0, len(qs), per_q):
            ids = [b for q in qs[i:i + per_q] for b in by_layer[layer][q]]
            rng.shuffle(ids)
            agents.append({"agent": f"{layer}_k{i // per_q:02d}", "packets": ids})
    (P / "agents.json").write_text(json.dumps(agents, indent=1))
    print("emitted", len(key), "packets for", len(agents), "agents")


def ingest(quiet=False):
    key = json.loads(KEY.read_text())
    out, rejected = {}, {}
    for blind, ka in sorted(key.items()):
        op = PK / f"{blind}.out.json"
        if not op.exists():
            continue
        pk = json.loads((PK / f"{blind}.json").read_text())
        try:
            o = json.loads(op.read_text())
        except json.JSONDecodeError as e:
            rejected[blind] = [f"unreadable: {str(e)[:80]}"]; continue
        bad, cov, cc = A.validate(pk, o)
        if bad:
            rejected[blind] = bad[:6]; continue
        out.setdefault(ka["layer"], {}).setdefault(ka["qid"], {})[ka["arm"]] = {
            "claims": o.get("claims", []), "covered_gold": sorted(cov), "core_contradiction": cc,
            "contradicted_core": o.get("contradicted_core") or [], "blind_id": blind,
            "judge": "Claude subagent (BRIEF.md = judge_v2/BRIEF.md), blind to system; parent-validated",
            "ingested_utc": datetime.now(timezone.utc).isoformat()}
    JUDGMENTS.write_text(json.dumps(out, ensure_ascii=False, indent=1))
    (P / "rejected.json").write_text(json.dumps(rejected, indent=1))
    if not quiet:
        for b, why in rejected.items():
            print("REJECTED", b, key[b], why)
    return key, out, rejected


def progress():
    key, out, rej = ingest(quiet=True)
    w = sum((PK / f"{b}.out.json").exists() for b in key)
    ok = sum(len(v) for l in out.values() for v in l.values())
    print(f"written {w}/{len(key)} ({100*w/len(key):.1f}%) · validated {ok}/{len(key)} ({100*ok/len(key):.1f}%) · rejected {len(rej)}")


def check(blinds):
    for b in blinds:
        op = PK / f"{b}.out.json"
        if not op.exists():
            print(b, "MISSING"); continue
        try:
            o = json.loads(op.read_text())
        except json.JSONDecodeError as e:
            print(b, "UNREADABLE", str(e)[:80]); continue
        bad, _, _ = A.validate(json.loads((PK / f"{b}.json").read_text()), o)
        print(b, "OK" if not bad else bad)


def score():
    """judge_ag2.score's formulas, four arms. deepseek judgments from here (judgments_L3.json if built), gpt from
    gpt5mini_judge_v2_20261124/judgments_L3.json, agri/v3p2 from agrigpt_judge_v2_20261109/judgments_L3.json (read only)."""
    import os
    os.environ.update(HF_HUB_OFFLINE="1", TRANSFORMERS_OFFLINE="1", TOKENIZERS_PARALLELISM="false")
    from sentence_transformers import SentenceTransformer
    import numpy as np, torch, re
    model = SentenceTransformer("sentence-transformers/all-MiniLM-L6-v2", local_files_only=True, device="cpu"); model.eval()

    def full_vector(text):
        ids = model.tokenizer(text, add_special_tokens=False, truncation=False)["input_ids"]
        size = model.max_seq_length - model.tokenizer.num_special_tokens_to_add(pair=False)
        if not ids:
            return None
        vecs, w = [], []
        for i in range(0, len(ids), size):
            ch = ids[i:i + size]
            t = torch.tensor([[model.tokenizer.cls_token_id] + ch + [model.tokenizer.sep_token_id]])
            with torch.no_grad():
                v = model({"input_ids": t, "attention_mask": torch.ones_like(t), "token_type_ids": torch.zeros_like(t)})["sentence_embedding"][0].cpu().numpy()
            vecs.append(v / np.linalg.norm(v)); w.append(len(ch))
        v = np.average(vecs, axis=0, weights=w); return v / np.linalg.norm(v)

    def clean(s):
        return re.sub(r"(?:\[|【)(?:clm_|frag_|reg_|strategy_|residue_)[^\]】]+(?:\]|】)", "", s).strip()

    mine = json.loads(((P / "judgments_L3.json") if (P / "judgments_L3.json").exists() else JUDGMENTS).read_text())
    old = json.loads((AG2 / "judgments_L3.json").read_text())
    gj = json.loads((G2 / "judgments_L3.json").read_text())
    dj = json.loads((D2 / "judgments_L3.json").read_text())
    cj = json.loads((ROOT / "analysis/claudecb_judge_v2_20261130/judgments_L3.json").read_text())   # claude_cb (other session's
    # judge_c2 round; its L3 web review finished here 2026-12-01, PROVISIONAL while UNCHECKED rows remain)
    jd = {l: {q: {**old.get(l, {}).get(q, {}), **gj.get(l, {}).get(q, {}), **dj.get(l, {}).get(q, {}),
                  **cj.get(l, {}).get(q, {}), **mine.get(l, {}).get(q, {})}
              for q in set(old.get(l, {})) | set(gj.get(l, {})) | set(dj.get(l, {})) | set(cj.get(l, {})) | set(mine.get(l, {}))}
          for l in ("L1", "L2", "L3")}
    rows = []
    for layer, qs in jd.items():
        for qid, arms in sorted(qs.items()):
            g = J2.GOLD[qid]
            gold = {a["id"]: a for a in g["atoms"]}
            core = {k for k, a in gold.items() if a["role"] == "core"}
            gv = full_vector(g["gold_answer"])
            for arm, ann in arms.items():
                claims = {}
                for c in ann["claims"]:
                    if c["verdict"] != "EXCLUDED":
                        claims.setdefault(c["key"], c)
                covered = set(ann["covered_gold"]) & set(gold)
                snippets = list(dict.fromkeys(clean(" ".join(c.get("scoring_spans", [c["quote"]]))) for c in claims.values()))
                cv = full_vector("\n".join(snippets))
                ss = float(cv @ gv) if cv is not None else 0.
                tp = sum(c["verdict"] == "TP" for c in claims.values()); fp = sum(c["verdict"] == "FP" for c in claims.values())
                fn = len(set(gold) - covered); fc = 2 * tp / (2 * tp + fp + fn) if (2 * tp + fp + fn) else 0.
                rows.append({"layer": layer, "qid": qid, "arm": arm, "TP": tp, "FP": fp, "FN": fn, "FC": fc, "SS": ss,
                             "ACC": .7 * fc + .3 * ss, "core_required": len(core), "core_covered": len(core & covered),
                             "core_pass": core <= covered and not ann["core_contradiction"],
                             "core_contradiction": ann["core_contradiction"],
                             "gold_required": len(gold), "gold_covered": len(covered)})

    def agg(rs):
        return {"N": len(rs), "core_passes": sum(r["core_pass"] for r in rs),
                "core_contradictions": sum(r["core_contradiction"] for r in rs),
                "gold_atoms": f'{sum(r["gold_covered"] for r in rs)}/{sum(r["gold_required"] for r in rs)}',
                **{k: round(statistics.mean(r[k] for r in rs), 4) for k in ("ACC", "FC", "SS")},
                **{"sum_" + k: sum(r[k] for r in rs) for k in ("TP", "FP", "FN")}} if rs else {"N": 0}

    by = {(r["layer"], r["qid"], r["arm"]): r for r in rows}
    ALL = ("ds_kb", "gpt_kb", "deepseek", "gpt", "claude_cb", "agri", "v3p2")
    res = {"gold": "gold v2 (proposed)", "brief": "judge_v2/BRIEF.md",
           "caveat": "ds_kb+gpt_kb judged together (same agent per question); deepseek and gpt each judged alone; "
                     "agri/v3p2 judged together in the 2026-11-09 round", "layers": {}}
    PAIRS = (("v3p2", "claude_cb"), ("ds_kb", "deepseek"), ("gpt_kb", "gpt"), ("v3p2", "ds_kb"), ("v3p2", "gpt_kb"), ("ds_kb", "gpt_kb"),
             ("ds_kb", "agri"), ("gpt_kb", "agri"))
    for layer in ("L1", "L2", "L3"):
        qs = sorted(q for q in jd[layer] if set(ALL) <= set(jd[layer][q]))
        if not qs:
            continue
        L = {arm: agg([by[(layer, q, arm)] for q in qs]) for arm in ALL}
        for a, b in PAIRS:
            d = [by[(layer, q, a)]["ACC"] - by[(layer, q, b)]["ACC"] for q in qs]
            L[f"paired_ACC_{a}_minus_{b}"] = {"mean": round(statistics.mean(d), 4),
                                              "se": round(statistics.stdev(d) / len(d) ** .5, 4),
                                              "a_better": sum(x > 0 for x in d), "b_better": sum(x < 0 for x in d)}
        res["layers"][layer] = L
    res["built_utc"] = datetime.now(timezone.utc).isoformat()
    (P / "scores.json").write_text(json.dumps({**res, "rows": rows}, ensure_ascii=False, indent=1))
    print(json.dumps(res, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    if sys.argv[1] == "check":
        check(sys.argv[2:]); sys.exit(0)
    {"emit": emit, "ingest": lambda: ingest() and None, "progress": progress, "score": score}[sys.argv[1]]()
