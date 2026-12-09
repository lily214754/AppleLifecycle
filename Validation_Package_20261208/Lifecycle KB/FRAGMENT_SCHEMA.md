# Knowledge fragment schema

曹 (Entry 016): decompose each paper into standalone knowledge fragments, tagged by
lifecycle stage and content dimension, placed into chapters — **mainly the paper's
results and findings** — and *every fragment carries time, traceable for both newly
added and already-added knowledge.*

A **fragment** is a **verbatim excerpt** of the paper — the meaningful passage that
states one finding, **in the paper's own words**. We *select*, we do not *rewrite*.

曹 (Entry 018): 我想要的就是他的原文,只是你提取出來有意義的部分之後再加入 chapter folder.
> The text must be the ORIGINAL text. Extract the meaningful part; do not paraphrase.

This is deliberate and it removes the biggest risk in the pipeline. A rewritten
sentence can misrepresent the source — a wrong number, a reversed comparison, a
"significant" where the paper said "no effect". A verbatim excerpt cannot: it *is* the
source. The context a rewrite would have injected (cultivar, region, year) lives in the
metadata fields instead, so the excerpt stays original while the record stays findable.

---

## Extracting a fragment means fragment **+ claim** (曹, 2026-07-24)

> 「拿/抽 fragment」= fragment **+ 它的四facet structured CLAIM 提取**。只有 `evidence_bundle` 不算完整。
> 今後任何「抽 fragment」都連帶跑 `claim_extract`;**fragment 沒有對應 claim = 未完成。**
> (`docs/PROCESS_LOG_V2.md` entry `2026-07-24-114247`)

A stored fragment is **half** an extraction. The other half is its four-facet structured **claim**
— *time · observation · measurement · management* (**TOKM**) — specified in `spec/CLAIM_SCHEMA.md`,
contracted by `spec/prompts/extract_claim.md`, stored by `tools/claim_extract.py` into
`corpus/claims/`. The claim is a normalized **view** keyed by `fragment_id`; the fragment stays the
unit of record. Nothing here is rewritten — the claim's numbers must appear verbatim in the
fragment's evidence, which `claim_extract` enforces mechanically.

**Why the fragment alone is not enough.** Fragment dedup is `sha1(source_id + normalized_text)` —
per-source exact text — so *the same fact stated by two papers is stored twice and the store cannot
see it*. The claim's source-independent key is what makes two statements of one fact comparable.
A fragment with no claim is knowledge the KB holds but cannot compare, and therefore cannot
de-duplicate, corroborate, or contradict.

**How this is enforced, since a rule that is only written down rots.**
- `lib/fragment.py:add()` returns `claim: PENDING` on **every** successful store. It is said once,
  centrally, so every worker — present and future — surfaces it without editing its call site
  (the `lib/reject_log.py` pattern), and no worker can bypass it.
