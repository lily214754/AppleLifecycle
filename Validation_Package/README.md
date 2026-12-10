# Validation package: Apple Lifecycle KB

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

- `claims.jsonl.gz`: 288,175 claims
- `fragments.jsonl.gz`: 178,628 evidence fragments (the source passages the claims come from)
- `sources.csv`: 3,264 source files
- the schemas, and `KB_STATS.json` with the counts

Private farm records are not included.

## Baselines and Comparison Setup/

What each system was sent for each question. See its README.

## Dataset/

- `eApples benchmark questions.csv`: 236 questions, each with its eApples source page and reference answer.
- `ground-truth claims.csv`: the reference answers split into 1,332 single-fact claims (674 core, 658 detail).
  Core claims are the ones a correct answer must contain; detail claims are extra.
- `eApples source pages/<qid>.txt`: the text of the page each reference answer came from.

## Results/

`<system>.csv` has one row per question. `all systems.csv` has all 1,652 rows. Columns:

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

| Method | FC | SS | ACC | Core coverage | Complete core answers | Core-contradicted answers |
|---|---|---|---|---|---|---|
| AgriGPT | 0.834 | 0.708 | 0.796 | 56.5% | 80 | 17 |
| GPT-5-mini | 0.595 | 0.644 | 0.610 | 51.5% | 68 | 31 |
| GPT-5-mini + Lifecycle KB | 0.848 | 0.707 | 0.805 | 62.2% | 97 | 4 |
| DeepSeek-V4-Pro | 0.641 | 0.680 | 0.653 | 56.2% | 76 | 24 |
| DeepSeek-V4-Pro + Lifecycle KB | 0.870 | 0.702 | 0.820 | 62.2% | 103 | 9 |
| Claude Opus 5.5 | 0.695 | 0.670 | 0.687 | 68.7% | 118 | 21 |
| Claude Opus 5.5 + Lifecycle KB | 0.905 | 0.721 | 0.850 | 65.9% | 109 | 7 |

| Δ with Lifecycle KB (same LLM) | ΔFC | ΔSS | ΔACC | Δcore coverage | Δcomplete | Δcontradicted | paired ΔACC (se) | questions better / worse |
|---|---|---|---|---|---|---|---|---|
| GPT-5-mini + Lifecycle KB − GPT-5-mini | +0.252 | +0.063 | +0.196 | +10.7% | +29 | -27 (-87.1%) | +0.196 (0.015) | 206 / 30 |
| DeepSeek-V4-Pro + Lifecycle KB − DeepSeek-V4-Pro | +0.230 | +0.022 | +0.167 | +5.9% | +27 | -15 (-62.5%) | +0.167 (0.011) | 220 / 16 |
| Claude Opus 5.5 + Lifecycle KB − Claude Opus 5.5 | +0.211 | +0.051 | +0.163 | -2.8% | -9 | -14 (-66.7%) | +0.163 (0.009) | 227 / 9 |

Notes:

- Each system was run once.
- Some pairs of systems were scored by different judge runs (see `judgment_round` in `results summary.json`).
- AgriGPT answers were collected through its public ChatGPT page.
- Three cider-apple questions (e201, e210, e235) were removed, because cider apples are outside the
  scope of the knowledge base. All numbers above are for the remaining 236 questions.
