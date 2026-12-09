# Baselines and Comparison Setup — prompts exactly as sent

One folder per system, named as in the results table. `prompts/<qid>.txt` is the text that system's model received for
that question; `request_records/<qid>.json` is that call's own request record, copied unchanged; `run.py` is the script
that made the calls (none for AgriGPT, which was queried through ChatGPT). Nothing here was written or edited for the
package.

| system | prompt sent (count over 239 questions) |
|---|---|
| AgriGPT | 239 × question typed into AgriGPT (ChatGPT custom GPT) |
| GPT-5-mini | 239 × question only |
| GPT-5-mini + Lifecycle KB | 142 × full (variant not recorded; before the --lean switch); 97 × full |
| DeepSeek-V4-Pro | 239 × question only |
| DeepSeek-V4-Pro + Lifecycle KB | 57 × full (variant not recorded; before the --lean switch); 182 × lean_evidence |
| Claude Opus 5.5 | 239 × question only |
| Claude Opus 5.5 + Lifecycle KB | 239 × full |

- **GPT-5-mini, DeepSeek-V4-Pro, Claude Opus 5.5 (without KB)**: the question only — no system prompt, no instruction,
  no evidence (checked: prompt == question for every question).
- **AgriGPT**: the question typed into the AgriGPT custom GPT on ChatGPT (its own instructions are not public); the share
  link is in each request record and in `Results/AgriGPT.csv`.
- **… + Lifecycle KB**: one user message with the answer instructions, `QUESTION: …` and the retrieved KB evidence
  (`EVIDENCE: […]`); the same retrieved evidence for all three LLMs. For DeepSeek-V4-Pro + Lifecycle KB, 182 questions
  were sent the *lean_evidence* form (each evidence item reduced to id, sentence and source title/kind/tier/year by
  `run.py`'s `lean_prompt()`, used to cut cost); every other KB prompt is the full form. Each file's length equals the
  `prompt_chars` recorded by the run.