- `lib/claim_debt.py` computes the debt: fragments `read_all()` can see, minus fragments a claim is
  keyed to. **No ledger records it** — `reject_log` states the rule this obeys (*"The accepted
  candidates ARE the store; no third ledger duplicates it"*), and a second copy of the store is a
  thing that can silently drift from the store.
- `tools/claim_coverage.py` is the standing detector → `reports/CLAIM_COVERAGE.md` / `reports/claim_coverage.json`.
  **Report-only** — a detector never fixes. `--next N --domain D` emits the next unclaimed
  fragments as `extract_claim` payloads (text **plus** `evidence_bundle` and `structured_context`,
  because since the headless refactor the numbers often sit in the bundle, not the atomic text).

The backlog is a **backlog, not a regression**: the claim layer was built on 2026-07-24, long after
most fragments were extracted. Do not read its coverage figure as the KB getting worse. No count is
typed here — run the tool.

---

## The record

```json
{
  "fragment_id": "sha1(source_id + normalized_text)[:16]",
  "text": "VERBATIM excerpt from the paper — the meaningful result passage, unmodified.",
  "verbatim_evidence": "Same span, or a slightly wider quote showing the surrounding sentence.",

  "stage_codes": ["OAR55", "OAR70-00"],        // from spec/STAGE_SPEC.md; [] allowed
  "stage_reasoning": "why these codes, or why none",

  "dimensions": ["timing", "measurement"],      // >=1 of the 11 below
  "domain": "crop-load-thinning-and-pgr",       // one of the 28 大類

  "context": {
    // ── plant material ──
    "cultivar": ["Gala"],                        // [] if not cultivar-specific
    "rootstock": ["M.9"],                        // [] if not rootstock-specific
    "cultivar_rootstock": ["Gala/M.9"],          // the COMBINATION, when the finding is specific to the pairing
    "tree_age": "10th year",                     // verbatim/normalized; null if not stated
    // ── stage (alongside stage_codes above) ──
    "orchard_development_stage": "mature",       // ODG hint: young/non-bearing | mature | declining; null if none
    "source_stage_wording": "21 days after full bloom",  // the paper's OWN phrase for the stage, VERBATIM. It is the evidence for stage_codes.
    // ── location ──
    "location": "Batlow",                        // site/orchard name; null if none
    "region": "AU-NSW",                          // null if not region-specific
    "country": "AU",                             // null if not stated
    // ── environment ──
    "climate_weather": "1200 chill hours; spring frost event",  // null if none
    "soil_type": "red gradational loam",         // null if none
    // ── orchard & production system ──
    "production_system": "conventional",         // organic | conventional | IFP | biodynamic; null if none
                                                 // ★ SCOPE v8 (2026-09-04) makes this LOAD-BEARING: organic is IN
                                                 // scope and is carried HERE rather than by a second denominator.
                                                 // null means "the source did not say" — it is NOT a claim of
                                                 // conventional, and the system is never inferred from a tool
                                                 // (kaolin/sulphur/spinosad/MD are organic-legal IPM tools).
    "training_system": "tall spindle",           // null if none
    "planting_density": "3000 trees/ha",         // null if none
    "row_spacing": "3.5 m",                      // null if none
    "tree_spacing": "1.0 m",                     // null if none
    "irrigation_system": "drip",                 // drip | micro-sprinkler | overhead | none; null if not stated
    "crop_load": "5 fruit/cm2 TCSA",             // "heavy"/"thinned"/a number; null if none
    // ── treatment ──
    "target_agent": ["bitter pit"],              // the pest/disease/disorder the finding is ABOUT; [] if none
    "product": "ReTain",                         // trade name; null if none
    "active_ingredient": "aminoethoxyvinylglycine", // null if none
    "application_method": "foliar spray"         // foliar | trunk paint | soil | dip; null if none
  },

  "temporal": {
    "as_of_year": 2019,          // when this knowledge was ESTABLISHED = the source's PUBLICATION year
    "experiment_year": 2016,     // when the TRIAL actually ran — may predate publication; null if not stated
    "as_of_date": null,          // finer if the source gives it
    "source_recency_facet": "management",   // which half-life applies (SOURCE_TRUST)
    "extracted_at": "2026-07-13T...Z",      // when WE added it
    "extraction_session": "016"
  },

  "source_id": "…",              // registry/sources.jsonl or papers ledger key
  "source_title": "…",
  "source_kind": "paper|pdf|html|dataset",      // SOURCE rails. `chapter` is DOWNSTREAM, not a
                                                //   source (2026-07-24 redesign); legacy chapter-kind
                                                //   fragments remain from the old rail. See §"rails".
  "trust_facet_score": 0.41,     // score for this fragment's primary facet

  "is_result": true,             // RETIRED as a gate (曹 2026-07-21) — now just the `result` role

  // ── decision-link evidence (曹 2026-07-21, extraction re-founding) ──
  "evidence_role": ["model","threshold"],  // definition|method|model|threshold|result|protocol|
                                            //   mechanism|context|exception|table|figure|regulatory
  "decision_links_supported": ["model","threshold"],  // stage|data|model|threshold|rationale|context|facets
  "source_locator": {            // where in the source — for recovery + continuation
    "page": 8, "section": "Methods", "char_start": 33021, "char_end": 33480,
    "table_id": null, "figure_id": null
  },
  "verbatim_spans": [],          // (legacy flat multi-span; superseded by evidence_bundle below)

  // ── headless-fragment triage (曹 2026-07-23/24) — keep `text` SHORT and ATOMIC; push the context
  //    that makes it self-contained SIDEWAYS into these fields, never by widening text into a blob ──
  "evidence_bundle": [           // role-tagged VERBATIM spans that back + resolve the atomic claim
    {"role": "claim", "text": "…"},                       // roles: claim|antecedent|
    {"role": "treatment_definition", "text": "IR1 = drip irrigation at 100% ETc"}, // treatment_definition|
    {"role": "table_header", "text": "Cultivar | Fire blight | Apple scab"}        // comparator_definition|
  ],                             //   table_header|legend|condition|stage_context|result|evidence_note
  "structured_context": {"IR1": "drip irrigation at 100% ETc"},  // parsed code/pronoun → its definition
  // Every pronoun / treatment-code / comparator in `text` MUST resolve in evidence_bundle or
  // structured_context; the numbers in `text` must appear in the bundle. Otherwise the validator
  // raises a DEFERRING code and add() HOLDS the fragment in registry/deferred_fragments.jsonl (out
  // of the card pool) for tools/repair_fragments.py to restructure — recoverable, never dropped.

  "kind": "prose",               // prose|table|figure|equation|regulatory|slide|context
  "validation_status": "accepted", // accepted|warning|deferred|rejected (stamped by lib/fragment.add;
                                 //   a DEFERRING-code candidate becomes 'deferred' → repair queue, not stored)
  "warning_codes": [],           // ANTECEDENT_MISSING·TREATMENT_CODE_UNRESOLVED·TABLE_HEADER_MISSING·
                                 //   FIGURE_CONTEXT_MISSING (= DEFERRING_CODES, held for repair) ·
                                 //   COMPARATOR_MISSING·TOO_BROAD·TABLE_FIGURE_REFERENCE·TOO_SHORT (kept)
  "extraction_pass": "general",  // general|model_threshold|table_figure|exception|recovery|visual
  "worker": "…", "prompt_version": "…", "validator_version": "validate-v5",

  "placed_in": "corpus/03_chapters/<category>/<subtopic>/…"
}
```

## The acceptance test — decision-link evidence, not "interesting result" (曹 2026-07-21)

The old gate was `is_result: true` — keep a finding, drop background/method/definition. That
**systematically lost** named models, equations, thresholds, measurement protocols, calibration
rules, model inputs/outputs, cultivar/region applicability, and exceptions — because those are
written in Methods or a definition, not in Results (measured: 319 of 357 model-naming papers
yielded 0 fragments). The gate is retired. The new question `lib/fragment.py:evaluate()` asks is:

> **Does this verbatim source span support at least one declared decision-chain link** —
> stage, data, model, threshold, rationale, context, or a required facet — *wherever it sits*
> (Introduction, Methods, a definition, an equation, a table, a figure caption, a footnote)?

`evidence_role` records WHAT the span is; `decision_links_supported` records which ruler link it
can close. They are a **recall aid + audit only** — the deterministic gate in
`tools/decision_coverage.py` still re-derives link satisfaction from the text and trusts no LLM
label (rule 7). `is_result` survives only as the `result` role.

**Hard-reject vs warning (`evaluate()` returns both).** HARD (unusable/untrustworthy):
non-verbatim text (`PARAPHRASED`), an invented/edited number (`INVENTED_NUMBER`), no
`verbatim_evidence`/`source_id`, no/unknown dimension, missing/out-of-range time, and gene-level
content with no orchard-actionable subject (`BELOW_SCOPE_FLOOR`). WARNING (recorded, KEPT, never a
silent drop): a table/figure reference (`TABLE_FIGURE_REFERENCE`), a dangling opener
(`NOT_SELF_CONTAINED`), a gene word with an orchard subject (`GENE_TERM_PRESENT`, rule 8), a short
excerpt (`TOO_SHORT`), a span with no declared role (`NO_EVIDENCE_ROLE`). Every candidate that does
not enter the store is logged by `lib/reject_log.py` to `registry/rejected_fragments.jsonl` (or the
deferred ledger) — the silent loss the old pipeline hid is now on the record.

---

## Context is condition-metadata — NOT graph entities

曹 (2026-07-14): 這些 Context 通常是條件或 metadata，不應全部當成獨立穩定圖實體。
注意我們現在只是要片段，不是說直接抽取結構的知識。

Every field in `context` (and `temporal.experiment_year`) is a **condition qualifying the
verbatim excerpt** — *under what cultivar / rootstock / system / year / target this finding
holds*. It is stored so the fragment stays findable and comparable, exactly as
cultivar/region already were.

Two rules keep this from over-reaching:

1. **These are metadata on a fragment, not nodes in a knowledge graph.** We do NOT create a
   `Rootstock(M.9)` entity, an `IrrigationSystem(drip)` entity, or edges between them. A
   value like `"drip"` is a *label on this excerpt*, nothing more. Normalisation across
   fragments (deciding two "drip" mentions are the same system) is a later, separate
   concern — not this step's job.
2. **We are extracting fragments, not structured knowledge.** The `text` is still a
   verbatim excerpt; the metadata is filled **only from what the paper states**, verbatim
   or lightly normalised (units, ISO region codes). If the paper does not give a field,
   it is `null` / `[]` — never inferred, never guessed. An empty field is knowledge too.

So the expansion adds *descriptive columns*, not a schema of entities and relations. The
graph/entity layer, if it ever comes, reads these columns; it is not built here.

## The three hard requirements

### 1. A meaningful, self-contained *excerpt* — selected, not rewritten
The `text` is the paper's own words. Meaningfulness comes from **choosing the right
span** plus the **metadata**, not from rewriting:

- **Select a complete result span.** Pick the sentence(s) that state the finding
  *including its subject*. If the result sentence opens with "It reduced…", widen the
  selection backward to include the sentence naming what "it" is. You may join two
  adjacent sentences with " … " — but every word between the quotes is the paper's.
- **Do not paraphrase, summarise, round, or translate.** Copy exactly, including the
  paper's units and numbers. If a number is in the excerpt it is because the paper
  wrote it there.
- **A span that only makes sense with a table/figure open is a poor selection** — pick a
  sentence that states the result in words, or extend the excerpt to the sentence that
  reports the value. (This is a warning, not a hard reject: sometimes the table caption
  itself is the verbatim result.)
- **Context that the excerpt lacks goes in the metadata, verbatim from the paper:**
  `context.cultivar`, `context.region`, `temporal.as_of_year`, `source_title`. So an
  excerpt "dwarf trees produced the highest yield" is stored with `cultivar:["Delicious"]`,
  `region:"US-KS"`, `as_of_year:1982` — the reader gets the frame without us altering a word.

The chapter view renders the excerpt as a quote, followed by its context line. The
excerpt is the paper; the context line is ours.

### 2. Every fragment carries time — and stays traceable
This is the distinctive requirement. Two clocks, never conflated:

- **`as_of_year`** — when the knowledge was *established*. It is the **source's
  publication year**. A 1968 scald finding is `as_of: 1968` even though we add it today.
  This is what lets the KB answer "what did we know as of 2010?" and what feeds the
  recency half-lives in `spec/SOURCE_TRUST.md` (a 1995 spray rate is old; a 1995
  morphology description is not).
- **`extracted_at`** — when *we* added it to the KB. Appended, never overwritten.

Both newly added and already-added fragments must resolve `as_of_year`. For papers it
is the publication year; for existing chapters it is backfilled from
`registry/sources.jsonl`'s `publication_year` (null + flag where the source is undated —
we do not invent a date).

