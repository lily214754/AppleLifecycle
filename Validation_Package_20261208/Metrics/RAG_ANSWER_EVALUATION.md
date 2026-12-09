# RAG answer evaluation requirements

Version: `2026-10-06`. Authority: 曹's October 6 instructions: the initial answer must
be complete in its core content, details may be obtained through follow-up questions,
and the cumulative answer is scored against gold within the previously declared scope.
This is the requirement for the newly requested source-based ext200 evaluation, not a
change to historical QA100 whole-KB coverage verdicts. Updating this requirement does not
implement or verify the live RAG or the scorer.

## 1. Source and scope before scoring

Build the bank from the user-designated original PDFs in
`/Users/choya/Desktop/eXtension Apples Community of Practice`. Preserve their hashes and
exact page/span provenance. Inspect all question-relevant text, tables and figures;
cropped text extraction or a correct source path is not proof of complete gold.
Gold is complete for the question and its scope, not a transcription of the whole PDF.

Inherit the source-admissibility rules in
[`spec/EVALUATION_SOURCE_SCOPE.md`](EVALUATION_SOURCE_SCOPE.md),
including the subject test, 2026-09-22c, 2026-09-24b, 2026-09-27 and its pooled NC-140
ruling, 2026-09-28 field-program amendment, and the active 2026-09-28-cider amendment.
The withdrawn 2026-09-28b is not authority. Their practical consequences are:

- Exclude non-apple content, document navigation, publishing/service logistics and
  institutional activities that are not apple-orchard knowledge or grower-action constraints.
- Exclude isolated historical loss/occurrence records and site-, planting- or year-bound
  trial results, including rankings, single NC-140 trials and pooled NC-140 findings.
- Exclude named field-program facts, demonstration records and breeding/release history.
- Exclude cider, juice and processing-use knowledge under the active scope rule; preserve
  fresh-apple knowledge whose wording merely mentions a processing-related term.
- Keep general apple traits, mechanisms, risks, thresholds and recommendations, with their
  actual conditions. A publication year, number or region alone does not justify exclusion.
  Split mixed claims: retain the general statement and exclude the case/provenance clause.

Apply exclusions symmetrically to gold and every candidate answer, whether a claim would
gain or lose credit. Record each excluded proposition, source/answer span, rule and reason.
Do not use keyword matching alone to decide admissibility. Exclusions change evaluation
scope, not KB storage or general retrieval rules.

## 2. Complete and frozen gold

For each question, account for all relevant source propositions with explicit inclusion,
exclusion or unresolved status. Required fields: question ID and wording, gold version,
atomic requirement ID and text, `core`/`detail`, source path/hash/page/exact passage,
conditions/units/comparison baseline, scope decision and reason. Record the rationale
for core/detail allocation. Question-level lists of paragraphs alone are insufficient.
An unresolved source ambiguity must be recorded and resolved before publishing a score.

- **Core:** all major aspects asked, essential conclusions and conditions necessary for a
  correct answer. Do not downgrade an essential condition or explicit sub-question to detail.
- **Detail:** supplementary quantities, examples, comparisons, mechanisms or procedural
  specifics which the question does not itself make essential. A number explicitly asked
  for can be core; a mechanism can be core. Type alone does not determine the role.

Freeze scope, requirements and roles before answering. Audit the entire bank, not only
low-scoring or missing propositions. Never derive gold from RAG outputs to raise scores.
The gold is evaluator-only: do not send it, its PDF text or expected values to the tested
answer system, ingestion pipeline or index. Honour the user's local-processing requirement;
this protocol grants no permission to send material to external providers.

## 3. Initial answer and detail-only follow-ups

The first answer must correctly cover every core requirement. Compute
`CoreCoverage_0 = correctly supported initial core requirements / required core requirements`.
`CorePass_0` is true only when all are supported without unresolved core contradictions.
Keep missing and incorrect core requirements visible. Later coverage cannot repair this
initial result; report it beside final ACC, never replace it with final ACC or silently
multiply it into the user's composite formula.

The current pilot budget is at most three targeted follow-ups per question, identical
across compared systems. Ask only for missing details; stop when those are complete or
the budget is exhausted. Do not target missing core for rescue. A follow-up can identify
a topic or comparison but cannot supply an expected value, ordering or answer. Record its
target detail IDs and actual wording. Because targets use gold, describe the experiment
as evaluator-directed follow-up, not autonomous discovery of missing knowledge.

Record actual answers in order, including refusals, failures and fallbacks. Do not replace
them with an ideal answer, corrected summary or best turn. Semantically equivalent repeated
claims receive no extra credit. Earlier false claims remain recorded and penalized even
when later corrected; identify the correction as such.

## 4. Final scoring within scope

Let A be the semantic union of retained atomic claims in the initial and follow-up answers,
and G the complete, retained core-plus-detail gold requirements. Preserve the mapping to
original turns. Apply the same atomic granularity and equivalence rules across systems.

- TP: distinct candidate atomic claims supported by the scoped reference evidence.
- FP: distinct in-scope candidate claims contradicted by, or unsupported after review of,
  that evidence. An absent gold sentence alone is not a finding of falsehood or hallucination.
- FN: required gold propositions not correctly supplied by the cumulative candidate answer.
- Excluded or irrelevant-to-question content: outside this scope score, neither TP, FP nor
  FN. An optional broader hallucination audit is separate and clearly named.

Keep explicit candidate-to-gold alignments and separate gold-coverage counts; do not assume
TP + FN equals the gold count when candidate and reference segmentation differ. Do not
credit a subject mention as the proposition, or award duplicate credit for paraphrases.

