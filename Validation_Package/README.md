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

- `eApples benchmark questions.csv`: 239 questions from 232 eApples web pages (a few pages have more than one
  question). For each: the page it was written from (`eapples_page_url`), the reference answer, and
  `source_passages`, the original page text the reference answer is based on.
  - The reference answers were written from the page, not copied from it. They are what the systems were
    scored against, so they are kept exactly as used.
  - `source_passages` is the page text, unchanged. It was taken from a saved copy of each page, so some
    passages keep text-extraction glitches: letter pairs like "fi" shown as another character
    (`speciCc` = specific), bullet marks (►), or a figure caption inside a sentence.
- `ground-truth claims.csv`: the reference answers split into 1,357 single-fact claims (684 core, 673 detail).
  Core claims are the ones a correct answer must contain; detail claims are extra.

## Results/

`<system>.csv` has one row per question. `all systems.csv` has all 1,673 rows. Columns:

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

Notes:

- Each system was run once.
- Some pairs of systems were scored by different judge runs (see `judgment_round` in `results summary.json`).
- AgriGPT answers were collected through its public ChatGPT page.
