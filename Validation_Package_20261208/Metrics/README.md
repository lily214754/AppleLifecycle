# Metrics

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
