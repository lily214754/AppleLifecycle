# Baselines and Comparison Setup: what each system was sent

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