If an in-scope candidate exposes a gold omission, check the original designated source.
Record `REFERENCE_DEFECT`, repair the bank under a new version, and rejudge every affected
saved answer/system uniformly. Until resolved, no definitive score for that affected item.
Do not silently append a convenient fact mid-run, automatically mark it FP, or assert it
is false because the reference source is silent. Unresolved external-source claims remain
reference-support limitations, not established factual errors.

```
FC_i  = 2 TP_i / (2 TP_i + FP_i + FN_i)
SS_i  = cosine(e(A_i), e(G_i))
ACC_i = 0.7 FC_i + 0.3 SS_i
```

For SS, use the local `all-MiniLM-L6-v2` encoder on both scope-filtered, semantically
deduplicated texts, retaining wording and qualifiers rather than inventing a summary.
Preserve filtered texts and alignments. Do not allow default model truncation to silently
discard late follow-up details. Freeze and record tokenizer/model revision, segmentation,
pooling and order before scoring; if either text exceeds the token limit, use a declared
full-text chunking/pooling policy consistently for both systems and gold. A change of
embedding aggregation is a new scoring version, not an unexplained comparison with v1 SS.

A zero denominator is N/A, never perfect accuracy. An item with no in-scope core is a bank
design defect to resolve before freezing; do not silently drop it after seeing answers.
Report the actual evaluated N; a five-question pilot is not a 200-question headline.

## 5. Records and reproducibility

Per question report initial core supported/required and pass, cumulative detail
supported/required, TP/FP/FN, FC/SS/ACC, follow-up count and total measured RAG latency.
Archive each query, retrieved fragment/claim IDs and text, context actually sent to the
writer, prompts, responses, fallback/error status and per-step timing. Freeze bank, scope,
protocol, KB/index/vector caches, runtime configuration and verifier prompt/settings;
declare any mutation or unavailable setting. Judge semantic propositions; scripts validate
and calculate. Same author/judge is not independent review, and unavailable model settings
must not be invented. Keep provider/verifier failures distinct from knowledge gaps.

Scope corrections, reference corrections, recovered held evidence, retrieval/writer changes
and new KB content are separate explanations of score changes. Whole-KB searches or
gold-guided evidence injection can diagnose a miss but cannot replace the actual scored
RAG answers. Do not tune on gold while calling the run an untouched evaluation.

## 6. Migration from the October 2 pilot

The frozen `analysis/ext200_rag_pilot_20261002/pilot_protocol.json` v1.1 remains the record
of the original experiment. Its absent-from-gold FP convention and unfiltered/truncated
SS are superseded for future runs by this requirement. Preserve old gold, answers, judgments
and scores. The confirmed omissions are recorded in
`analysis/ext200_rag_pilot_20261002/gold_completeness_audit_20261006/CORRECTION.txt`.
No v2 completeness or score is implied by this document. Complete the scope/gold audit,
freeze a new bank and scorer configuration, then rejudge the unchanged archived answers
into a new output directory before attributing any difference to RAG quality.


## Storage and cleanup amendment · 2026-10-08

Authority: 曹「按照你说的做 结束后要清理」. Use one read-only frozen vector baseline and an independent per-call delta, never retained full copies per question/turn. A call's additions must not affect another call's initial vector availability. After completion or failure, preserve lossless compressed delta, answer/retrieval records and hashes; delete working SQLite/WAL/SHM. Do not delete active attempts. Preserve original frozen manifests; record storage-only changes with explicit versioned amendments and logical-equivalence verification. A process killed without cleanup can leave a small overlay for subsequent locked recovery, not a new full baseline copy. Implementation and replay: `evaluation/README.md`.


## Condition-relaxed coverage and the web supplement · 2026-10-28 (rule v3c, Lane W)

Authority: 曹 2026-10-28 「我们的给出的都是 manual 或者有来源的 证据条件不一样但是达到了也算的 缺本地的我希望 rag 加联网的
然后可以 supplementary 给出 但注意标出来是单独 search 了」, with three choices made explicitly that day: change
the rule and rejudge every saved answer under it; search allowlisted sites only; report two numbers.

- **Rule v3c (a new scoring version, not an edit of v3).** A gold requirement is covered when the answer
  reaches its proposition — same conclusion, direction, value or ranking, at its wording strength — through
  an authoritative source whose conditions (region, cultivar, rootstock, stage, study) differ from the
  designated source. A candidate claim must still be faithful to its OWN support (no dropped condition,
  no strengthened wording). A different value, rating or ranking does not cover. Every saved answer of the
  compared systems is rejudged under v3c into a new output directory; v3 judgments stay as they were.
  Brief: `analysis/eapple_prior_lane_20261028/judge_v3c/BRIEF.md`.
- **Lane W (web supplement).** The §2 sentence "this protocol grants no permission to send material to
  external providers" is lifted for this lane only: the question and the system's own KB answer (never
  gold, never the source PDF) are sent to a web search. Results are restricted to `crawl_ok` hosts of
  `spec/crawl_allowlist.json`, the eApple hosts are blocked, every quote is re-fetched and verified on its
  page, and nothing fetched is stored in the KB. The supplement is a separately headed section of the
  answer. Implementation `apple_kb_structured_rag/rag/web_supplement.py`.
- **Reporting.** KB-only ACC (the answer without the supplement, i.e. the unchanged KB answer) is the
  headline; KB+web ACC is a companion and is never quoted alone. Because an allowlisted host may republish
  a designated source, the evaluator runs a leak audit after the run (`leak_audit_web.py`: a shared run of
  >= 12 consecutive words with the designated source text) and quotes KB+web both with and without leaked
  questions.
