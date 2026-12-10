# Metrics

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
- A system's score is the mean over all 236 questions.
- **Core coverage** = core claims covered / 674 (all core claims).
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
