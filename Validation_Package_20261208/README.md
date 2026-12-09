# Validation package — apple lifecycle KB

Built 2026-12-08 12:12 by `build_package.py`. Folders follow the parts of the paper's Validation section; system files follow the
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
`claims.jsonl.gz` (288,175 TOKM claims) · `fragments.jsonl.gz` (178,628 evidence fragments) · `sources.csv`
(3,264 source files) · schemas · `KB_STATS.json`. Exported from index `agent-schema-20261026-110703.sqlite` (built 2026-10-26T00:10:13+00:00); private
pilot-farm records excluded.

## Baselines and Comparison Setup/
See its README: what each system was sent, verified against the run records.

## Dataset/
- `eApples benchmark questions.csv` — 239 questions with their eApples source page and reference answer.
- `ground-truth claims.csv` — the reference answers decomposed into 1357 atomic claims: 684 core, 673 detail.
- `eApples source pages/<qid>.txt` — the page text each reference answer came from.

## Results/
`<system>.csv` (one row per question) and `all systems.csv` (1673 rows). Columns:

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

| Method | FC | SS | ACC | Core coverage | Complete core answers | Core-contradicted answers |
|---|---|---|---|---|---|---|
| AgriGPT | 0.833 | 0.709 | 0.796 | 56.1% | 81 | 18 |
| GPT-5-mini | 0.595 | 0.647 | 0.611 | 51.3% | 69 | 32 |
| GPT-5-mini + Lifecycle KB | 0.847 | 0.709 | 0.806 | 62.1% | 98 | 4 |
| DeepSeek-V4-Pro | 0.640 | 0.682 | 0.652 | 56.0% | 77 | 25 |
| DeepSeek-V4-Pro + Lifecycle KB | 0.869 | 0.704 | 0.820 | 62.0% | 104 | 9 |
| Claude Opus 5.5 | 0.692 | 0.671 | 0.686 | 68.3% | 119 | 22 |
| Claude Opus 5.5 + Lifecycle KB | 0.904 | 0.722 | 0.850 | 65.5% | 110 | 7 |

| Δ with Lifecycle KB (same LLM) | ΔFC | ΔSS | ΔACC | Δcore coverage | Δcomplete | Δcontradicted | paired ΔACC (se) | questions better / worse |
|---|---|---|---|---|---|---|---|---|
| GPT-5-mini + Lifecycle KB − GPT-5-mini | +0.252 | +0.062 | +0.195 | +10.8% | +29 | -28 (-87.5%) | +0.195 (0.014) | 209 / 30 |
| DeepSeek-V4-Pro + Lifecycle KB − DeepSeek-V4-Pro | +0.230 | +0.021 | +0.167 | +6.0% | +27 | -16 (-64.0%) | +0.167 (0.011) | 222 / 17 |
| Claude Opus 5.5 + Lifecycle KB − Claude Opus 5.5 | +0.212 | +0.051 | +0.164 | -2.8% | -9 | -15 (-68.2%) | +0.164 (0.009) | 230 / 9 |

Caveats: one run per system; for some system pairs the judges differ (`judgment_round` in `results summary.json`);
AgriGPT answers were captured through its public ChatGPT interface.
