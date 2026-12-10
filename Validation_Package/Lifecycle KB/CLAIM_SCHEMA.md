# Claim schema — the canonical four-facet structured record (for dedup)

**Current locked implementation:** `spec/schema/1.10.0/claim.schema.json` is the executable
field/type contract for NEW claims. `spec/SCHEMA_LOCK.md` defines release, review and legacy rules.
Existing semantic authorities below still own their concepts. Additional optional source-backed
detail structures are declared in `lib/schema_extensions.py` and frozen in that release.
`tools/schema_contract.py` prints the complete composed dictionary and audits old records read-only.
`context_ref` resolves to an immutable, source-backed `registry/claim_contexts.jsonl` record.
Historical claims without `schema_version` remain legacy records; no version is inferred on disk.

曹 (2026-07-24): the four facets (**time / observation / measurement / management**) must be extracted
*systematically* and *structured*, so the KB can tell whether new content duplicates what it already
holds. This file is the authored schema. A **claim** is a structured, normalized *view* of a fragment —
a derived record, not a replacement for the fragment. The fragment stays the unit of record (verbatim
evidence + provenance); the claim makes two facts **comparable**, which is the basis for dedup.

Today dedup is `sha1(source_id + text)` — per-source exact text — so the **same fact from two papers is
stored twice, invisibly**. A canonical, source-independent **claim key** fixes that. The prior
`structured` field (`tools/structured_extract.py`, 4,821 fragments) was a grab-bag of 30+ ad-hoc keys;
this schema supersedes it with a disciplined four-module form.

## Modules — `main_metadata_module`

Exactly one per claim, by the fact's primary meaning (曹's Module Selection Guidelines):