### 3. Self-contained on the CROP — apple/pear names the readable unit (曹 2026-07-24)
Requirement #1 says "including its subject" and lets region/cultivar fall to metadata. That is not enough
for the ONE subject the whole KB silently drops: **the crop.** Because everything here is apple, "apple"
is the word extraction keeps omitting as obvious — and a fragment that never says it is meaningless the
moment it leaves this shard. *"Magnesium deficiency is corrected with a 2 kg/100 L Epsom-salts foliar
spray"* reads as generic horticulture; it could be grapes.

**The readable unit is `text` PLUS every `evidence_bundle` span, together. That unit MUST name the crop
(apple / pear) at least once**, and the region where it is not the KB default (AU) or where region
changes the claim. Satisfy it EITHER by selecting a `text` span that names the crop, OR by adding a
**verbatim** span with role **`condition`** (a valid `BUNDLE_ROLE`) carrying the crop/region exactly as
printed in the source — its title, a heading, a framing sentence. Never invent the crop: like every
bundle span it is copied, not written. `context.cultivar` / `context.region` metadata STILL carries the
machine-readable frame (requirement #1) — this rule is *additional*: the crop must be legible to a **human
reading the fragment alone**, not only to a query filter.

> **Widened by 曹 2026-09-23** (「yes all can do」, answering "can a page that says *all fruit trees / orchards*
> count as naming apple?"): orchard / tree-fruit wording — *fruit tree(s)*, *all fruit trees*, *tree fruit*,
> *orchard(s)*, *pome* — now names the crop for this KB, **provided the readable unit names no other crop**
> (`lib/crop.other_crop`), because then a reader cannot tell which fruit is meant. The span is still copied
> verbatim, never invented. Enforced in `tools/crop_selfcontainment_audit.py:names_crop_generic`, reported
> separately so the fragments that pass only on this ruling stay countable. The earlier line — "NOT
> 'tree'/'orchard'/'fruit' alone" — is what this ruling replaced; Peters_2015-type pages that name no crop and
> no orchard are still an honest zero.

This is a **general pipeline rule** — it binds every rail (paper · pdf · html) and every extractor
(`extract_claim`, `extract_image`, `extract_figure`). Enforced report-only by
`tools/crop_selfcontainment_audit.py` (run each cycle; a detector never fixes — rule of leak_audit).

### Ingest-grounded context fields (曹 2026-07-24, from the Mupambi review)

These `context.*` fields are **free-form** (the validator gates only dimensions/numeric/temporal/evidence,
so they pass through untouched) and are populated / validated by `lib/extract_grounding.py` at ingest —
built INTO extraction (`store_source_extraction.py`, `store_image_asset.py`), not patched after:

- **`context.cultivar[]`** — every cultivar NAMED in text/evidence is auto-filled from the canonical
  vocabulary (`lib/apple_cultivars.py`). A cultivar in the prose but absent from this list breaks the
  cultivar × domain coverage cube, so grounding fills it (honest — the name is literally present).
- **`stage_codes` + `stage_reasoning` + `context.timing`** — the LLM infers a code by FOLLOWING the
  STAGE_SPEC protocol (rule 7, changed 2026-07-24); `validate_stage()` drops any code with no
  establishing trigger in the evidence. A DAFB / degree-day / fruit-diameter anchor is NOT a stage — it
  is captured in `context.timing = {anchor_type, value, cultivar}` with `stage_codes: []`.
- **`context.source_region` vs `context.applicability_region`** — `source_region` is where the study/
  source is; `applicability_region` is where the fact applies ("general" for a cited/borrowed threshold,
  else the source region). `context.region` is kept = source_region for ruler back-compat.
- **`context.claim_origin` (`primary_result` | `secondary_citation`) + `context.cited_source`** — a fact
  the paper CITES from other literature is `secondary_citation`, NOT the paper's own result; a RAG answer
  must never attribute a borrowed threshold to the quoting paper. Grounding FLAGS (never rewrites) a
  primary-tagged claim whose evidence carries a citation.
- **`context.quality_defect` + `context.stress_type`** — an abiotic disorder (sunburn, bitter pit,
  watercore, russet…) is a fresh-market grading defect, tagged here (dimension stays `observation_trait`,
  NOT `pest_disease_stress`) so the taxonomy is honest without a `lib/fragment.py` change.

Grounding also runs two **report-only** guardrails (a detector never fixes): a salient-term fidelity flag
(a management word like "overhead" in `text` but absent from the evidence — an invented method) and a
merged-treatment flag (one management claim naming ≥2 timing windows). Stage grounding has its own
standing audit, `tools/stage_grounding_audit.py`.

**Rule:** a fragment with no resolvable `as_of_year` is stored with
`as_of_year: null` and `temporal_flag: "undated_source"`. It is not dropped, but it is
marked, because knowing a claim's age is unknown is itself knowledge.

---

## The 11 content dimensions (at least one required)

A fragment is tagged with every dimension it genuinely carries. These refine the 4D
model (`spec/STAGE_SPEC.md`): they say *what kind of knowledge* the fragment is.

| # | Dimension | Covers | 4D root |
|---|---|---|---|
| 1 | `phenology_timing` | phenology/lifecycle/bloom/bud/fruit-dev/maturity/dormancy/harvest & storage timing | Timing |
| 2 | `plant_material` | cultivar, variety, scion, rootstock, interstem, pollinizer, nursery tree, strain, sport, clone, breeding parent/progeny | Context |
| 3 | `plant_part` | tree, bud, flower, fruit, fruitlet, leaf, shoot, spur, canopy, trunk, root, root zone, tree row, block | Observation |
| 4 | `observation_trait` | fruit-quality traits, growth/bearing habit, storage behaviour, resistance/susceptibility, symptoms, injuries, disorders, stress responses | Observation |
| 5 | `measurement_metric` | DAFB, chilling req, degree-days, firmness, SSC, starch index, fruit diameter, crop load, yield, soil moisture, leaf wetness, temp, light, water status, pest/disease pressure, storage conditions | Measurement |
| 6 | `management_action` | pruning, training, thinning, irrigation, fertigation, nutrition, spraying, chemical/biological control, floor/weed management, harvest, picking, storage, monitoring, decision support | Management |
| 7 | `decision_condition` | picked too early, delayed/early harvest, over-maturity, storage delay, poor storage, high disease/pest pressure, wet weather, frost risk | Management |
| 8 | `system_infrastructure` | planting/training/canopy/irrigation/storage systems, netting, hail/shade/frost protection, windbreak, reflective mulch, bagging | Management |
| 9 | `pest_disease_stress` | scab, fire blight, mildew, codling moth, apple maggot, mite, aphid, bitter pit, water-core, scald, sunburn, frost/drought/heat/hail damage | Observation |
| 10 | `environment_context` | region, country, climate, weather events, soil, water, light, production system | Context |
| 11 | `method_model_data` | sensors, traps, weather stations, disease/pest/phenology models, maturity indices, sampling/monitoring methods, decision-support tools | Measurement |

---

## `is_result` — the focus 曹 named

The extraction targets **the paper's results and findings**, not its introduction or
literature review. `is_result: true` means the fragment states an outcome the study
*found* — a measured effect, a threshold, a response, a comparison outcome — not
background ("apple is an important crop") and not method-only ("firmness was measured
with a penetrometer") unless the method itself is the contribution.

Background and pure-method sentences are dropped. A fragment that is only "X was
studied" with no outcome is not a result.

**Null results count.** "Rootstock had no effect on 'Gala' fruit size" and "1-MCP did
not reduce decay losses" are genuine findings — the study looked and found no effect,
which is knowledge a grower can act on (don't spend on it). `is_result: true`. The test
is whether the study *reached* a conclusion, not whether the effect was positive.

## `kind` — two kinds are exempt from the `is_result` gate

Most fragments are prose findings (`is_result: true`). Two `kind` values carry knowledge that is
not a study *finding* and so are admitted without `is_result`:

- **`kind: "table"`** — reference DATA (cultivar chill/harvest windows, spray rates, PHI/REI,
  nutrient ranges, degree-day thresholds). Its value is the datum. The verbatim guarantee becomes
  NUMERIC: every number in `text` must appear verbatim in `verbatim_evidence`.
- **`kind: "prohibition"`** (Entry 246) — a VERBATIM statement that an action **must not** be taken on
  a given cultivar / rootstock / context, and what it costs if it is. `FACT_SCHEMA.md` §6.1 calls this
  the "cheapest high-value change in the set" and requires `tools/decision_coverage.py` to check it
  **before** reporting SATISFIED, *"or it can bless an action that ruins the crop."*
  **It cannot be found by regex, and that was measured, not assumed** (Entry 246): a keyword sweep
  (`do not use` / `should not be used` / `phytotoxic` / `not recommended` / …) returns **80** fragments
  of which **5** name a cultivar and **~3** are real — and it **misses the flagship**, which is in the
  corpus verbatim:
  > *"NAA is not successful in thinning **Fuji**, as this often results in **pygmy apples**."*
  > *"NAD **should not be used on Delicious** because this can result in **pygmy fruit**."*

  The first is invisible to every prohibition keyword because its phrasing is *"is not successful in"*.
  Widening the net to the HARM instead (`pygmy|phytotoxic|russet|weak graft union|…` + a negation)
  returns **82** and is almost all noise — research results about sunburn and russet, not prohibitions.
  **Prohibition is a semantic category, not a lexical one**, which is exactly why it belongs here, in
  the LLM-extracted layer behind a mechanical gate, and not in a detector.

  Fields, on top of the ordinary fragment record: `prohibited` (the action/product — e.g. `NAA`),
  `prohibited_on` (`{cultivar[], rootstock[], context}`), `harm` (the stated consequence — `pygmy fruit`),
  `strength` (`must_not` | `not_recommended` | `caution`). The verbatim guarantee is unchanged: `text` is
  the source's own sentence, and `prohibited` / `harm` must both appear in it. `is_result` is **not**
  required — a prohibition is a rule, not a finding — which is the same exemption `kind:"table"` and
  `kind:"context"` already carry.

- **`kind: "context"`** (曹, Entry 228) — a VERBATIM **region / practice / rationale / condition
  STATEMENT** that is load-bearing but not a finding: *"In the Goulburn Valley, harvest is early
  autumn"*, a management practice, a mechanism/rationale, a condition. The retired sentence-level
  `facts.jsonl` carried these; dropping them made many decisions `REGION-INVALID`. A `kind:"context"`
  fragment still passes the **full prose discipline** — dangling-opener guard, non-standalone guard,
  4-word-shingle verbatim containment, ≥1 dimension, `source_id`, temporal — so it is verbatim and
  tagged, NOT a re-admission of noise. Only the "must be a finding" gate is lifted. Use it for
  region-specific statements, practices, rationale, and conditions — **never** for pure background
  ("apple is an important crop") or off-topic content.

---

## Placement into chapters

Each fragment is filed into `corpus/03_chapters/<category>/<subtopic>/` by its `domain`,
under a stage-prefixed fragment file. The fragment store
(`corpus/fragments/fragments.jsonl`) is the source of truth; chapter files are a
generated, browsable view keyed by stage, so a grower reading the "flowering (OAR50–59)"
material sees every fragment tagged there regardless of which paper it came from.

---

## The rails

**Correction, 2026-07-24 — `chapter` is no longer a source rail; it is DOWNSTREAM.** The rail
redesign made the source rails `paper` · `pdf` · `html` · `dataset` (The Seed). A **chapter** is now
a *derived* document — the domain×stage index `tools/build_chapter_index.py` writes to
`corpus/chapter_index/<domain>.md`, generated AFTER fragments+claims exist — **not** a thing extraction
reads. The old `corpus/02_markdown/chapters/` source tree was bulk-deprecated, and
`tools/store_source_extraction.py` no longer accepts `chapter` as a `--source-kind` (it used to
default to it and silently mislabelled a source's fragments). Legacy `source_kind:"chapter"` fragments
remain from the old rail and are still read; nothing new mints them. The measured table below is the
*earlier* (2026-07-17) correction and is kept as the record — do not read it as the current rail set.

### The four rails (correction, 2026-07-17) — historical

This file declared `"source_kind": "paper|chapter|xml"` until 2026-07-17. Measured against
the store on that date:

| declared | actual |
|---|---:|
| `xml` | **0** — declared, never written |
| `paper` | 7,848 |
| `chapter` | 5,711 |
| `dataset` | **790** — written since `pipeline/ingest_the_seed.py`, never declared |
| `pdf` | **7** — never declared |

So the schema forbade the rail that supplies **every NDG code in the KB** (The Seed, Entry
251) and reserved a name nothing uses. The 790 dataset fragments were not violating a rule;
the rule had not been updated when the rail was built. Corrected above.

**`dataset` rail — the open question stands.** `PROCESS_LOG_V2` §8.2: The Seed's `text` is a
template rendering of a database `description` column, not any author's prose, which is in
tension with this file's founding rule (曹, Entry 018: 我想要的就是他的原文). It is not
circular — `verbatim_evidence` carries the `reference_id` — but `spec/REGISTRATION_SCHEMA.md`
ruled that a same-shaped problem gets its own store. **待曹判.** The originals its citations
name are now being fetched for 原文對照 (`tools/ingest_seed_refs.py`), which is what makes
that judgement answerable rather than theoretical.

## Sibling stores, one denominator

A fragment is not the only evidence the ruler counts. Two sibling stores hold records that
are **not** an author's prose and must not be forced into fragment shape:

| store | schema | answers |
|---|---|---|
| `corpus/registrations/` | `spec/REGISTRATION_SCHEMA.md` | APVMA — what is **legal** |
| `corpus/strategies/` | `spec/STRATEGY_SCHEMA.md` | CropLife AU — what is **sustainable** |

`tools/decision_coverage.py` reads all three. A card reaches the authority, region and agent
gates like any fact, but answers a `data_to_collect` item only where that item opts in via
`evidence_kinds` — see the reasoning in `decision_coverage.py` (28 false APVMA matches
across 22 decisions).


### Application method wording (2026-09-30 canonical review D15)

Fragment `application_method` preserves the source's free-text wording. It is not the claim's closed
operation application_method vocabulary. Claim writers resolve that classification independently and
retain more specific source wording rather than forcing a fragment phrase into a device class.


### Raster-only printed labels (2026-10-06)

For document figure records checked by `tools/verify_verbatim.py` and
`tools/store_doc_figure_batch.py`, `source_locator.printed_labels` is an optional
array of `{text, role, region_id, bbox_pt, rotation_deg?, line_height_pt?}`.
`bbox_pt` uses raw-PDF page points. Roles and validation are owned by
`lib/raster_labels.py`; `source_locator.raw_pdf_sha256` binds the raw bytes.
The caller supplies the source markdown/batch stem; a record cannot select a
different source. An empty/malformed array, missing OCR engine, changed PDF,
foreign region or unverified label blocks this path. Records without the key
retain the existing markdown check.

OCR confirms printed text, not whether it supports the stated relationship.
A reviewer must check chart semantics and governing context before storage.
Each claim retains its own evidence; another claim's values do not support it.
Do not turn axis positions into numerical dates or values: `tick_bounds` is
refused, and axis-only labels cannot justify a claimed numerical observation.
Qualitative bar order/overlap may be recorded after visual review, scoped to
the chart's stated location and conditions. Keep unresolved numerical readings
in review notes. Mixed-domain figure records must be partitioned and passed
to the source store with an explicit domain; batch ingest still has a
whole-source classification fallback. No schema release or historical data
migration is implied by this optional locator validation.
