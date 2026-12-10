# Evaluation rules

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