- **time** — biological/calendar timing that is not itself a grower operation ("Full bloom occurs in
  April"). *The timing of a human action is NOT `time`* — it goes in `management.applied_window`.
- **observation** — a trait, state, symptom, quality, response, susceptibility, resistance, disorder,
  disease/pest presence, or visible orchard condition ("Gala is susceptible to fire blight").
- **measurement** — a measured orchard/crop/pest/disease/climate/soil/water/maturity/storage/threshold
  variable **when no grower action is specified** ("Fruit firmness is 7 kg").
- **management** — a human action, recommendation, protocol, operation, monitoring, product use,
  restriction, product/catalog fact, or **decision rule** ("Apply NAA at 10 ppm"; "Store fruit at 0 °C").

`product_catalog` and `decision_rule` are NOT modules — they live inside `management_metadata`.
The hard calls: **product rate / dose / concentration / PHI / REI / withholding / max-applications /
label rate → `management`** (an intervention parameter), *never* `measurement`. A decision rule ("apply
when…", "monitor if…", "delay until…", "if X then Y") → a `management` record with `decision_rule_metadata`.

**There are still exactly four modules** (曹 2026-07-31). Two kinds of knowledge the KB was measured to
be missing are added as metadata blocks *inside* the existing modules, not as a fifth facet — a fifth
module would have to be admitted in nine code sites, two of them silent defaults
(`tools/cultivar_coverage.py`, `tools/region_coverage.py` both do `_MODULE_FACET.get(…, "observation")`,
so a new module would be scored as an observation for trust and usability without raising anything).

### `decision_rule_metadata` — the operator already had a name, and the store invented another

Added 2026-08-26 after `tools/claim_block_audit.py` measured the store, and **corrected the same day**
— the correction is the more useful half, so it is kept rather than tidied away.

**There is no `comparator` field. The operator is `threshold_direction`, and it has been CLOSED all
along**: `above` · `below` · `at_or_above` · `at_or_below` · `between` · `outside` · `equal` ·
`not_equal`. Measured over 10,237 stored rule blocks:

| | claims |
|---|---|
| carry `threshold_direction` — the field that exists | **0** |
| carry `comparator` — invented free text | **1,000** |
| carry both | 0 |

Every observed `comparator` value folds onto the closed set: `at least` / `at or above` / `>=` →
`at_or_above`; `at most` / `no more than` / `do not exceed` / `up to` / `<=` → `at_or_below`;
`greater than` / `>` → `above`; `less than` / `<` → `below`; `within` / `within band` /
`within range` / `between` → `between`; `equals` / `equal to` / `at` → `equal`. Only *about* /
*approximately* has no home, and it is a hedge on the VALUE, not a comparison — omit it.

**The defect is not the missing field. It is a closed set the extractor is never shown.** As free
text the operator reached **138 spellings in 1,000 uses**, including `recommended rate`,
`irrigate to` and `rated as`, which are not comparisons at all — while eight correct values sat in
`lib/claim_profile.CLOSED` and in no prompt the model reads. `lib/claim_profile.py` had already
recorded exactly this for a sibling field: *"a closed set enforced against a field no extractor is
told to fill can only ever delete."*

So the rules on this block are:

- **the operator is `threshold_direction`, spelled from the closed set**; if the source's relation is
  none of the eight, omit the field rather than picking the nearest — an approximated operator looks
  comparable and is not;
- **a band uses `threshold_min` + `threshold_max` with `threshold_direction: between`**, never one
  `threshold_value`;
- **the operator carries no commentary.** `"at or below, for 10% bud kill"` is
  `threshold_direction: at_or_below` plus `decision_basis: "for 10% bud kill"`;
- **a rule that names no decision is not a rule.** 2,325 blocks carry neither `trigger_metric` nor
  `decision_outcome` and merely restate their host claim's own value;
- **the host is `management_metadata`.** 931 rule blocks sit in `measurement_metadata`, where a label
  limit belongs in `constraint_metadata` and a measured constant belongs in no rule block at all;
- **a named model is not a rule field.** RIMpro, CougarBlight, Mills and Podem go in `model_ref`.

Folding the 1,000 stored `comparator` rows onto `threshold_direction` is a retro-fit of stored
claims. There is no supersede mechanism for claims, so it is its own session with a before/after —
the `cultivar_fold` pattern — and is not done here.

### `normative_metadata` — advice, inside `management`

A recommendation was already inside `management`'s own definition ("a human action, **recommendation**,
protocol…"), but nothing in the record said an instruction *was* one. Measured over the store:
**7,543 claims (16.8%) carry a should / must / recommend / never in their `verbatim_evidence`, and none
of them is marked as advice**; 1,281 are typed `measurement` or `observation`, so their key is built
from `(metric, value, unit)` or `(item, attribute, value)` and an instruction dedups against a measured
observation of the same number. `strength` reuses the vocabulary `kind: "prohibition"` already defined
at the fragment layer (FRAGMENT_SCHEMA, Entry 246) rather than forking a second deontic scale.

### `overview_metadata` — what a thing IS, inside `observation`

There was no facet for "definition + symptoms + causal agent + hosts", so definitional content was
force-fitted into `observation` as an attribute/value pair and the extractor improvised an
unnormalised `trait_family` folk-taxonomy — `disease identity`, `pathogen identity`,
`disease identification` are three spellings of one missing category, across just 279 claims.
`observed_item_type` (which already carries values like `disorder`) stays the subject axis; the
overview block is what makes **one** claim per disease/term carry the whole first paragraph an answer
needs, which is what 曹 asked for (「每个病害/名词一条『定义 + 症状 + 病原 + 寄主』的总论 claim」).

## Record

```yaml
claim_id:              # sha1(fragment_id + module + claim_key)[:16]
fragment_id:           # the fragment this claim is a view of
main_metadata_module:  time | observation | measurement | management
domain:                # lib/classify_domain (30-set), from the fragment
domains: []            # OPTIONAL additive leaf domains; never narrows the singular domain

context_entities:      # OPTIONAL typed entity refs. Do not hide named entities in condition prose.
  crop_ref:            # apple | pear, only if stated or supplied by the source frame
  cultivar_ref: []
  rootstock_ref: []
  scion_ref:
  interstem_ref:
  pollinizer_ref: []
  sport_or_strain_ref: []
  agent_ref: []        # pest/pathogen/beneficial agents
  material_ref: []     # non-chemical materials, infrastructure or equipment

time_metadata:         # ONLY when the main fact is timing and not a human action.
  timing_role:         # event_time | observation_time | measurement_time | response_time |
                       # risk_window | validity_window
  stage_codes: []      # OAR/ODG/NDG if a discrete phase is literally named
  calendar_phrase:
  timing:              # reference-time object, when the timing fact needs more than a phrase
    anchor_type:
    value:
    value_min:
    value_max:
    unit:
    reference_event:
    reference_stage:
    offset_direction:
    clock:
    biofix:
    agent_stage:
    season_offset:
    season:
    season_context:
      hemisphere:
      region_ref:
    developmental_marker:
      marker_type:
      value_min:
      value_max:
      unit:
observation_metadata:  {observed_item, observed_item_type, observed_attribute, observed_value,
                        trait_family, target_part}
  overview_metadata:   # OPTIONAL — present only on an overview claim (曹 2026-07-31). One per
                       # disease / pest / disorder / term, carrying the whole "what is it"
                       # paragraph. Absent on an ordinary observation; never invented.
    concept:           # the thing being defined — "apple scab"
    concept_type:      # disease | pest | disorder | practice | structure | term
    definition:        # what it IS, from the source
    causal_agent:      # pathogen / insect / abiotic cause — "Venturia inaequalis"
    symptoms: []       # the diagnostic signs, one per entry
    hosts: []          # host range
    lifecycle:         # overwintering / spread / infection cycle, when the source states it
  response_metadata:   # OPTIONAL — driver -> response / treatment effect / quantitative trend.
    driver:            # what was varied or applied
    driver_value:      # the driver level, verbatim
    response_variable: # what changed
    response_value:    # how it changed, verbatim
    direction:         # increase | decrease | no_change | non_monotonic
    mechanism:         # only when the source states one
    relative_to:       # baseline / comparison set
    significance:      # the source's own significance mark or statement
    rating_metadata:   # OPTIONAL — scale-bearing performance / resistance / quality rating
      rating_name:
      rating_value:
      scale_type:
      scale_scheme:
      scale_order:
      confidence:
  rating_metadata:     # OPTIONAL — same scale block for ordinary observation claims, when no
                       # driver -> response contrast is being asserted.
    rating_name:
    rating_value:
    scale_type:
    scale_scheme:
    scale_order:
    confidence:
    relative_to:
  trait_ref:           # OPTIONAL — typed cultivar/trait family, beside free-text trait_family
    family_ref:
    partner_ref:
    partner_kind:
  function_metadata:   # OPTIONAL — unnamed fitted equation/relation, not a named model definition
    form:
    x_variable:
    y_variable:
    coefficients:
    validity_domain:
    assumptions:
    fit_statistic:
    fit_value:
    fit_n:
    fit_p:
measurement_metadata:  {metric, value, unit, method, measured_of, statistic, dispersion}
                       # `statistic` (曹 2026-08-05) = WHICH summary the value is — mean | median |
                       # maximum | minimum | total | range | rate | percentile | count |
                       # single_observation. It is not part of the metric: `mean fruit weight` is the
                       # property `fruit weight` PLUS the statistic `mean`, and folding the summary
                       # into the name is what stops one source's mean comparing with another's
                       # maximum.
                       # `dispersion` = the spread the source printed beside the value ("7.2 ± 0.3",
                       # "SE 2.1", "95% CI 1.4-1.9"). FREE TEXT: the corpus prints SD, SE, CI, LSD,
                       # ranges and bare ± with no consistent form, and a closed set would drop most
                       # of what is written. A value with a spread and one without are different
                       # evidence; today "12.3 ± 1.1" is mangled into `value` or lost.
                       # ★ 211 claims had already improvised a `statistic` key, and MEASURING them
                       # before closing the set changed the design: only 11 are a summary. The rest
                       # are a dispersion ("mean ± sd"), a significance claim ("Pearson's
                       # correlation, significant at p<=0.05"), a fit ("r2/rmse/rpd"), or an analysis
                       # method ("linear regression", "realized heritability") — three of which
                       # ALREADY have a home (response_metadata.significance,
                       # function_metadata.fit_statistic, protocol_metadata.method_class, the last
                       # already matched by spec/libraries/instrument.yaml). `statistic` is therefore
                       # NOT widened to swallow them: that would rebuild the same folk taxonomy
                       # inside a closed set. An off-set value is dropped with a note naming where it
                       # belonged. Gate: lib/claim_profile.CLAIM_WIDE.
management_metadata:
  action:              # the operation/recommendation
  applied_window:      # WHEN the action is done (stage/phrase) — timing of a human action lives HERE
  applied_chemical:    # active ingredient / product
  operation_metadata:  # OPTIONAL — broad operation class/subclass when the source states it
    operation_class:
    operation_subclass:
    application_method:
    canopy_target:
  product_catalog_metadata: {product, registrant, formulation, label_rate, label_note, claim_type}
                       # claim_type (CLOSED 2026-09-07): control | suppression | prevention |
                       # reduction | incidental_effect | no_registered_claim. What the product
                       # CLAIMS to do — the third of three separate truths, beside legal
                       # registration (`registration_status`) and organic eligibility
                       # (`organic_allowed_status`). Conflating them is how a KB answers
                       # "may I use this?" with half the question.
  decision_rule_metadata:   {decision_basis, trigger_metric, threshold_value, threshold_min,
                             threshold_max, threshold_unit, threshold_direction, decision_outcome}
                       # threshold_direction is CLOSED: above | below | at_or_above | at_or_below |
                       #                                between | outside | equal | not_equal
                       # there is NO `comparator` field — see below
  normative_metadata:  # OPTIONAL — present when the source STATES ADVICE (曹 2026-07-31).
                       # Absent when the source merely reports what was done.
    strength:          # must | should | may | not_recommended | must_not
                       # same scale as fragment kind:"prohibition" — do not fork a second one
    addressee:         # who is told to act — "grower", "applicator", "packhouse"
    authority:         # who says so — the label, an extension service, a regulator, the author
    priority:          # the source's own ranking, when it gives one ("first line", "last resort")
  has_goal:            # purpose
  has_risk:            # risk / PHI / REI / max-applications / safety interval / label limit
  constraint_metadata: {restriction, phi_days, rei_hours, max_applications, interval_days,
                        weather_constraint, cultivar_constraint, rootstock_constraint,
                        region_constraint, regulatory_note, worker_safety_note, pollinator_note,
                        hazard_note, crop_safety_note, phytotoxicity_note,
                        registration_status, obligation_type}
                       # registration_status (CLOSED 2026-09-07): registered | permit |
                       #   off_label_permitted | not_registered | withdrawn | unknown.
                       #   ★ The LEGAL half of the DUAL GATE; the organic half is
                       #   `application_metadata.organic_allowed_status`. Two fields in two blocks
                       #   ON PURPOSE — a claim may carry `organic_allowed_status: allowed` AND
                       #   `registration_status: not_registered` at once, which is the real case:
                       #   spinosad sold as "Entrust Organic" is organic-allowed and still unlawful
                       #   off-label. One merged status cannot say that.
                       # obligation_type (CLOSED 2026-09-07): MRL | export_interval |
                       #   permit_condition | buffer_zone | spray_drift_constraint | recordkeeping |
                       #   storage_or_disposal | market_access | quarantine_or_movement.
                       #   TRIMMED from a donor list of twenty by OWNER: PHI/WHP -> phi_days,
                       #   REI/EHI -> rei_hours, maximum_applications -> max_applications,
                       #   PPE -> worker_safety_note, pollinator warning -> pollinator_note,
                       #   label_rate -> product_catalog_metadata, resistance_rotation ->
                       #   spec/STRATEGY_SCHEMA.md. What is left is the genuine residue.
  compatibility_metadata: {compatible_with: [], not_recommended_with: [],
                           incompatibility_reason, compatibility_note,
                           management_relation_type, related_operation}
                       # management_relation_type (CLOSED 2026-09-07): alternative_to |
                       # complementary_to | requires | combined_with — a relation asserted about
                       # THIS claim's own intervention, in the sentence that states it.
                       # ★ SPLIT from a donor list of eleven. `precedes · follows ·
                       # preferred_before · escalates_to · replaces · suppresses_need_for` relate
                       # two practices ACROSS TIME, which is an EDGE (spec/EDGE_TYPES.md) — and
                       # `precedes` is ALREADY one of the nine declared edge types. Storing them
                       # here too would be two authorities for one relation. They are recorded as
                       # edge-type CANDIDATES for 曹 and deliberately not built.

condition_metadata:    # The state of the world under which the claim holds; not a drawer for entity
                       # definitions, actions, doses, measurements, response values or market targets.
  region:              # source/study site
  applicability_region:# where the fact applies ("general" for a cited threshold)
  stage:               # phase phrase as stated; stage_codes remain in time/stage fields
  timing:              # structured reference-time anchor used by any module, including management
    anchor_type:       # calendar | season | relative_event | DAFB | degree_days | GDD | GDH |
                       # chill_hours | chill_units | chill_portions | fruit_diameter_mm |
                       # cover_spray | node_count | tree_age
    value:
    value_min:
    value_max:
    unit:
    reference_event:
    reference_stage:
    offset_direction:
    clock:             # host | agent | operation | storage_lot | management_program
    biofix:
    agent_stage:
    season_offset:
    season:
    season_context:
      hemisphere:
      region_ref:
    developmental_marker:
      marker_type:     # fruitlet_size | shoot_length | node_number | regular_flowering |
                       # juvenile_adult_transition
      value_min:
      value_max:
      unit:
  weather_condition:
    temperature:
    humidity:
    rainfall:
    leaf_wetness:
    wind:
    cloud:
    solar_radiation:
    vpd:
    dew_point:
    frost_point:
  recent_weather_condition:
    pre_event:
    post_event:
    wet_period:
    heat_spell:
    cold_spell:
    chill_accumulation:
    degree_day_accumulation:
  plant_condition:
    tree_age:
    bearing_status:
    crop_load:
    vigour:
    water_stress:
    nutrient_status:
    phenological_state:
    fruitlet_size:
    shoot_length:
  target_agent: []     # DECLARED 2026-08-27 (曹). The pest / disease / disorder the claim is ABOUT
                       # — the same field, and the same meaning, as spec/FRAGMENT_SCHEMA.md:99.
                       # It was in use on 9,964 claims (7.1%) while this file did not mention it,
                       # so the schema was behind the store rather than ahead of it.
                       # NOT a magnitude: how much pressure there is belongs in biotic_condition.
  soil:                # DECLARED 2026-08-27 (曹). The block's STANDING soil description as the
                       # source states it — a texture, a mapped group, a stated pH band
                       # ("sandy loam", "Group I soils of the Murray Valley", "soil pH 4.0 – 4.5").
                       # Extraction was already writing it, under two undeclared spellings
                       # (`soil` 24, `soil_type` 24); `soil` is the canonical one. A soil
                       # MEASUREMENT is not this: soil pH, soil moisture, soil nutrient
                       # availability and soil physical condition are measured properties, typed
                       # in spec/libraries/property.yaml and carried by measurement_metadata —
                       # 2,057 claims already do that, and this field must not duplicate them.
  biotic_condition:
    agent_role:        # pest | pathogen | predator | parasitoid | pollinator | beneficial |
                       # neutral | vector | alternate_host | weed | unknown   (CLOSED 2026-09-07)
                       # ★ CONTEXT-DEPENDENT, and that is the whole point: apple dimpling bug is a
                       # pest before petal fall and a predator after it. Never write a role onto a
                       # species once and for all. It needs no stage field of its own — one claim
                       # per fact already splits those two statements into two claims, each
                       # independently staged.
    inoculum:
    pest_pressure:     # HOW MUCH pressure, not WHICH agent. Measured 2026-08-27: 3,062 claims
                       # (2.2%) carry a FLAT `condition_metadata.pest_pressure` holding an agent
                       # NAME — apple scab 415, powdery mildew 75, fire blight 68 — which is
                       # `target_agent`'s job, above. Those values are mis-typed, not wrong; they
                       # are a backlog to re-file, and no reader should treat a flat
                       # `pest_pressure` as a magnitude.
    disease_risk:
    natural_enemy_status:
    prior_season_infestation:
  production_system:   # organic | conventional | IFP | biodynamic | in_conversion | parallel
                       # CLOSED 2026-09-07. spec/SCOPE.md v8 made this the CARRIER of organic, and
                       # until that date it was free text at the fragment layer and mirrored to the
                       # claim layer NOT AT ALL (13,811 fragments carried it, 358 claims did).
                       # It is a SIBLING of training_system/planting_density on purpose: those two
                       # are what it was most often mis-filled with (`high-density trellis` 217,
                       # `modified central leader, North-South row` 299).
                       # A block × TIME state, not a permanent farm label — a block converts.
  operational_condition:
    spray_volume_or_trv:
    irrigation_status:
    storage_atmosphere_status:
    certification_status:   # certified | in_conversion | uncertified | withdrawn | suspended
                            # NOT the same axis as production_system: a block can be managed
                            # organically and be uncertified, and that difference decides whether
                            # the fruit may be SOLD as organic.
    conversion_status:      # not_in_conversion | conversion_year_1 | _2 | _3_or_more | converted
    certification_context:  # RETAINED free text (rule 3). The typed fields above take over; its
                            # ~790 production-system rows are a re-file backlog, not a silent loss.
  # ── the four site references below are DECLARED AND UNIMPLEMENTED ────────────────────────────
  # Measured 2026-08-27: each is used on exactly 0 of 140,081 claims, and no registry exists for
  # any of them to resolve against. They are kept, not deleted (rule 3): they record an intended
  # shape — a site described once and referenced, instead of restated on every claim. Until a
  # registry exists, an extractor must NOT invent an id for them; the standing soil description
  # goes in `soil:` above.
  soil_profile_ref:    # 0 uses
  orchard_system_ref:  # 0 uses
  orchard_floor_ref:   # 0 uses
  site_microclimate_ref:  # 0 uses
                       # DAFB / degree-days / fruit diameter / chilling / node count are NEVER stage
                       # codes. Mirrored from the grounded fragment context by
                       # store_source_extraction._mirror_context (曹 2026-07-24).
  regime_metadata:     # OPTIONAL — storage / controlled-environment condition
    temp_c:
    o2_pct:
    co2_pct:
    rh_pct:
    duration:
    pre_treatment:
evidence_basis:        # OPTIONAL (曹 2026-08-05). HOW the assertion was PRODUCED:
                       # trial | lab_assay | survey | model | review | author_observation.
                       # `lab_assay` is not a kind of trial: an in-vitro toxicity result and a field
                       # efficacy result transfer to an orchard completely differently, and this
                       # corpus states both (93 claims, 25 sources).
assertion_standing:    # OPTIONAL. WHAT STANDING it reached the page with:
                       # published_result | unpublished_data | personal_communication |
                       # grower_belief | opinion.
                       # ★ TWO FIELDS, NOT ONE, and the corpus decided it: **30 of the 45
                       # "unpublished" claims also carry a trial/study word** ("an ongoing study by
                       # Buergi and Mills (unpublished observations)"; "R.E. Byers, 1994-1999,
                       # unpublished results"). A single closed set forces a personal communication
                       # REPORTING A REPLICATED TRIAL to pick one value and lose the other. Both may
                       # be filled; neither substitutes for the other.
                       # The split is also what makes the pair worth an extractor decision. Axis A is
                       # largely predictable from tier + source type + `method` + `model_ref`, and
                       # `trial` is near-default for a T1 paper. Axis B is where it earns its keep:
                       # 62 of 82 personal-communication fragments sit at tier T1 and 51 of 82 are
                       # claim_origin "primary_result" — every other signal says peer-reviewed
                       # first-hand evidence while the sentence is one person's unrecorded remark.
                       # ⚠ ASSIGN FROM `evidence_metadata.verbatim_evidence`, NEVER from the
                       # fragment's `text`: the atomiser strips the parenthetical that carries the
                       # mark. Measured — on `text`, `personal communication` scores 0 of 79,417.
                       # ⚠ NOT admitted here, deliberately: an extension recommendation or a label
                       # directive (888 claims). `management_metadata.normative_metadata.authority`
                       # already owns advice provenance on 3,035 claims; a second home is how a
                       # rule rots.
                       # TOP LEVEL, beside claim_origin, and deliberately NOT inside
                       # measurement_metadata: an observation or management claim has no measurement
                       # module at all, and "grower belief vs replicated trial" matters most exactly
                       # there.
                       # CORRECTION (same day, before anything was stored): this field was first
                       # justified by "89 claims already improvised `basis` in measurement_metadata".
                       # Reading those 89 shows they are NOT this concept — they are a data source or
                       # a denominator ("per ton of fruit harvested", "GRIN-Global descriptor data
                       # (USDA 2014)", "1993", "B.9 and M.7 EMLA rootstocks"). `evidence_basis`
                       # stands on the SOURCE evidence instead, which is stronger: Ferree &
                       # Warrington (2003) marks its own assertions this way throughout, and nothing
                       # in the record could hold the mark. The 89 remain an OPEN question — closest
                       # existing homes are measured_of and protocol_metadata — and are not claimed
                       # as support for this field.
                       # It exists because a textbook marks its own claims this way and the KB
                       # flattened them onto one shelf: Ferree & Warrington (2003) prints replicated
                       # trials beside "believed by growers to be", "personal communication",
                       # "unpublished results" and "it is our opinion that" — in the same chapters.
                       # A KB that cannot tell them apart will predict from a belief.
                       # Orthogonal to claim_origin: WHO produced the assertion vs HOW it was made.
claim_origin:          primary_result | secondary_citation   # ★ CLOSED and GATED 2026-09-07 (it
                       # was declared here and printed in the prompt from the first day, and
                       # enforced NOWHERE — so it drifted where its gated siblings did not:
                       # 4,289 off-set values, `research_finding` 2,470 · `extension_guidance` 939 ·
                       # `primary` 817, plus 5,744 empty. `extension_guidance` is the instructive
                       # one — it is not an origin at all, it is ADVICE, which
                       # management_metadata.normative_metadata.authority already owns.
                       # The gate is FORWARD-ONLY; the stored rows are a named backlog beside the
                       # `comparator` one, both awaiting their own before/after session.)
                       # a CITED fact is secondary, not the
                        # paper's own result; its applicability_region is "general". Cited authors/year
                        # go in evidence_metadata.evidence_note.
evidence_metadata:     {verbatim_evidence, evidence_is_table_row, table_headers_used, evidence_note,
                        source_id, fragment_id}
provenance:            {extractor: claude|deterministic, tier, as_of_year}
linked_entities: []    # graph layer — declared, populated in a later phase (only supplied entities)
linked_relations: []   # only supplied triples
```

### Imported vocabularies (曹 2026-09-07) — from `~/Desktop/Basic`, which is a DONOR

曹 asked to update this schema with the useful parts of `~/Desktop/Basic`, a parallel line of work
carrying a **locked TOKM schema**. That schema is a *rival architecture*, not an extension: 20
canonical blocks crossed with a 9-value functional layer, under which — its own bridge section says —
*"the old time/observation/measurement/management module becomes functional-layer routing, not four
separate schemas."* Adopting it would re-key and rewrite every stored claim and every ruler.

**曹's ruling: this repo stays authoritative; Basic is a donor.** What was imported is
**closed vocabularies** and the **organic compliance stack**, re-expressed in this schema's own
four-module form. What was deliberately left is recorded here so nobody re-litigates it:

| left behind | why |
|---|---|
| the 20-block / 9-layer architecture | a rewrite of the store; the four modules stay the storage shape |
| ~~`OAR50-02` "fruit set"~~ | ~~its parent `OAR50` is *first flowers open*, so it collapses to the wrong end of bloom — measured and rejected here twice~~ → **admitted 2026-09-29** (STAGE_SPEC amendment of that date), placed on the span `OAR59–70` so the collapse cannot happen |
| `threshold_direction: increasing / decreasing` | `response_metadata.direction` already owns that axis. One closed set may not hold two questions |
| six of eleven `management_relation_type` values | they are EDGES (`spec/EDGE_TYPES.md`), and `precedes` is already one of the nine |
| eleven of twenty `obligation_type` values | each already has a field here (see `constraint_metadata`) |
| `not_reported` on any imported set | omitting a field already means that; a second spelling of absence is how a closed set rots |

**The one rule from the donor worth quoting whole — the input DUAL GATE and its inference guard.**
An input is usable only if it clears **two independent gates**: it is *legally authorised* for that
apple use (`constraint_metadata.registration_status`, and `corpus/registrations/` is the authority)
**and** it is *allowed by the organic standard* at that date
(`application_metadata.organic_allowed_status`, or the same field on `physical_input_metadata` for a
physical input). They are separate fields in separate blocks so both can be filled at once, because
both are routinely true at once.

> **Eligibility may NEVER be inferred** from a trade name containing "organic", from a natural
> origin, from a study that merely ran in an organic block, or from another jurisdiction's listing.
> A product called *Entrust Organic* is spinosad: organic-allowed, and still unlawful off-label.
> With no explicit standard evidence the honest value is **`unknown`** — which is why `unknown` is
> on the closed set and must stay reachable. The claim is still stored; it is the *status* that is
> unknown, not the fact.

### The per-domain blocks live in `spec/CLAIM_PROFILES.md` (曹 2026-08-05)

The OPTIONAL blocks — the chemical application (rate + `dose_basis` + adjuvant), the PHYSICAL
input (netting and its colour), the target, whose CLOCK a time anchor is on **and which SEASON the
outcome lands in**, the inference model, the driver→response pair **and its significance**, the
measuring instrument **and the study behind it (years · sites · control)**, the typed trait family,
the storage regime, and an **UNNAMED fitted equation** — are
defined there, not here. Their COUNT is not typed here either: it was nine on 2026-08-05 and ten by
the end of the same day, and `lib/claim_profile.py --list` is the one place that knows.
They are the same mechanism `normative_metadata` and `overview_metadata` use:
**named blocks inside the existing four modules, so the module count is still exactly four** and the
nine-code-site argument above is untouched.

That file is a separate contract because it answers a different question: this one says *what a claim
is*, it says *what a claim about THIS domain is expected to carry*. Its invariant P1 is L1's:
**a profile is an expectation, never a denominator** — no block count enters any coverage ratio, and
`tools/claim_profile_fit.py --self-test` asserts that adding one moves `claim_coverage`'s four tiers by
exactly zero. And P2: **a missing block is never a rejection**, which is what keeps every claim already
in `corpus/claims/` correct rather than retroactively incomplete.

Table rows (pipe-separated / resistance tables): **one claim per rating fact**, not one representative
column. A disease-resistance row → `observation` claims, `observed_item` = row subject, `observed_attribute`
= column header + rating type, `observed_value` = the rating, `trait_family` = disease resistance /
biotic susceptibility, `evidence_is_table_row = true`, source reference numbers → `evidence_note`
(provenance, not a biological fact). Never invent a target_part / site / mechanism from a table row.

## Claim key — the dedup primitive (source-INDEPENDENT, region-OUT)

Region is deliberately **out** of the key so an AU fact and a foreign fact about the same thing land in
one cluster (each source keeps its region tag → AU-vs-foreign and corroboration stay visible). Values
are normalized to the controlled vocabularies (`lib/stage_triggers`, `stage03` model/agent/factor/
objective, `region.canon`, a unified unit-canon, `model_synonym_audit`).

| module | claim key |
|---|---|
| measurement | `(measurement, domain, metric_norm, value, unit_canon, cultivar_canon, stage_bucket)` |
| observation | `(observation, observed_item_norm, observed_attribute_norm, observed_value_norm)` — or an **overview** `(observation, overview, concept_norm, concept_type)` |
| management  | `(management, action_norm, applied_chemical_norm, rate_norm, applied_window, strength)` — or a decision rule `(management, trigger_metric_norm, threshold_value, decision_outcome_norm, strength)` |
| time        | `(time, stage_codes)` |

`strength` joins the management key so **advice does not dedup against practice**: "NAA is applied at
10 ppm" (what a trial did) and "NAA should be applied at 10 ppm" (what a grower is told) are different
facts, and collapsing them would let one trial stand in for a recommendation. An ordinary management
claim has no `normative_metadata`, so its `strength` is empty and its key is unchanged — the addition
is monotonic and moves no existing cluster.

An **overview** claim keys on the concept alone, not on attribute+value, because there is exactly one
per concept per source by construction; that is what makes two sources' overviews of apple scab
comparable, which is the whole reason the claim key exists.

**Exact-claim duplicate** = same key (even across sources). **Near-duplicate** = same key minus `value`,
values within tolerance — reported separately. The claim index holds **one canonical claim per key**
listing every source fragment as corroborating provenance. **Nothing in the fragment store is removed**
(曹: aggregate + warn; the repo's "a detector never fixes" rule).

## Producers

- **Deterministic** (`tools/build_claim_index.py`) — a *partial* claim per fragment from what already
  exists (`DIMENSION_FACET` → module; `fragment_to_fact` value/unit → measurement; `stage_codes` → time;
  the `structured` grab-bag + `kind:table` rows → observation/management; `context` → condition). 0 API,
  ships dedup now.
- **LLM** (`tools/claim_extract.py` + `spec/prompts/extract_claim.md`) — the full rich record per this
  schema (decision_rule, product_catalog, table-row-per-rating). Stored in `corpus/claims/`.
  `build_claim_index` prefers an LLM claim over the deterministic partial where present.

**No longer a pilot (曹, 2026-07-24 — log entry `2026-07-24-114247`).** This layer began as a
one-domain pilot; it is now **part of the definition of extracting a fragment**: 「拿/抽 fragment」=
fragment **+ 四facet CLAIM**, and *fragment 沒有對應 claim = 未完成*. It applies to every SOURCE rail —
`paper` · `pdf` · `html` · `dataset` (`chapter` is NOT a source rail but the downstream derived index
since the 2026-07-24 redesign) — not to a chosen domain. See `spec/FRAGMENT_SCHEMA.md`
§"Extracting a fragment means fragment + claim" for the enforcement, which is mechanical rather than
a promise: `lib/fragment.py:add()` returns `claim: PENDING` on every store, `lib/claim_debt.py`
computes the outstanding debt from the two stores (no ledger duplicates them), and
`tools/claim_coverage.py` is the standing report-only detector.

Downstream: `tools/claim_dedup.py` → `reports/CLAIM_DEDUP.md` + `check_duplicate()` (add-time warn).

## 1.4.0 additions — so a manual can be stored in detail and connected (曹 2026-09-30)

Built by `tools/build_schema_1_4.py`; gap evidence in `reports/schema_lock/SCHEMA_REVIEW_1_4.md` §2. Additive:
nothing below replaces a 1.3.0 field.

| field | what it holds | use it when |
|---|---|---|
| `claim_id` | stable 16-hex id, stamped at store time | always (automatic) — it is what `links` point at |
| `links[] {relation, target_kind, target_id, why}` | a typed pointer from this claim to another claim / fragment / figure / table / source locator. `relation` ∈ part_of_table · same_procedure · variant_of · refines · supersedes · derived_from · cites · example_of · same_model | rows of one table; steps of one procedure; the Tasmania variant of a mainland rule; a claim that refines or cites another. Cross-season CAUSAL relations stay in `registry/causal_edges.jsonl` (EDGE_TYPES), never here |
| `ReferenceTime.biofix_rule {events[], date, combine}` | a conditional start of accumulation; `combine` ∈ earliest · latest · first_reached · all_required | "bud-break of early varieties or 22 August, whichever is first" |
| `ReferenceTime.repeat {every, unit, from_event, until_event, max_times}` | a repeating schedule; `unit` ∈ days · weeks · months · degree_days · applications · generations | "14 days after petal fall, then every 3 weeks" (the first application is the ordinary timing; the repetition is `repeat`) |
| `model_ref.parameters[] {name, value, unit, value_min, value_max}` · `variant` · `compared_with[]` | a NAMED model's parameters as the source states them; which variant; which rival models the source compares it with | Mills vs MacHardy; a base temperature or DD target stated as a model parameter. The model must be registered in `registry/models.jsonl` or the block is dropped |
| `function_metadata.formula_text` · `variables[] {symbol, meaning, unit}` · `worked_example` | an UNNAMED formula as printed, its symbols, and the source's worked example | ST = ET/(FP−d); bug-days; CLIDs "105 + 245 = 350" |
| `evidence_metadata.table_ref {table_id, row_key, column_key, header_path[], caption}` | which table, row and column this claim was read from; one claim per row or cell, same `table_id` | lookup tables, matrices, activity charts read cell by cell |
| `evidence_metadata.figure_ref {figure_id, region_png, page_png, media_kind, caption, cell_or_region}` | the picture a claim was read from; `media_kind` ∈ chart · photo · diagram · map · table_image | figure reads; replaces the undeclared `image_ref` |
| `management_metadata.procedure_metadata {procedure_id, procedure_title, step_no, step_condition, step_action, if_true_step, if_false_step}` | one step of a step-wise decision procedure or branching protocol (one claim per step, linked `same_procedure`) | scab spray decision STEP 1–5; flower tapping "if WFT identified … continue with blue sticky traps" |
| `management_metadata.pollination_detail {hive_density, hive_unit, placement, introduction_timing, pollinizer_ratio, bloom_overlap, pollinator_kind}` | pollination-service management | hives per hectare, placement, pollinizer spacing |
| `condition_metadata.biotic_condition.biosecurity_status` | ∈ established · regulated_present · absent_exotic · notifiable · eradicated | exotic-pest factsheets, notifiable pests |
| `condition_metadata.market_spec_detail {grade_standard, size_class, size_min_mm, colour_min, firmness_min, firmness_unit, ssc_min, defect_tolerance, market}` | a market grade specification | Extra Class minimum colour, size class, firmness floor |
| `observation_metadata.symptom_detail.confused_with[]` | what else the symptom can be mistaken for | "could be confused with" in diagnostic factsheets |

| round 2 (same release, from the capacity test) | `repeat.every_min/every_max` · `procedure_metadata.branches[] {condition, next_step, outcome}` · `figure_ref.credit/view_note` · `application_metadata.moa_group` (a rule about a whole MoA group) · `non_target_detail.persistence_value/min/max/unit, impact_range` · `organic_compliance_detail.audit_frequency, requirement_type` (mandatory · prohibited · permitted_with_conditions · recommended) · `protocol_metadata.sub_sample_size/sub_sample_unit` (two-level sampling) · `biotic_condition.biosecurity_detail {flags[], spread_pathways[], reporting_contact, plan_reference}` · `plant_material_detail.material_type` (liner · maiden · feathered_maiden · bench_graft · budwood · rootstock_liner · knip_boom · two_year_tree) `, top_age, root_age, stem_diameter, tree_height, feather_count, heading_height(_min/_max), grade_class` · `orchard_floor_detail.strip_width` · `orchard_detail.density_min/max/unit` · `site_detail.soil_depth*, soil_texture, drainage_class, restricting_layers[]` · `market_spec_detail.size_min/size_max/size_unit, price_rules[]` · `symptom_detail.confused_with[]` is a list of `{with, distinguishing_feature, confirmation_method}` | numbers that used to be trapped in strings; see `reports/schema_lock/CAPACITY_1_4.md` |

Number grounding: ids, table/figure keys and step ordinals are structure and are not checked against the
evidence; values inside `parameters`, `biofix_rule`, `repeat` and `market_spec_detail` ARE (the source must print them).



## 1.5.0 canonical homes (2026-09-30)

Authoritative decisions: `spec/SCHEMA_CANONICAL.md` (D1–D25, supersedes older record examples).
New writes use one canonical home for equivalent fields; typed donor source pointers use `_source(s)`.
The sealed alias table is `spec/schema/1.5.0/routing.json:canonical_homes`. Lossless input aliases
normalize before validation; conflicts and ambiguous retired fields block rather than losing a value.
Different semantic roles remain distinct. Four modules remain unchanged, old versions remain readable,
and existing claims are not migrated. `tools/build_schema_1_5.py` defines the reproducible release.


## 1.7.0 — horticultural roles and lossless quantity placement

See `spec/SCHEMA_1_7_PLACEMENT.md` for the key-by-key dictionary and old→canonical placement.
New ordinary measurement `value_min/value_max` are distinct from statistical intervals and time
anchors. `dose_basis` admits source-native `per_100gal`; unit library U033 is quart without a
conversion assumption. `observed_item_type` is text/null. Jonagold is an observed item; cultivar
is its category; target_part is anatomy; intervention target_ref is agent/factor. Material identity
and extra description remain different roles. New empty primary-facet envelopes fail, with existing
protocol/detail/result shapes admitted. This is a structural minimum, not proof of meaning.

`lib/horticultural_placement.py` normalizes only new 1.7 inputs. Concentration aliases move with
their units; conflicts/unresolved affected quantities retain original input for schema-gap review.
The raw-only receiving target home already exists in target_detail. Old releases are untouched.
Builder: `tools/build_schema_1_7.py`; active version: `lib/schema_release.py`.


## Multi-label schema catalog (1.9.0)

`SCHEMA_CLASSIFICATION.md` defines the adopted classification layer. It maps existing canonical paths into multiple topic/method/semantic categories; it adds no TOKM module or duplicated value field. The single reader is `lib/schema_catalog.py`; `tools/check_schema_consistency.py` verifies its agreement with the sealed schema and profile routes.
