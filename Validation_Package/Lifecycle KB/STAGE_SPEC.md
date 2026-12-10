# Canonical stage specification — OAR / ODG / NDG

**Authority:** given verbatim by 曹 (user), Session 001, 2026-07-10.
This file is the single source of truth for stage assignment. Do not paraphrase it,
do not "improve" it, and do not let a downstream script drift from it. If it must
change, 曹 changes it, and the change is journalled.

Companion (descriptive, not authoritative): `~/Desktop/Applemind/docs/STAGE_AND_4D_SCHEMA.md`.

---

## Rules of application (binding)

- **OAR is an orchard-oriented annual reproductive stage framework.**
- **OAR is BBCH-aligned but NOT numerically identical to BBCH.**
- This is because OAR additionally includes **flower bud formation for next season**
  between flowering and fruit development.
- Therefore, **BBCH codes must be translated** to the corresponding OAR codes below
  rather than copied directly.
- Only apply these crosswalks when BBCH codes/descriptions are **explicitly present**
  OR the description is an **exact BBCH key phrase**.
- Otherwise, **prefer the OAR keyword triggers**.
- If evidence is insufficient, set `canonical_stage_code = null` and explain in
  `stage_reasoning`. **Never guess a code.**

---

## BBCH → OAR crosswalk

### Bud development / bud break (BBCH00–09)
| BBCH | OAR | Meaning |
|---|---|---|
| BBCH00 | OAR00 | Dormancy – general |
| BBCH01 | OAR01 | Beginning of leaf bud swelling / bud swell |
| BBCH03 | OAR02 | End of leaf bud swelling |
| BBCH07 | OAR03 | Beginning of bud break / green tip just visible |
| BBCH09 | OAR04 | Bud break; green tips about 5 mm above bud scales |

### Leaf development (BBCH10–19)
| BBCH | OAR | Meaning |
|---|---|---|
| BBCH10 | OAR10 | Mouse-ear; green leaf tips ~10 mm above bud scales; first leaves separating |
| BBCH11 | OAR11 | First leaves unfolded |
| BBCH15 | OAR12 | More leaves unfolded, not yet full size |
| BBCH19 | OAR13 | First leaves fully expanded |

### Shoot development (BBCH31–39)
| BBCH | OAR | Meaning |
|---|---|---|
| BBCH31 | OAR30 | Beginning of shoot growth; axes of developing shoots visible |
| BBCH32 | OAR32 | Shoots ~20% of final length |
| BBCH33 | OAR33 | Shoots ~30% of final length |
| BBCH34 | OAR34 | Shoots ~40% of final length |
| BBCH35 | OAR35 | Shoots ~50% of final length |
| BBCH36 | OAR36 | Shoots ~60% of final length |
| BBCH37 | OAR37 | Shoots ~70% of final length |
| BBCH38 | OAR38 | Shoots ~80% of final length |
| BBCH39 | OAR39 | Shoots ~90% of final length |

> ~~**Renumbered by Amendment 2026-09-04** (曹's table). The shoot block used to run one behind
> its BBCH — `OAR30`=BBCH31 … `OAR37`=BBCH38 — so every reader had to hold an off-by-one in
> their head. It now reads **OARnn = BBCH3n**. `OAR30` no longer exists; its 741 stored
> fragments are `OAR31`.~~ **SUPERSEDED by Amendment 2026-09-28** — `OAR30` is back as the block
> opener (BBCH31) and `OAR31` is RETIRED. Kept struck through, not deleted: it is the record of
> why the codes moved twice. The crosswalk and both migrations are at the foot of this file.

### Inflorescence emergence (BBCH51–59)
| BBCH | OAR | Meaning |
|---|---|---|
| BBCH51 | OAR40 | Inflorescence buds swelling; bud scales elongated, light coloured patches |
| BBCH52 | OAR41 | End of bud swelling; light coloured bud scales visible; densely hairy |
| BBCH53 | OAR42 | Bud burst; green leaf tips enclosing flowers visible |
| BBCH54 | OAR43 | Mouse-ear from inflorescence bud; tips ~10 mm; first leaves separating |
| BBCH55 | OAR44 | Flower buds visible; still closed |
| BBCH56 | OAR45 | Green bud / tight cluster; single flowers separating; still closed |
| BBCH57 | OAR46 | Pink bud; petals elongating; sepals slightly open; petals just visible |
| BBCH59 | OAR47 | Most flowers with petals forming a hollow ball |

### Flowering (BBCH60–69)
| BBCH | OAR | Meaning |
|---|---|---|
| BBCH60 | OAR50 | First flowers open |
| BBCH61 | OAR51 | Beginning of flowering; ~10% open |
| BBCH62 | OAR52 | ~20% of flowers open |
| BBCH63 | OAR53 | ~30% of flowers open |
| BBCH64 | OAR54 | ~40% of flowers open |
| BBCH65 | OAR55 | **Full flowering**; ≥50% open; first petals falling |
| BBCH67 | OAR57 | Flowers fading; majority of petals fallen |
| BBCH69 | OAR59 | **End of flowering**; all petals fallen |

> ~~**Renumbered by Amendment 2026-09-04** (曹's table). `OAR59` no longer exists and `OAR57`
> has MOVED: it used to mean BBCH67 *flowers fading*, it now means BBCH69 *end of flowering*.
> The 1,738 fragments that were `OAR59` are `OAR57`; the 29 that were `OAR57` are `OAR56`.~~
> **SUPERSEDED by Amendment 2026-09-28** — reverted: `OAR57` is BBCH67 *flowers fading* again and
> `OAR59` is BBCH69 *end of flowering* again; `OAR56` is RETIRED. The ordering warning in the
> struck-through text still holds and was obeyed in the reverse direction: `OAR57`→`OAR59` FIRST,
> then `OAR56`→`OAR57`, or the two meanings merge silently.

### Flower bud formation for next season — OAR extension
No direct standard BBCH equivalent in the annual visible sequence.

| OAR | Meaning |
|---|---|
| OAR60 | Flower induction |
| OAR61 | Flower initiation |
| OAR62 | Bud differentiation |

- These are **canonical OAR stages added for orchard lifecycle reasoning.**
- **Do NOT force any standard BBCH flowering code into OAR60–62.**
- Use these **only** when the source explicitly refers to next-season flower bud
  formation or equivalent internal developmental processes.

### Fruit development (BBCH71–79)
| BBCH | OAR | Meaning |
|---|---|---|
| BBCH71 | OAR71 | Fruit ≤ ~10 mm; fruit fall after flowering |
| BBCH72 | OAR72 | Fruit ≤ ~20 mm |
| BBCH73 | OAR73 | Second fruit fall |
| BBCH74 | OAR74 | Fruit ≤ ~40 mm; fruit erect; **T-stage** |
| BBCH75 | OAR75 | Fruit ~50% of final size |
| BBCH76 | OAR76 | Fruit ~60% of final size |
| BBCH77 | OAR77 | Fruit ~70% of final size |
| BBCH78 | OAR78 | Fruit ~80% of final size |
| BBCH79 | OAR79 | Fruit ~90% of final size |

### Fruit maturity / ripening (BBCH81–89)
| BBCH | OAR | Meaning |
|---|---|---|
| BBCH81 | OAR80 | Beginning of ripening; first cultivar-specific colour |
| BBCH85 | OAR81 | Advanced ripening; colour intensifying |
| BBCH87 | OAR82 | **Fruit ripe for picking** |
| BBCH89 | OAR83 | Fruit ripe for consumption; typical taste and firmness |

### Senescence / beginning of dormancy (BBCH91–99)
| BBCH | OAR | Meaning |
|---|---|---|
| BBCH91 | OAR90 | Shoot growth completed; terminal bud developed; foliage still fully green |
| BBCH92 | OAR91 | Leaves begin to discolour |
| BBCH93 | OAR92 | Beginning of leaf fall |
| BBCH95 | OAR93 | 50% of leaves discoloured |
| BBCH97 | OAR94 | All leaves fallen |
| BBCH99 | OAR95 | Harvested product |

---

# GROUP A: ANNUAL PHENOLOGY (OAR) — short-term scope

### Dormancy (BBCH00)
- **OAR00** Dormancy – General: "Dormancy", "Dormant period", "Tree dormant", "No visible growth", "Winter rest", "Leaf fall complete", "Tree bare", "Dormant pruning", "Dormant", "Dormancy period"
- **OAR00-00** Para-dormancy: "Para-dormancy", "Correlative inhibition", "Apical dominance", "Growth inhibited by other organs"
- **OAR00-01** Endo-dormancy: "Endodormancy", "Physiological dormancy", "Chilling requirement", "Chill units", "Winter rest", "Bud not responsive"
- **OAR00-02** Eco-dormancy: "Eco-dormancy", "Environment-limited growth", "Temperature limited", "Heat requirement", "Dormant due to cold"

### Bud development / bud break (BBCH01–09)
- **OAR01** Beginning of leaf bud swelling: "Bud swell", "Silver tip", "Swollen buds", "Bud scales separating", "Beginning of leaf bud swelling", "Terminal bud swell", "Delayed dormant", "Budswell"
- **OAR02** End of leaf bud swelling: "End of leaf bud swelling", "Bud scales light coloured", "Swelling complete"
- **OAR03** Beginning of bud break: "Green tip", "Beginning of bud break", "First green leaf tips just visible", "0.25-inch green", "Quarter-inch green"
- **OAR04** Bud break: "Bud break", "Green leaf tips about 5 mm above bud scales", "BBCH 09", "Budbreak", "Dormant bud break"
- **OAR01–04** General: "Bud development", "Bud swell period", "Bud break progression", "Green tip stage", "Delayed dormant", "Budswell/green tip", "Green tip to half-inch green", "1/2-inch green", "Half-inch green", "0.5-inch green"

### Leaf development (BBCH10–19)
- **OAR10** Mouse-ear / early leafing: "Mouse-ear", "Green leaf tips 10 mm above bud scales", "first leaves separating", "Mouse ear"
- **OAR11** First leaves unfolded: "First leaves unfolded"
- **OAR12** More leaves unfolded: "More leaves unfolded", "not yet at full size"
- **OAR13** Leaves fully expanded: "First leaves fully expanded", "Leaves fully expanded"
- **OAR10–13** General: "Leafing", "Leaf development", "Leaf expansion", "Canopy expansion", "Spurburst", "Spur burst"

### Shoot development (BBCH31–39)
- **OAR30** Beginning of shoot growth: "Beginning of shoot growth", "axes of developing shoots visible"
- **OAR32** Shoots ~20% of final length
- **OAR33** Shoots ~30% of final length
- **OAR34** Shoots ~40% of final length
- **OAR35** Shoots ~50% of final length
- **OAR36** Shoots ~60% of final length
- **OAR37** Shoots ~70% of final length
- **OAR38** Shoots ~80% of final length
- **OAR39** Shoots ~90% of final length
- **OAR30–39** General: "Shoot growth", "Shoot elongation", "New shoots"

### Inflorescence emergence (BBCH51–59)
- **OAR40** Inflorescence buds swelling: "Inflorescence buds swelling", "floral buds swelling", "bud scales elongated", "light coloured patches", "Green cluster"
- **OAR41** End of bud swelling: "End of bud swelling", "light coloured bud scales visible", "parts densely covered by hairs"
- **OAR42** Bud burst: "Bud burst", "green leaf tips enclosing flowers visible"
- **OAR43** Mouse-ear from inflorescence bud: "green leaf tips 10 mm above bud scales", "first leaves separating", "Flower buds visible"
- **OAR44** Flower buds visible, still closed: "Flower buds visible", "still closed", "White bud"
- **OAR45** Green bud / tight cluster: "Green bud stage", "single flowers separating", "still closed", "Green bud", "Bud separation", "Tight cluster"
- **OAR46** Pink bud: "Pink bud stage", "flower petals elongating", "sepals slightly open", "petals just visible", "Pink", "Pink bud"
- **OAR47** Hollow ball: "Most flowers with petals forming a hollow ball", "hollow ball", "Popcorn"
- **OAR40–47** General: "Inflorescence emergence", "flower bud swelling", "green bud", "pink bud", "hollow ball", "Green cluster", "Tight cluster to pink", "Prepink", "Pre-pink", "Prebloom", "Pre-bloom"

### Flowering (BBCH60–69)
- **OAR50** First flowers open: "First flower open", "First flowers open", "start bloom"
- **OAR50-00** Pollination: "Pollination", "pollen transfer", "compatible pollen", "stigma receptive", "pollinisers", "pollinizers"
- **OAR50-01** Fertilization: "effective pollination period", "EPP", "pollen tube", "pollen tube growth", "zygote", "ovule fertilised", "ovule fertilization"
- **OAR50-02** Fruit set: "Fruit set"
<!-- OAR50-02 "Fruit set" was added here on 2026-07-17 (卷一 Entry 251) from The Seed's own
     model, and REMOVED the same day (卷二 007). Two reasons, both measured:
       1. It collided with OAR70, which already lists "Fruit set" as a trigger — the same
          phrase naming two codes in different bands.
       2. A hyphen sub-stage collapses to its PARENT POINT in decision_coverage's CODE regex
          (OAR50-02 -> OAR50 = "first flowers open"). So everything it caught was scored at
          first flower. It had already mis-staged five real metamitron / Brevis thinning
          fragments — thinning is applied at 10-12 mm fruitlet, a month after OAR50.
     Fruit set stays where the spec already had it: OAR70 (trigger "Fruit set"), with OAR71
     for the fruit-fall-after-flowering drop. Pollination (OAR50-00) and fertilisation
     (OAR50-01) remain: they genuinely occur inside the flowering band. -->

- **OAR51** Beginning of flowering, ~10% of flowers open: "Beginning of flowering", "about 10% of flowers open", "10% bloom", "King bloom", "Early king bloom"
- **OAR52** ~20% of flowers open: "About 20% of flowers open", "20% bloom"
- **OAR53** ~30% of flowers open: "About 30% of flowers open", "30% bloom", "20-30% bloom"
- **OAR54** ~40% of flowers open: "About 40% of flowers open", "40% bloom"
- **OAR55** Full flowering / anthesis: "Full flowering", "Full bloom", "anthesis", "at least 50% flowers open", "first petals falling"
- **OAR57** Flowers fading: "Flowers fading", "majority petals fallen", "Early petal fall"
- **OAR59** End flowering / petals fallen: "End of flowering", "all petals fallen", "petal fall complete", "Complete petal fall", "Petal fall", "Petal-fall", "Late petal fall"
- **OAR50–59** General: "Flowering", "Bloom", "King bloom", "Full bloom", "Pollination", "Bees", "During bloom", "Early bloom", "80-100% bloom", "Rat-tail bloom", "Late rat-tail bloom", "Late bloom to early petal fall"
> **"Petal fall" is OAR59** (曹, 2026-07-28 — the RULING is unchanged; only the code NUMBER has
> moved, twice: Amendment 2026-09-04 made it `OAR57`, Amendment 2026-09-28 moved it back to
> `OAR59`). It sat only on the band line until
> then, and a band line folds onto its BASE — so every "petal fall" sentence in the corpus was
> resolving to **OAR50, "first flowers open"**: the opposite end of bloom, and the end that
> thinning and PGR timing hang on. Measured at the time of the change: 213 fragments say
> "petal fall", 183 of them unstaged, and **all 183 would have been coded OAR50**. Moved to
> OAR59 here. The phrase `Early petal fall` stays on OAR57 (flowers fading) — it is the earlier
> event, correctly placed. The span `Late bloom to early petal fall` stays on the band line
> because it names a range, not a point.
>
> **Editing note for whoever changes this file next:** `tools/build_stage_triggers.py` harvests
> *every double-quoted string on any line carrying a bold `**CODE**`*. So in prose, name a phrase
> in backticks, never in double quotes — a quoted example on a code-bearing line silently becomes
> a real trigger. A draft of this section did exactly that and made the calendar word `Spring` an
> NDG00 trigger.

### Flower bud formation for next season (OAR extension)
- **OAR60** Flower induction: "Flower induction"
- **OAR61** Flower initiation: "Flower initiation"
- **OAR62** Bud differentiation: "Bud differentiation", "floral bud differentiation"
- **OAR60–62** General: "flower bud formation for next season", "next season flower buds"

### Fruit development (BBCH71–79)
- **OAR70** Fruit development – General: "Fruit growth", "Fruit development", "Fruit sizing", "summer growth"
- **OAR70-00** Cell division: "Cell division"
- **OAR70-01** Cell enlargement: "Cell enlargement"
- **OAR71** ≤10 mm / fruit fall after flowering: "Fruit size up to 10 mm", "fruit fall after flowering", "early fruit", "7-10 days after complete petal fall", "7 to 10 days after complete petal fall", "8-10 mm fruit diameter", "8 to 10 mm fruit diameter"
- **OAR72** ≤20 mm: "Fruit size up to 20 mm"
- **OAR73** Second fruit fall: "Second fruit fall"
- **OAR74** ≤40 mm; T-stage: "Fruit diameter up to 40 mm", "fruit erect", "T-stage", "underside of fruit and stalk forming a T"
- **OAR75** Fruit ~50% of final size: "Fruit about half final size", "fruit about 50% final size"
- **OAR76** Fruit ~60% of final size
- **OAR77** Fruit ~70% of final size
- **OAR78** Fruit ~80% of final size
- **OAR79** Fruit ~90% of final size
- **OAR70–79** General: "fruit diameter", "fruit size", "fruit growth", "fruit weight", "fruit set and growth", "cell division period", "thinning period", "Fruitlets", "June drop", "After petal fall", "7-10 days after petal fall", "7 to 10 days after petal fall", "9 mm and larger fruit", "18-30 mm fruit", "18 to 30 mm fruit", "Mid season", "Mid-season", "Late summer", "fruit enlargement", "fruit expansion", "fruitlet size", "fruitlet diameter", "fruit development"
> **The cover-spray counter is NOT a trigger here any more** (2026-07-29). Twelve phrases —
> `Covers`, `Cover sprays`, `First`…`Fourth cover`, `Third and fourth covers`,
> `Fifth, sixth, and later covers`, `Late petal fall through fourth cover`,
> `Petal fall to first cover`, `Petal fall to second cover`, `Second cover and later sprays` —
> sat on this line, and `First`…`Fourth cover` also sat on OAR71–74 above, in **direct
> contradiction of Amendment 065 below**, which says on this same page that mapping the counter
> onto an OAR code *would be a fabrication*. The band it names is still OAR70 and is still
> assigned — but by the **anchor rule**, not by a trigger, exactly as DAFB is (see the amendment's
> band table). Making it an anchor also fixes what the literal strings could never reach:
> `fifth cover` onward, and the singular `cover spray` (the matcher only ever *appends* an `s`,
> so the trigger `Cover sprays` never matched the prose *a cover spray*). The **ordinal** now
> travels on its own ruler
> in `context.timing`, so first cover and fourth cover stop being indistinguishable.
> **Fruit size IS the fruit-development period** (曹, 2026-07-28: *"for talking fruit size it
> should be assigned to OAR70-79 as they are fruit development period"*). `fruit diameter` /
> `fruit size` / `fruit growth` / `fruit weight` were already here; `fruit enlargement`,
> `fruit expansion`, `fruitlet size`, `fruitlet diameter` and `fruit development` are added
> because the corpus states it those ways too and 18 such fragments could not be coded.
> Note this does NOT contradict Amendment 065's "fruit diameter is a different ruler": the
> **numeric value** ("thin at 10–15 mm") still travels on its own ruler in `context.timing`;
> what is being coded is that the tree is in the fruit-development band at all.
>
> **Refinement (曹, 2026-08-05): *"fruit weight if harvest then harvest or fruit development
> period."*** A fruit-weight / fruit-size measurement is coded by **WHEN IT WAS TAKEN**, and the
> sentence has to say: measured **at harvest / at picking** → the harvest band (OAR80–83, normally
> OAR82); otherwise → **OAR70**, the fruit-development band. So the rule above is unchanged as a
> default and gains its one exception. The question this settles was raised by a judging agent, not
> invented here: a treatment table reading `50% cluster leaf removal resulted in a fruit weight of
> 259.2 g/Fruit` carries **no timing at all**, and the agent abstained on nine such rows rather than
> code them off the words `fruit weight`. Under this refinement those nine are OAR70 — they state no
> harvest, so they sit in the default band — while a row saying `increased fruit size by 9% at
> harvest` is OAR82. **Do not read "the study ended at harvest" into a row that does not say so**;
> the code follows the sentence, not the experiment's calendar.

### Maturation / harvest (BBCH81–89)
- **OAR80** Beginning ripening: "Beginning of ripening", "first cultivar-specific colour", "colour break", "color break", "Preharvest", "Pre-harvest"
- **OAR81** Advanced ripening: "Advanced ripening", "increase in intensity of cultivar-specific colour"
- **OAR82** Ripe for picking / harvest window: "Fruit ripe for picking", "Harvest", "Picking", "Harvest window", "Maturity testing", "Binning"
- **OAR83** Ripe for consumption: "Fruit ripe for consumption", "typical taste", "typical firmness", "Ripe for consumption"
- **OAR82-01** Post-harvest handling / storage: "Postharvest", "Post-harvest", "After harvest", "Post harvest", "in storage", "storage life", "cold storage", "controlled atmosphere storage", "CA storage", "air storage", "shelf life"
> **Post-handling is NOT in the OAR tree, and it is placed after harvest** (曹, 2026-08-05:
> 「储藏后测的算 post handling 其實是不在 OAR tree 裡了 但是可以 在harvest 後 OAR82-post harvest」).
> The tree's annual reproductive cycle ends at the fruit; what happens to the picked fruit in a
> store is a different axis. But the KB still has to file it somewhere, and *after harvest* is the
> true relation — so it is a **HYPHEN sub-stage of OAR82**, which `lib/stage_codes.py` collapses to
> its parent for every overlap test. That is the whole point: a post-storage measurement answers a
> harvest-window question, and never pretends to be its own phase.
>
> **This replaces the previous NOTE** ("Storage / Post-harvest handling are operations … should not
> force the stage"), which gave them no home at all, and it moves three trigger phrases OFF the
> `OAR90–95 General` line below. **That line was a real miscoding, and it was measured, not
> suspected:** of 1,669 fragments carrying `OAR90` — *"Shoot growth completed; terminal bud
> developed; foliage still fully green"* — **1,468 (88%) were established by `Postharvest` /
> `Post-harvest` / `After harvest` alone**, and only 201 by an actual senescence phrase. Post-harvest
> handling is not leaf senescence; the two only shared a calendar.
>
> ⚠ **Those 1,468 already-stored codes are NOT changed by this edit** (rule 3 — nothing is deleted,
> and a trigger table governs what is admitted next, not what is already in the store). They need
> their own re-judgement pass through `tools/stage_tag.py`, which DISPUTES rather than removes.

### Senescence / beginning dormancy (BBCH91–99)
- **OAR90** Shoot growth completed: "Shoot growth completed", "terminal bud developed", "foliage still fully green"
- **OAR91** Leaves begin to discolour: "Leaves begin to discolour", "leaf discolouration", "Leaves begin to discolor", "Leaf discolor"
- **OAR92** Beginning leaf fall: "Beginning of leaf fall", "leaf fall begins", "Leaf fall"
- **OAR93** 50% leaves discoloured: "50% leaves discoloured"
- **OAR94** All leaves fallen: "All leaves fallen"
- **OAR95** Harvested product: "Harvested product"
- **OAR90–95** General: "Senescence", "Leaf yellowing", "Leaf drop", "Pre-dormancy"
> `Postharvest` / `Post-harvest` / `After harvest` were removed from this line on 2026-08-05 and now
> establish `OAR82-01` instead — see the ruling above the senescence block. They were establishing
> 88% of every `OAR90` in the store, on a code that means the foliage is still fully green.

---

# GROUP B: ORCHARD DEVELOPMENT (ODG) — long-term scope
Commercial orchard life cycle.

- **ODG00** Tree planting / establishment: "ODG00", "Tree planting", "Planting", "Site preparation", "Row orientation", "Tree density", "Bench grafting", "Rootstock", "Scion"
- **ODG01** Young tree: "ODG01", "Young tree", "Establishment phase", "Non-bearing", "Canopy filling", "Vegetative growth", "Tree training"
- **ODG02** Tree maturity / reproductive stage: "ODG02", "Mature orchard", "Full production", "Stable yield", "Canopy maintenance", "Crop load management", "Light interception", "LAI"
- **ODG03** End of productive life: "ODG03", "End of productive life", "Orchard decline", "Block decline", "Yield reduction", "Rejuvenation", "Orchard removal", "Tree removal", "Replanting"
> **`"Decline"` removed as a bare trigger; ODG03 means the ORCHARD is approaching its end**
> (曹, 2026-07-28: *"ODG03 means orchard decline means orchard approach to end。you cannot simply
> match the decline word to map stage"*). Measured at the time: **90 of the 117 ODG03 codes in the
> store (77%) came from the bare word `decline`, and every one was wrong** — "growth declines",
> "starch content continues to decline", "the temperature below which growth ceases". None was
> about a block reaching the end of its productive life. Bare `Decline` is deleted; the surviving
> triggers all name the orchard-scale event. The ODG03 admission test below is what enforces the
> rest: the thing declining must be the **block's productive capacity over years**, not a rate, a
> curve or a measurement inside one season.

---

# GROUP C: BIOLOGICAL AGE (NDG) — long-term scope
Natural environment life cycle.

- **NDG00** Seed germination: "NDG00", "Seed", "Seed germination", "Germination", "Cotyledon emergence", "cotyledons emerge", "seedling emergence", "sowing", "seeds are sown", "seed stratification", "stratified seed"
- **NDG01** Juvenile period: "NDG01", "Juvenile", "Juvenile period", "Juvenile phase", "Seedling", "Vegetative only", "No flowering", "Rapid vegetative growth"
> **Two trigger moves, 2026-07-28, measured** — see the Axis admission protocol below for why.
> **`"Seedling"` moved NDG00 → NDG01.** A tree is a seedling for the *whole* juvenile phase, so
> the word names the phase, not the germination event. It was awarding NDG00 to 106 of the 142
> NDG00 candidates in the store, nearly all of them breeding-timeline and phase-change prose.
> NDG00 now needs a germination/emergence word.
> **`"First leaves"` removed from NDG00.** It collided head-on with **OAR11 "First leaves
> unfolded"** — annual leaf-out, a different axis entirely. `"Cotyledon emergence"` /
> `"cotyledons emerge"` carry the NDG00 sense without the collision.
> **Sowing added to NDG00.** The corpus states the germination event as *"After stratification,
> apple seeds are sown at about 2 cm depth"* — no germination word at all — so a genuine NDG00
> fact had no trigger and could not be coded. `sowing` / `seeds are sown` / `seed stratification`
> / `stratified seed` close that. Note **`"Seedling rootstock"` is NOT NDG00**: a seedling
> rootstock is grafting material selected at planting, so it is ODG00. Seven of the nine NDG00
> codes in the store were exactly that mistake, and two more were the grass/clover line item
> `Seed @ $300` in an orchard-floor cost table — the bare-word trap again.
- **NDG02** Transition period (adult vegetative / maturation): "NDG02", "Transition period", "Adult vegetative phase", "First flowering ability", "Flower bud initiation", "Reduced vegetative growth"
> **`"Adult vegetative phase"` added** (曹, 2026-07-30: *Zhang says "adult vegetative phase" 8 times
> need inside our NDG*). The phrase was already in this stage's own NAME, in the parentheses above,
> and was not one of its triggers — so **NDG02 held zero fragments even after the paper that DEFINES
> it was extracted** (Zhang 2006, 80 fragments, node 77–122 + phlorizin). The source says
> `adult vegetative phase` eight times and `Transition period` not once. Nothing was dropped either:
> no candidate was ever proposed, so `registry/dropped_stages.jsonl` was structurally blind to it —
> rule 7's capture net records a REFUSED code, never an unasked one, and a stage reading 0 looks
> identical either way. Measured before adding: **24 fragments** in the whole store carry the phrase
> in their establishing evidence (23 Zhang, 1 Kotoda 2021), so the phrase is specific, not a bare-word
> trap. `phase change` was considered and REJECTED as a trigger — it appears 16 times in that one
> paper but names the whole juvenile→adult transition, spanning NDG01/02/03, and as a bare trigger
> would repeat the `Seedling` failure that awarded NDG00 to 106 of 142 candidates.
- **NDG03** Reproductive phase / adult period: "NDG03", "Reproductive phase", "Regular flowering", "Fruit-bearing", "Stable reproduction"
- **NDG04** Aging: "NDG04", "Aging", "Biological senescence", "Declining vigor", "Reduced growth rate"

---

# Axis admission protocol (曹, 2026-07-28) — WHICH AXIS, before which code

**Binding. Adds no new stage code.** Everything above is a *vocabulary*: it says which phrases
name which code. This section says **what kind of content is allowed onto each axis at all** —
and it exists because the vocabulary alone measured badly. At the time of writing, running the
trigger table over the unstaged store proposed **NDG00 for 142 fragments, of which only 10
(7.0%) were about a seed germinating**. 15 were a *fungus* germinating — apple scab, powdery
mildew, *Penicillium* in cold storage. A keyword cannot tell those apart. A rule can.

**A trigger match is a CANDIDATE, not an assignment.** Every candidate must additionally pass
its family's admission test below. A candidate that fails is dropped with its reason, exactly as
rule 7 requires — and the drop is queued to `registry/dropped_stages.jsonl`, never lost.

## The three tests

Each axis is defined by a **subject**, a **clock**, and a **property**. All three must hold.

| axis | SUBJECT — what the sentence is about | CLOCK — the timescale it runs on | PROPERTY — what is being asserted |
|---|---|---|---|
| **NDG** | the apple tree as a **seed-grown individual** (seedling, own-rooted, breeding progeny), or the phase itself (juvenility, phase change, maturation, rejuvenation) | **years from germination**, or **node number** | **developmental competence** — can it flower, can it root — and the morphology/biochemistry marking a phase |
| **ODG** | the **grafted tree, block or orchard** as a planted enterprise | **years since planting** | the orchard's productive state — establishment, canopy filling, full production, decline |
| **OAR** | the tree **within one season**, nested inside ODG02 "Mature Tree" | **within-season phenology** | a visible annual event or the tissue state at that event |

## Why NDG carries no management

The natural life cycle has **no operations**. In 曹's own model the natural axis has a Timing,
Observation and Key-Measurement column and **no Suggested-Operation column at all**; only the
orchard axis has one. So **a management action is evidence AGAINST NDG.** A sentence telling a
grower to *do* something is ODG or OAR, whatever words it uses.

## Per-code discriminators for NDG

These are the markers 曹's own model records for each stage, and they are what the code must
actually be about — not merely near.

| code | admits | its own markers |
|---|---|---|
| **NDG00** Seed germination | the germination **event** and emergence — sowing, stratification, cotyledons emerging | environment, soil pH, soil moisture, temperature; timing *Spring* (northern; a calendar word, never a trigger — CLAUDE.md's inverted-calendar rule) |
| **NDG01** Juvenile period | germination → first bloom; the **inability to flower** | 4–8 years, up to 12; ability to initiate adventitious roots; thorns; wide angle between side shoots and stem; small, narrow, sharply-serrated leaves with relatively large cells; **node number ≤ 77**; rapid vegetative growth |
| **NDG02** Transition / adult vegetative / maturation | **attaining** the ability to flower while juvenile signs persist; flower bud formed | **node number 77–122**; phlorizin present in buds; reduced vegetative growth |
| **NDG03** Reproductive / adult phase | continuous flowering **without artificial stimulation**; fruit-bearing and vegetative shoots both produced | **node number > 122**; myricitrin disappears from the bark; caffeic acid absent in above-ground tissue |
| **NDG04** Aging | beyond the peak fruit-production years; general deterioration | vigour declines; increased susceptibility to adverse conditions; branching structure becomes complex; apical dominance of leaders decreases; slow growth rate; terminal growing points increase |

## Exclusions — each one a measured trap

Same family as the **Pink / Pink Lady** caution and CLAUDE.md rule 8's `labor`/`laboratory`.

- **Unqualified "Germination" is NOT NDG00 when the thing germinating is not an apple seed.**
  Spores, conidia, ascospores, pollen tubes, pathogens, weeds. 15 of 142 candidates, all in
  `disease-management`. The subject test is what catches this.
- **"Seedling" alone is NDG01, not NDG00** — a tree is a seedling for the whole juvenile phase.
- **"Seed" as fruit anatomy is OAR70, never NDG00** — seed count per fruit, seed number driving
  fruit set, seed-to-flesh ratio. That seed is inside a fruit, not in the ground. (The bare word
  is already blocked from establishing; the rule is stated because the temptation recurs.)
- **"First leaves" collides with OAR11 "First leaves unfolded."** Annual leaf-out is OAR10–13;
  NDG00 is cotyledon emergence. Removed from NDG00 for this reason.
- **"Flower bud initiation" (NDG02) collides with OAR61 "Flower initiation."** Annual return
  bloom is OAR60–62; NDG02 is the once-in-a-lifetime acquisition of flowering competence.
- **"Vegetative growth" sits on both NDG01 and ODG01.** Ambiguous alone; the **clock** decides.
- **A young GRAFTED orchard tree is ODG01; a JUVENILE SEEDLING is NDG01** (曹, 2026-07-28).
  Both are loosely "young". The graft and the clock separate them: a grafted tree carries the
  scion's adult phase from day one and is timed from *planting*, so it is never NDG01.
- **"Rejuvenation" is on ODG03**, where it means cutting an old orchard back. Only use NDG for
  rejuvenation when the sentence means reversal of *ontogenetic* phase.

## Per-code discriminator for ODG03 — what "decline" has to be declining

曹, 2026-07-28: *"ODG03 means orchard decline means orchard approach to end。you cannot simply
match the decline word to map stage."* This is the ODG axis's version of the NDG00 failure, and it
measured worse: **90 of 117 ODG03 codes came from the bare word `decline`, all of them wrong.**

**ODG03 admits only when the thing in decline is the BLOCK'S PRODUCTIVE CAPACITY, over years.**
The subject must be the orchard, block or planting; the clock must be the planting's lifetime.

| admits | does NOT admit |
|---|---|
| the block is old and coming out — orchard/tree removal, replanting, grubbing | a **rate** declining inside one season — "growth declines above 30 °C" |
| yield falling year on year to the point of replacement | a **measured curve** falling — "starch content continues to decline" |
| rejuvenation pruning of an aged block | a **threshold** below which something ceases — "the temperature below which growth ceases" |
| "end of productive life", "past its economic life" | vigour/growth declining as a treatment response |

A useful test: if the sentence would still be true of a **healthy young block on a bad afternoon**,
it is not ODG03.

---

## The four metadata dimensions (4D) + context

Every extracted fact should be typed on these axes. Comprehensiveness is measured over
the **cube**, not over topics alone.

| Dimension | Question it answers |
|---|---|
| **Timing** | *When* — stage, date, degree-days, days-after-full-bloom |
| **Observation** | *What you see* — symptoms, visual cues, qualitative field signs |
| **Measurement** | *What you record* — value + unit + method (mm, ppm, °Brix, kg/ha, N) |
| **Management** | *What you do* — the action, rate, target, decision rule |

**Context** qualifies every one of the above:
- **cultivar** — a rate for Gala is not a rate for Honeycrisp
- **region** — a spray window in Victoria is not one in Washington

A fact without context is not portable, and a KB of context-free facts is not
comprehensive no matter how large it is.

---

## Amendment (Entry 065) — timing has more than one ruler; the cover-counter is not a stage

**Adds NO new stage code.** This section records a finding originally written up in
`SOURCE_TRIANGULATION.md`. The OAR/ODG/NDG skeleton above is unchanged; per 曹's ownership of this
file, any *new code* remains 曹's call.

> **Two pointer corrections, 2026-07-28.** This section used to cite `spec/FACT_SCHEMA.md` §6 and
> `spec/SOURCE_TRIANGULATION.md` for the fields that carry the other rulers. **Both files were
> retired to `_deprecated/` on 2026-07-28** (曹) — the fact layer they belong to is gone. And the
> fields they specified — `timing_basis`, `timing_value`, `management_clock` — were **never
> implemented**: zero references in `lib/`, `pipeline/`, `tools/`, and zero fragments carrying one.
> What actually implements this amendment is **`context.timing`** on the fragment
> (`lib/extract_grounding.py:extract_timing`), carrying `{anchor_type, value}`.
>
> > **Correction, 2026-07-29 — that block said the counter was DISCARDED. It was being
> > FABRICATED, which is worse, and this file was doing it.** The sentence above used to end
> > "The cover-spray counter has no implementation at all and is currently discarded — the outcome
> > this amendment said was unacceptable", with a hand-typed scale of 26 fragments / 9 unstaged.
> > Both halves were wrong. The trigger table 200 lines above listed twelve cover phrases, and
> > `First`…`Fourth cover` additionally as point codes OAR71–74, so the counter was not being
> > dropped — it was being written into the tree-state ruler on nearly every fragment that named
> > it, which is the fabrication this amendment forbids in its own next paragraph. **A rule that
> > contradicts the vocabulary on the same page is not a rule; the vocabulary wins.** Fixed
> > 2026-07-29: the cover phrases are gone from the trigger table, the band comes from the anchor
> > rule (see the band table below), and the ordinal is carried as `anchor_type: cover_spray`.
> > The hand-typed scale is not replaced with another hand-typed number — run
> > `tools/stage_relation_audit.py` and read **§B2 `context.timing` on the fragment**, which is the
> > live per-ruler fragment count including the cover ordinals. (§B2 was added the same day: the
> > audit's existing anchor-type section merges in LLM-invented claim keys and cannot answer "how
> > much of the corpus is timed on ruler X", so this pointer would have been the next rotted one.)
>
> `extract_timing`'s anchor vocabulary is DAFB / fruit-diameter / degree-days / **cover_spray** /
> calendar. Of the six rulers listed below, **`% bloom` and shoot length still have no anchor
> type**, and degree-days has an anchor but **no band rule** — the value is captured and the stage
> axis stays blind. Recorded, not fixed.

Three of the seven extension guides state, independently, that a real spray and horticulture
programme **cannot be run off a phenological stage code alone.** They time actions on six
rulers in parallel:

| ruler | example from the guides | expressible as an OAR code? |
|---|---|---|
| phenological stage | "at petal fall" | ✅ OAR59 |
| **fruit diameter (mm)** | "thin at 10–15 mm" — one guide says explicitly this beats days-after-bloom | ❌ |
| **days after full bloom** | "calcium from 45 DAFB" | ❌ |
| **% bloom** | "at 80% bloom" | ❌ |
| **shoot length** | "first vigour-PGR at 1–3 in of new growth" | ❌ |
| **degree-days from a biofix** | "egg hatch at ~110 CDD from biofix" | ❌ |
| **the cover-spray counter** | "first cover", "third cover" | ❌ — and it is a *management convention*, not a tree state |

> The ❌ column is the ORIGINAL finding and is read against a **point** code. Four of these rulers
> now admit a **band** through the anchor rule — DAFB, flowering wording, fruit diameter and (from
> 2026-07-29) the cover counter. Read this table together with the Amendment-to-the-amendment
> below; do not read a ❌ here as "code nothing".

The cover counter is a **trap for the ingester.** Rule 8 (never conclude from a raw grep) has a
sibling here: **rule 7 — never guess a stage code.** A phrase like `third cover` encodes when the
grower last sprayed, not what the tree is doing; mapping it onto a **point** code would be a
*fabrication*. But half the timing content in a spray guide is filed on it, so it cannot simply be
discarded either. Both halves are now honoured: the band is inferred, the ordinal is kept, and no
point code is invented.

**Resolution (schema, not new codes).** A timed fact records *which ruler* it uses in
`context.timing = {anchor_type, value}`. When the ruler is the cover counter the anchor is
`{anchor_type: cover_spray, value: 3}`. A fact keyed to fruit diameter or degree-days is likewise
stored on its own ruler; it *may* additionally carry an OAR code when the sentence gives
independent stage evidence, but the diameter/DD/cover value is never coerced into one.

> **As originally written this paragraph specified `timing_basis` + `timing_value` (FACT_SCHEMA
> §6.2) and `management_clock`, with `stage_codes` staying `[]`. None of those three fields was
> ever implemented** — zero references in `lib/`, `pipeline/`, `tools/`, zero rows in data — and
> FACT_SCHEMA itself was retired to `_deprecated/` on 2026-07-28. Rewritten 2026-07-29 to describe
> `context.timing`, which is what exists. The `stage_codes: []` clause is superseded by the
> Amendment-to-the-amendment below: **the value is not coerced, but the band is inferred** — 曹's
> own distinction, and it applies to the cover counter for the same reason it applies to DAFB.
> ⚠ `context.timing` is currently **write-only**: no scoring, matching or retrieval path reads it
> (`decision_coverage`, `claim_coverage`, `build_claim_index`, `rag/*` all read the *facet* named
> `timing`, a different object). Capturing the ruler is not yet the same as being able to use it.

This is why the corpus could hold 630 mentions of "petal fall" and code zero of them OAR59 (the code
was `OAR59` when measured, `OAR57` between 2026-09-04 and 2026-09-28, and `OAR59` again since): the
sources often time petal-fall actions by *fruit diameter or cover number*, and an honest coder
left them un-staged rather than guess. The fix is to record the ruler they *did* use, not to
invent the one they didn't.

### Amendment to the amendment (曹, 2026-07-28) — an anchor still tells you the BAND

The rule above was read too strictly and became a reason to code nothing. 曹's correction:

> *"DAFB normally should also be placed under fruit development period … but for time like
> `harvested 135-150 DAFB`, it should be staged OAR82 (as it references the harvest window).
> When mentioning flower just put broad in OAR50-59 flowering period. Flowering dates should
> under OAR50-59."*

**The distinction that was missing: the VALUE and the BAND are different questions.** Saying
"45 DAFB" does not tell you a point code, and coercing it into one is still forbidden. But it
does tell you the tree is **in fruit development** — an apple 45 days after full bloom is not
dormant. So:

| what the sentence says | code | why |
|---|---|---|
| a DAFB anchor, no harvest context — `calcium from 45 DAFB` | **OAR70** (fruit-development band) | days after bloom *are* the fruit-development period |
| a DAFB anchor tied to harvest — `harvested 135-150 DAFB` | **OAR82** | the anchor is naming the **harvest window**, not fruit growth |
| any flower / bloom / flowering wording, including a flowering **date** | **OAR50** (flowering band) | 曹: put it broad in the flowering period |
| a cover-spray counter — `third cover`, `cover spray` (2026-07-29) | **OAR70** (fruit-development band) | covers run from petal fall through fruit development, so the BAND is real; the *ordinal* is a management clock and is never coerced into a point code |

> **The first two examples above were live triggers until 2026-07-29.** They were written in
> double quotes on a row carrying a bold code, and `tools/build_stage_triggers.py` harvests every
> double-quoted string on any such line — so `calcium from 45 DAFB` became a literal OAR70 trigger
> and `harvested 135–150 DAFB` a literal OAR82 one (the latter with an EN DASH, so it could never
> match anything, forever). This is exactly the trap this file documents in the OAR50–59 editing
> note. Both are now in backticks. **When you edit this file, name a phrase in backticks unless
> you mean it to become a trigger.**

`context.timing` still records the anchor and its number, exactly as before — **the value is not
coerced, the band is inferred.** The reference-anchor rule (a phrase behind
`following` / `after` / `N years from` is a reference event, not this claim's own stage) still
applies to every OTHER code; these four are the authored exceptions, because here the anchor *is*
the stage information.

---

## How the ruler USES a stage (曹 2026-07-21) — derived from evidence, not a gate

Extraction already grounds a fragment's `stage_codes` in the fragment's OWN words
(`rebuild_stage_codes` / `structured_extract.ground_stage`, rule 7). The **ruler**
(`tools/decision_coverage.py`) now honours that instead of overriding it:

- A decision declares its phenology as **role-tagged `windows`** — `{role: management|risk|
  monitoring|observation, stages: [...]}` — or the legacy single `stage_window` (read as one
  `management` window). A decision may carry **several** windows (a *risk* window when a hazard
  occurs, a *management* window when the grower acts).
- The declared stages are **advisory**, not a filter. `evaluate()` DERIVES the operative
  window from the decision's own collected fragments (the on-topic evidence's `stage_codes`) and
  scopes the reasoning links to that. A fact is **no longer discarded because it misses the
  authored window** — the authored answer can be wrong (曹: 假設的答案也有可能是錯的).
- The **stage link** passes when the fragments derive a stage at all (or the knowledge is
  legitimately stage-less). A declared window the evidence does NOT back is reported as
  `stage_mismatch` — a signal that the window may be wrong or a role's evidence is missing —
  never a silent discard.
- **Stage no longer duplicates the `timing` facet.** `timing` is retired as a separately-required
  facet (it was required on 87 decisions, all 87 of which also carried a window); the stage link
  IS the "when" check. `timing` is still used for region-validity (northern-hemisphere timing
  must not silently transfer).

The role vocabulary mirrors `ROLE_FACETS` in `tools/decision_coverage.py`; `tools/validate_
decisions.py` validates `windows` (role enum + real stage codes) and accepts either schema.

---

## Appendix — reading The Seed manual safely (曹, 2026-07-28)

`The Seed: The Manual Digital Apple Lifecycle` is 曹's own hand-verified lifecycle model, and the
Axis admission protocol above is distilled from it. But **its stage NUMBERS are not this file's
numbers**, and they overlap enough to be dangerous: the same code string exists on both sides
meaning different stages, so a naive join shifts records by one or two stages without erroring.

**The manual's BBCH annotations are right exactly where its own OAR labels are wrong.** It
describes the pink stage as *"petals elongate and sepals begin to open (BBCH 57)"* — correct —
and labels that row `OAR44`. Here BBCH57 is **OAR46**, and `OAR44` is "flower buds visible, still
closed": two stages earlier, across the pre-bloom spray decision point. Its senescence rows carry
BBCH 92/93/95/97, all correct, under labels OAR90/91/92/93, all one short.

**So: read the manual's BBCH through the crosswalk above. Never copy its OAR number.**

| manual | the manual means | this file | what THIS file means by the manual's number |
|---|---|---|---|
| `OAR43`, `OAR44` | Pink bud | **`OAR46`** | OAR44 = flower buds visible, still closed |
| `OAR45` | Hollow ball | `OAR47` | OAR45 = green bud |
| `OAR57` | End of flowering | **`OAR59`** | ⚠ **THE DIVERGENCE IS BACK.** Amendment 2026-09-04 had adopted the manual's number (`OAR57`); Amendment 2026-09-28 reverted to `OAR59`, so the manual says `OAR57` where we say `OAR59` again. Flowers fading is `OAR57` here, and `OAR56` is retired |
| `OAR50-02` | Fruit set | **`OAR50-02`** | ~~deleted here 2026-07-17 (卷二 007); not admitted 2026-09-04/09-28~~ → **ADMITTED 2026-09-29** (曹), scored as the span `OAR59–70`, so the manual's number now agrees |
| `OAR72` | Second fruit fall | `OAR73` | OAR72 = fruit ≤ 20 mm |
| `OAR79`, `OAR73` | Shoot growth completed | `OAR90` | OAR79 = fruit ~90% of final size |
| `OAR90/91/92/93` | senescence sequence | `OAR91/92/93/94` | whole band shifted +1 |
| `OAR(40-45)`, `OAR(70-79)` … | a band, parenthesis notation | `OAR40–47`, `OAR70–79` | endpoints must be re-derived; `OAR(90-93)` is not even a real BBCH span |
| `OAR(01-04)-BB-09` | bud break | `OAR04` | drop the `-BB-` infix |
| `N-L1-SG/JV/TR/RP/AG` | the natural axis | `NDG00–04` | legacy notation; resolves by `stage_name` |
| `O-L1-PT/YT/MT` | the orchard axis | `ODG00–02` | legacy notation |
| `O-AR-DO-(00)-EC-X` and kin | an older hierarchical scheme | **no resolution** | do not guess one |

Two further cautions for anyone reading the SQL directly: **`app/config/orchard.sql` is entirely
commented out**, as are large parts of the `natural copy N` files — counting commented rows
inflates the assertion set and revives the dead hierarchical scheme; and the manual's `stage`
table contains **duplicate names on different codes** (`OAR43`/`OAR44` both "Pink Bud Stage",
`OAR57`/`OAR59` both "End of Flowering", `OAR79`/`OAR73` both "Shoot Growth Completed").

`lib/seed_manual.py` implements all of this and emits `analysis/seed_manual_stage_map.json`.
It is a **crosswalk only** — it assigns no stage to anything. This file remains the sole
authority for stage assignment.

---

## Amendment (2026-08-25) — a SEASON may establish a stage, as a BAND, by LLM inference

曹, 2026-08-25:「對於對應的 stage 我們 defined 的 stage protocol,注意我們有說不能強行對應,
但現在我們升級了,可以 infer stage by LLM —— 因為那種什麼 spring / middle season 這些都是可以這麼做的。」

**What changed.** "Never force a mapping" stays, and it stays for the reason it was written: a POINT
code asserted from a word that does not establish it is a fabrication the ruler cannot see. What it
never meant is that a seasonal sentence says *nothing*. *"Apply in early spring"* is a real statement
about where the tree is in its cycle. Until now it produced no code at all, because the trigger table
has no entry for a season and no phrase list ever will have a good one — the reading required is
semantic, which is rule 7's own argument for the LLM half.

**So: a season or a relative period may establish a BAND.** The bands, and the reasoning behind each,
are in `spec/prompts/stage_tag.md` rule 3e, which is the operative text — they are not restated here,
because a table copied into two files rots in one of them.

**Four things make this an inference and not the forced mapping it replaces:**

1. **A band, never a point.** The word states a period; the code must state exactly that period and
   no more. Written with an EN DASH (`OAR70–79`) — a hyphen is a sub-stage and narrows to a point.
2. **The season word is quoted.** `matched_surface_form` carries it verbatim, so the inference can be
   audited against the sentence that produced it.
3. **A MONTH is not a season.** October is a different phase of the cycle in Victoria and in Michigan.
   A month is readable only where the fragment's own region is known, and is `medium` at best. A
   season names the same phase in either hemisphere, which is what makes it safe where a month is not.
4. **The gate is unchanged in kind.** `tools/stage_tag.py:admissible_code()` admits a band only when
   BOTH endpoints are real codes on one axis and the low precedes the high; the quote must still pass
   `link_adjudicator.verbatim_ok` against the fragment's own text; only `high` reaches a fragment and
   everything softer goes to `registry/stage_tag_review.jsonl`. The tagger still **UNIONS only** — a
   band can be added, no existing code is removed.

**Why the band is kept rather than collapsed.** `lib/extract_grounding.normalize_code()` resolves a
band label to its base point, which is correct for the extractor and wrong here: collapsing
`OAR03–59` to `OAR03` would assert *bud break* from the word "spring" — precisely the over-claim
this amendment is written to avoid. The store already holds spans (`OAR70–79` ×362, `OAR80–82` ×357,
`OAR50–59` ×310) and `lib/stage_codes.code_range` / `overlaps` read them, so a band needs nothing
downstream to change.

**The prefilter had to change too, or none of this could ever fire.** `stage_tag.py`'s candidate
filter is deliberately about SHAPE and not about stage NAMES; a season word is a time expression, not
a stage name, so `SEASON_SHAPE` joins `ANCHOR_SHAPE` and `PHENO_SHAPE`. A sentence whose only time
word is "spring" was previously never shown to the judge at all.

---

## Amendment 2026-09-04 (曹) — the stage table becomes one table: code · definition · BBCH · indicators

曹 supplied the complete stage table in one piece — *"第一列是我们的 stage code，然后给 stage
definition、BBCH 对齐、manual/time indicators 对应"* — and it does three things at once: it
**renumbers** two blocks so our codes stop running behind their BBCH, it **adds** three codes, and
it writes down, per code, the manual / seasonal / relative-time wording that maps there.

### 1. What was renumbered, and what it cost

**The shoot block now reads `OARnn = BBCH3n`.** It used to run one behind (`OAR30`=BBCH31 …
`OAR37`=BBCH38), an off-by-one every reader had to carry.

**The flowering tail adopts The Seed manual's own numbering.** This is convergence, not churn:
the crosswalk in this file already recorded that the manual said `OAR57` where we said `OAR59`,
and listed `OAR57`/`OAR59` among the manual's duplicate names. That divergence is now closed.

| BBCH | was | is | stored fragments carried across |
|---|---|---|---:|
| BBCH31–38 | `OAR30`–`OAR37` | `OAR31`–`OAR38` | **741** (all on `OAR30`; `OAR31`–`OAR37` held 0) |
| BBCH67 flowers fading | `OAR57` | **`OAR56`** | 29 |
| BBCH69 end of flowering / petal fall | `OAR59` | **`OAR57`** | **1,738** |

`OAR30` and `OAR59` no longer exist. Nothing was deleted (rule 3): every shard was archived to
`corpus/fragments/_superseded/*-stagemap-*.jsonl` before it was rewritten, and
`ledger/patches.jsonl` carries the migration row.

> **The ordering is the whole difficulty, and it is why this was a tool and not a `sed`.**
> `OAR59 → OAR57` run before `OAR57 → OAR56` merges 29 *flowers fading* fragments into 1,738
> *end of flowering* ones **and nothing raises**. Likewise `OAR30 → OAR31` followed by
> `OAR31 → OAR32` shifts the same record twice. `tools/migrate_stage_codes.py` applies the map
> **simultaneously** — one pass, every occurrence rewritten from its OLD value — and its
> `--self-test` asserts both traps. Because the map's domain and range overlap it is **not
> idempotent**, so `ledger/patches.jsonl` is the guard: a second run refuses.

### 2. What was added

| code | definition | BBCH | status |
|---|---|---|---|
| `OAR38` | Continuing shoot development | BBCH38 | **admitted** — completes the `OAR34–38` span |
| ~~`OAR56`~~ | Flowers fading; majority of petals fallen | BBCH67 | admitted 2026-09-04, **RETIRED by Amendment 2026-09-28** — flowers fading is `OAR57` again |
| `OAR50-02` | Fruit set | no exact BBCH; the transition from flowering to early fruit development | ⚠ ~~NOT admitted — see §4~~ → **admitted 2026-09-29**, see that amendment |

### 3. Bands, spans and the axis this table does NOT cover

`OAR34–OAR38` is a **span**, and a span is written with an **EN DASH** (`OAR34–38`). A HYPHEN
means a sub-stage (`OAR00-01`) and collapses to its parent point — `lib/stage_codes.py` owns that
distinction and fails closed on anything else.

**`OAR82-01` (post-harvest handling / storage) and the whole NDG axis (`NDG00`–`NDG04`) are
RETAINED.** They are absent from 曹's table because the table covers the OAR annual axis and the
ODG lifecycle axis, and 曹 confirmed on 2026-09-04 that their absence is **silence, not
retirement**. `OAR82-01` alone carries 5,056 fragments; reading a table's silence as a deletion
would have been the single largest change on this page and nobody would have decided it.

### 4. `OAR50-02` "fruit set" — recorded, deliberately NOT admitted (★ SUPERSEDED 2026-09-29: admitted, with this section's own band recommendation built into the parser)

曹's table re-proposes `OAR50-02`. This file **deleted that same code on 2026-07-17** (卷二 007)
for two reasons, and the second is still mechanically true today, measured on 2026-09-04:

```
lib.stage_codes.spans(["OAR50-02"])  ->  [("OAR", 50, 50)]
```

A hyphen sub-stage **collapses to its parent point**, so `OAR50-02` scores at `OAR50`, *first
flowers open* — the wrong end of bloom. Last time it did that it mis-staged five real
metamitron / Brevis thinning fragments, and thinning happens at 10–12 mm fruitlet, a month later.
The first reason also stands: `OAR70` already lists `Fruit set` as a trigger, so admitting
`OAR50-02` would put one phrase on two codes in two different bands.

**So the row is recorded here and the code is not in `VALID_CODES`.** Admitting it would re-arm a
defect this file already paid for once.

> **The recommendation, if fruit set is to have its own code rather than living on `OAR70`:**
> write it as the **band `OAR59–70`** — end of flowering through beginning of fruit development.
> That is 曹's own definition rendered in notation the machinery already handles correctly: a span
> does not collapse, so it cannot be scored at first flower. It needs 曹's word, so it is not done.

### 5. The indicator column is an INDICATOR column, not a trigger list

曹's closing rule, and it is the same rule this file already enforces:

> *manual timing terms such as spring, mid-season, summer, preharvest, postharvest, and days
> after full bloom should be treated as **timing indicators, not fixed stage codes**. They help
> map a record to the closest OAR stage only when context is clear, because cultivar, rootstock,
> region, climate, and season can shift the actual biological timing.*

This is why the indicator wording below is written in **backticks and never in double quotes**.
`tools/build_stage_triggers.py` harvests *every double-quoted string on a line carrying a bold
code*, so quoting `spring` on a code line would silently make the calendar word a real trigger —
the accident that once made `Spring` an NDG00 trigger. A season word reaches a stage only through
`tools/stage_tag.py` and the **band** rule of Amendment 2026-08-25 (band-not-point, the season word
quoted, a MONTH is never a season), and a DAFB number reaches nothing at all: it is a different
ruler, carried in `context.timing`.

## Amendment 2026-09-22 (曹) — a stage may be stored on its REFERENT's clock, never mixed with the lifecycle axis

> 「对于有些 stage 可以 按照他们的参照物 store 但记住不要和 lifecycle stage mixed」

**What this amendment finishes.** Amendment 065 above ruled that a timed fact records *which ruler*
it uses, and specified `management_clock` for exactly this — **whose** clock. That field was never
implemented (zero code references, zero rows), and the note above it records the consequence
plainly: the cover-spray counter's clock was discarded. So was every other one. Until now
`context.timing` carried an `anchor_type` and a `value` and, measured across 8,522 fragments that
carry it, a `clock` on **two**. The ruler was recorded; whose ruler it was, was not.

**The population this is about is not an edge case.** Measured 2026-09-22 over the live store,
6,037 fragments state timing on a clock that is not the apple's — `agent` 3,773 · `storage_lot`
1,377 · `operation` 649 · `management_program` 63. Six stage taggers in a row, correctly following
rule 3f of `spec/prompts/stage_tag.md`, ABSTAINED on them, and one named the trap exactly:

> *"Egg hatch 1st generation | 130 °D7.0C from biofix at start of season in spring in Victoria …
> reads like a high-confidence spring tag: it names a season, a region, and a number.
> It is the exact trap."*

**The abstention is right and stays right** — none of those is a phase of the apple's cycle, and
nothing here weakens rule 065, the band rule, or rule 4. What changes is that the abstention no
longer destroys the reading. The sentence *is* timed, precisely, just not on the tree.

**Where it goes.** `context.timing_by_referent`, a LIST, each entry carrying a `clock` from the
closed set, a NAMED `referent`, a verbatim `matched_surface_form`, and whichever of `anchor_type` ·
`value` · `unit` · `reference_event` the source actually printed.

| `clock` | whose | reads like |
|---|---|---|
| `agent` | a pest / disease / beneficial organism | *130 °D7.0C from biofix* · *the summer generation* |
| `host` | a plant that is not the apple crop — a weed, a cover crop, an alternative host | *when the wild radish flowers* |
| `operation` | a grower action counted from another action | *the third cover spray* · *14 days after the second* |
| `storage_lot` | picked fruit in store, counted from its own harvest or loading | *after four months at 1 °C* |
| `management_program` | a multi-season programme, counted from its own start | *the third year of the programme* |

That set is **not authored here**. It is `lib/claim_profile.py`'s closed `clock` set, already in
force for `condition_metadata.timing.clock`, and `tools/stage_tag.py` IMPORTS it. One closed set,
one authority — and the claim store is where these rows join. (`spec/CLAIM_SCHEMA.md:315` writes the
first value as `apple_tree` where the code writes `host`; the code's spelling governs, because that
is the value 4,409 stored claims actually carry.)

**"Not mixed" is STRUCTURAL, not a convention.** Three separate things enforce 曹's second clause,
each blocking a different way the axes could merge:

1. it is a **sibling key of `stage_codes`** that no stage reader opens, and the write path never
   touches `stage_codes` — asserted in `tools/stage_tag.py --self-test`, not merely documented;
2. it does **not** touch `context.timing` either. That field has exactly one writer,
   `lib/extract_grounding.extract_timing`, and two authorities over one field is how a rule rots.
   *Which* ruler and *whose* ruler are different questions and get different fields;
3. an entry carrying anything shaped like an OAR/ODG/NDG code **in a typed field is rejected
   outright, not cleaned** — the mixing this amendment forbids would arrive as a stage code wearing
   a clock's clothes, so it is stopped at the gate rather than tidied after.

**One sentence may carry both axes, and then it returns both.** *"These larvae begin to pupate in
the spring at pink"* is an `OAR46` tag — the tree's stage is stated outright — **and** a
`referent_timing` entry on the moth's clock. They coexist; neither is derived from the other, and
an inference from one to the other is exactly what rule 065 forbids.

**What still reads nothing.** Amendment 065's ⚠ applies unchanged and is not quietly lifted here:
`context.timing` is write-only, and `context.timing_by_referent` is too. No scoring, matching or
retrieval path reads either. **Capturing whose clock it is, is not yet the same as being able to use
it** — and no coverage number moves because of this amendment, which is the correct outcome for a
capture rail, not a shortfall.

Reader/writer: `tools/stage_tag.py` (`dispose_referent_timing`, `--referent-only`), prompt rule 7 in
`spec/prompts/stage_tag.md`, `PROMPT_VERSION` v2.

## Amendment 2026-09-11 (曹) — every stage carries a KEY MEASUREMENT, in three classes

曹 supplied the quantitative half of the table as authored policy, verbatim:

> We have defined the following quantitative criteria: The quantitative stage thresholds include:
> 1) for stages aligned with the BBCH scale, values such as percentage of final shoot length,
> flowering percentage, and fruit size; 2) other quantitative values reported in the literature are
> included as references, such as approximately 77 and 122 nodes for NDG transitions; and 3) values
> that vary with cultivar, rootstock, region, climate, or orchard and training system, including
> chilling accumulation, LAI, light interception, and tree height, are used as reference values.
> Where a quantitative transition is not clearly defined, the stage continues to be identified by its
> phenological or developmental characteristics.

The one table of Amendment 2026-09-04 therefore gains two columns — **key measurement** (what you
measure, and in what unit) and **quantitative criterion** (what value puts you in this stage) — plus
a **class** column naming which of 曹's three kinds the criterion is, because they have three
different standings and printing them in one column would make them look alike:

| class | means | standing |
|---|---|---|
| `BBCH` | the threshold is fixed by the BBCH scale this stage aligns to | definitional; it does not move with cultivar or region |
| `LIT` | a quantitative value reported in the literature, carried as a **reference** | must name where the value is held — a section of this file, or a cited `registry/phenology_anchors.jsonl` row |
| `CTX` | varies with cultivar · rootstock · region · climate · orchard and training system | a **reference value**, never a threshold. Fetch it; do not carry it in your head |
| `—` | no clearly defined quantitative transition | 曹's own fallback: the stage is identified by its phenological or developmental characteristics |

### What this column is NOT

**A `CTX` cell carries no number, and that is the design, not an omission.** This file's own Style
rule is that a hand-typed statistic rots silently, and a cultivar/region-dependent value is the worst
case of it — the corpus states `'Lodi' ripening within 60 days after full bloom` beside
`'Granny Smith' require 180 days or more to mature`, so one typed number would be wrong for most of
the orchard while looking exactly as authoritative as a right one. The `CTX` cell therefore names
the **instrument and its unit** and stops there. The value comes from the evidence at the time it is
needed: a stage anchor from `registry/phenology_anchors.jsonl` (whose rows each quote a
`fragment_id`), a model threshold from `registry/models.jsonl`, a measurement from a stored claim.

**It is also not a trigger list and not a gate.** `tools/build_stage_triggers.py` harvests every
double-quoted string on a line carrying a bold code, so nothing in this table is written in double
quotes. And the doctrine of §*How the ruler USES a stage* is unchanged: a stage is DERIVED from
evidence, and a fragment that states a measurement without its threshold is still evidence.

### What was added along with the column

The 2026-09-04 table covered the OAR and ODG axes and, as §3 records, was silent on `OAR82-01` and
on the whole NDG axis — silence, not retirement. A table that claims a key measurement for *every*
stage cannot keep that silence, and 曹's own class-2 example is an NDG transition, so those **six
rows are now present**: `OAR82-01` and `NDG00`–`NDG04`. Their definition / BBCH / indicator cells
are taken from the axis sections above this one, not invented here.

`OAR34–38` also gains its numbers. It read *Continuing shoot development* with no value, while
`OAR32`, `OAR33` and `OAR39` each carried one; the span runs on the same 10-point BBCH step, so it
is written out rather than left as the one silent gap in an otherwise numeric series.

**The coverage claim is checked, not asserted:** `tools/check_stage_quantitative.py` parses this
table and fails if any code in `lib/stage_triggers.VALID_CODES` is missing from it, appears twice,
or carries a class outside the four above. *Every stage* is the kind of claim that looks identical
whether it is true or not.

| code | definition | BBCH alignment | key measurement | quantitative criterion | class | indicators that map here (indicators, not triggers) |
|---|---|---|---|---|---|---|
| `ODG00` | Tree planting and orchard establishment | no direct BBCH | tree age (years since planting); planting density (trees ha⁻¹) | `year 0`; density is an orchard design choice, not a transition threshold | CTX | `planting season` · `year 0` · `planting year` · `nursery tree` · `grafted tree` · `orchard establishment` · `site preparation` |
| `ODG01` | Young orchard and canopy establishment | no direct BBCH | tree age (years); canopy fill (% of allotted space); light interception (%) | `year 1` to the first commercial crop; no fixed value | CTX | `first years after planting` · `young tree` · `non-bearing years` · `early bearing years` · `canopy training` · `leader training` · `scaffold establishment` · `root establishment` |
| `ODG02` | Mature productive orchard | no direct BBCH | LAI; canopy light interception (%); yield (t ha⁻¹) repeatability across seasons | reference values only — set by rootstock, density and training system | CTX | `mature orchard` · `bearing orchard` · `full production years` · `regular cropping` · `regular flowering` · `managed fruit production` |
| `ODG03` | End of productive life | no direct BBCH | yield trend across seasons (% of the block's own peak); tree age (years) | a multi-season fall in the block's productive capacity; no fixed cut-off | CTX | `old block` · `declining orchard` · `reduced vigor` · `reduced yield` · `renovation` · `rejuvenation` · `replacement` · `replanting` |
| `OAR00` | Dormancy | BBCH00 buds closed, covered by dark brown scales | chill accumulation (chill hours · chill units · chill portions) | the cultivar's chilling requirement; the model must be named | CTX | `winter` · `dormant season` · `delayed dormant` · `rest period` · `dormant pruning` · `dormant oil` · `overwintering pest management` |
| `OAR00-00` | Para-dormancy | no direct BBCH | — | no quantitative transition: inhibition by other organs | — | `paradormancy` · `growth inhibition by other organs` |
| `OAR00-01` | Endo-dormancy | no direct BBCH | chill accumulation against the cultivar's chilling requirement | requirement not yet satisfied | CTX | `endodormancy` · `chilling period` · `chill accumulation` · `chill hours` · `chill units` · `mid-winter dormancy` |
| `OAR00-02` | Eco-dormancy | no direct BBCH | heat accumulation after chilling (GDH · GDD), model named | chilling satisfied, heat requirement not yet satisfied | CTX | `ecodormancy` · `dormancy release` · `forcing period` · `heat accumulation after chilling` · `late winter` |
| `OAR01` | Beginning of leaf bud swelling | BBCH01 buds visibly swollen, scales elongated | bud swelling, observed | BBCH01 buds visibly swollen, scales elongated — no numeric threshold | — | `bud swell` · `silver tip` · `early spring` |
| `OAR02` | End of leaf bud swelling | BBCH03 scales light coloured, parts densely hairy | bud-scale colour, observed | BBCH03 scales light coloured, parts densely hairy | — | `swollen bud` · `late bud swell` · `pre-green-tip` |
| `OAR03` | Beginning of bud break | BBCH07 first green leaf tips just visible | green tissue above the bud scales (mm) | BBCH07 first green leaf tips just visible (> 0 mm) | BBCH | `green tip just visible` · `early budbreak` · `early disease protection window` |
| `OAR04` | Green tip / bud break | BBCH09 green tips ~5 mm above bud scales | green tissue above the bud scales (mm) | BBCH09 ~5 mm | BBCH | `green tip` · `budbreak` · `bud burst` · `green-tip spray timing` |
| `OAR10` | Mouse-ear | BBCH10 tips 10 mm; first leaves separating | green tissue above the bud scales (mm) | BBCH10 ~10 mm, first leaves separating | BBCH | `mouse ear` · `half-inch green` · `early leaf emergence` |
| `OAR11` | First leaves unfolded | BBCH11 | unfolded leaves (count) | BBCH11 first leaf unfolded | BBCH | `first leaf` · `early leaf unfolding` |
| `OAR12` | More leaves unfolded | BBCH15 not yet full size | unfolded leaves (count); leaf area (% of final leaf size) | BBCH15 more leaves unfolded, < 100% | BBCH | `leaf unfolding` · `expanded leaves` · `spring canopy expansion` |
| `OAR13` | First leaves fully expanded | BBCH19 | leaf area (% of final leaf size) | BBCH19 100% | BBCH | `full leaf expansion` · `early canopy measurement` |
| `OAR30` | Beginning of shoot growth | BBCH31 axes of developing shoots visible | shoot length (% of final shoot length) | BBCH31 growth begun, axes visible (> 0%) | BBCH | `shoot growth begins` · `shoot elongation` |
| `OAR32` | Shoots ~20% of final length | BBCH32 | shoot length (% of final shoot length) | BBCH32 ~20% | BBCH | `early shoot extension` |
| `OAR33` | Shoots ~30% of final length | BBCH33 | shoot length (% of final shoot length) | BBCH33 ~30% | BBCH | `active shoot elongation` |
| `OAR34` | Shoots ~40% of final length | BBCH34 | shoot length (% of final shoot length) | BBCH34 ~40% | BBCH | `continuing shoot growth` |
| `OAR35` | Shoots ~50% of final length | BBCH35 | shoot length (% of final shoot length) | BBCH35 ~50% | BBCH | `mid-season vegetative growth` |
| `OAR36` | Shoots ~60% of final length | BBCH36 | shoot length (% of final shoot length) | BBCH36 ~60% | BBCH | `canopy training reference` |
| `OAR37` | Shoots ~70% of final length | BBCH37 | shoot length (% of final shoot length) | BBCH37 ~70% | BBCH | `continuing shoot growth` |
| `OAR38` | Shoots ~80% of final length | BBCH38 | shoot length (% of final shoot length) | BBCH38 ~80% | BBCH | `shoot growth slowing` |
| `OAR39` | Shoots ~90% of final length | BBCH39 | shoot length (% of final shoot length) | BBCH39 ~90% | BBCH | `shoot growth near completion` · `terminal growth slowing` |
| `OAR40` | Inflorescence bud swelling | BBCH51 | inflorescence bud swelling, observed | BBCH51 — no numeric threshold | — | `floral bud swelling` · `early flower-cluster development` |
| `OAR41` | End of inflorescence bud swelling | BBCH52 | bud-scale colour and hairiness, observed | BBCH52 — no numeric threshold | — | `green cluster` · `pre-bloom monitoring` |
| `OAR42` | Inflorescence bud burst | BBCH53 green tips enclosing flowers visible | green tips enclosing flowers, observed | BBCH53 — no numeric threshold | — | `cluster visible` · `flower bud burst` |
| `OAR43` | Mouse-ear from inflorescence bud | BBCH54 | green tissue above the bud scales (mm) | BBCH54 ~10 mm | BBCH | `cluster mouse-ear` · `flower-cluster emergence` |
| `OAR44` | Flower buds visible, still closed | BBCH55 | flower buds visible and closed, observed | BBCH55 — no numeric threshold | — | `prepink` · `spur burst` |
| `OAR45` | Green bud / tight cluster; single flowers separating | BBCH56 | separation of single flowers, observed | BBCH56 — no numeric threshold | — | `green bud` · `tight cluster` · `separated flower buds` |
| `OAR46` | Pink bud | BBCH57 petals elongating, sepals slightly open | petal elongation and sepal opening, observed | BBCH57 — no numeric threshold | — | `pink` · `pink bud` · `first pink` · `full pink` |
| `OAR47` | Hollow ball | BBCH59 petals forming a hollow ball | corolla shape, observed | BBCH59 petals forming a hollow ball — no numeric threshold | — | `balloon stage` · `hollow ball` · `immediately before first bloom` |
| `OAR50` | First flowers open | BBCH60 | flowering percentage (% of flowers open) | BBCH60 first flower open (> 0%) | BBCH | `first bloom` · `bloom begins` · `pollinator deployment begins` |
| `OAR50-00` | Pollination | no direct BBCH | effective pollination period (days); pollinizer bloom overlap (days) | no fixed value — temperature and cultivar dependent | CTX | `pollination` · `bee activity` · `pollinizer overlap` · `bloom weather` |
| `OAR50-01` | Fertilization | no direct BBCH | seed number per fruit | no fixed value | CTX | `fertilization` · `successful pollination` |
| `OAR50-02` | Fruit set | no direct BBCH; the transition from BBCH69 end of flowering to BBCH71 first fruitlets — scored as the span `OAR59–70` (Amendment 2026-09-29) | fruit set (% of flowers or clusters setting fruit) | no fixed value — cultivar, pollination and crop-load dependent | CTX | `fruit set` · `initial set` · `fruitlets retained after bloom` |
| `OAR51` | Beginning of flowering, ~10% open | BBCH61 | flowering percentage (% of flowers open) | BBCH61 ~10% | BBCH | `early bloom` · `10 percent bloom` |
| `OAR52` | ~20% of flowers open | BBCH62 | flowering percentage (% of flowers open) | BBCH62 ~20% | BBCH | `20 percent bloom` |
| `OAR53` | ~30% of flowers open | BBCH63 | flowering percentage (% of flowers open) | BBCH63 ~30% | BBCH | `30 percent bloom` |
| `OAR54` | ~40% of flowers open | BBCH64 | flowering percentage (% of flowers open) | BBCH64 ~40% | BBCH | `40 percent bloom` · `approaching full bloom` |
| `OAR55` | Full flowering / anthesis | BBCH65 ≥50% open, first petals falling | flowering percentage (% of flowers open) | BBCH65 ≥ 50% open, first petals falling | BBCH | `full bloom` · `king bloom` · `days-after-full-bloom day 0 anchor` |
| `OAR57` | Flowers fading; majority of petals fallen | BBCH67 | petals fallen (% of petals) | BBCH67 the majority fallen (> 50%) | BBCH | `early petal fall` · `post-bloom transition` |
| `OAR59` | End of flowering; all petals fallen | BBCH69 | petals fallen (% of petals) | BBCH69 100% | BBCH | `petal fall` · `end bloom` · `post bloom` · `start of post-bloom fruit management` |
| `OAR60` | Flower induction for next season | no direct BBCH | crop load at the induction window (fruit per cm² TCSA, or fruit per tree) | no fixed value — cultivar and crop-load dependent | CTX | `flower induction` · `return bloom initiation` · affected by crop load and cultivar |
| `OAR61` | Flower initiation | no direct BBCH | floral-meristem initiation against a named time anchor (DAFB is a DIFFERENT ruler, carried in `context.timing`) | reference value only; the anchor must be a cited `registry/phenology_anchors.jsonl` row | LIT | `flower initiation` · mid to late season, cultivar dependent |
| `OAR62` | Flower-bud differentiation | no direct BBCH | spurs carrying a differentiated floral bud (%) | reference value only | CTX | `flower-bud differentiation` · `return bloom` · `biennial bearing` |
| `OAR70` | Beginning of fruit development | broad fruit-development anchor | fruit diameter (mm) | the fruit-size ruler opens here; a DAFB figure is not a size | BBCH | `early fruit growth` · `post bloom` · `early days after full bloom` |
| `OAR70-00` | Fruit cell division | no direct BBCH | cell number per fruit; length of the division period (weeks after full bloom) | reference value; the phase boundary is a cited `registry/phenology_anchors.jsonl` row, never a constant | LIT | `cell division` · `early fruitlet growth` · `thinning-sensitive period` |
| `OAR70-01` | Fruit cell enlargement | no direct BBCH | mean cell volume; fruit diameter (mm) | reference value; the phase boundary is a cited `registry/phenology_anchors.jsonl` row, as for `OAR70-00` | LIT | `cell enlargement` · `fruit enlargement` · `mid-season fruit growth` |
| `OAR71` | Fruit up to 10 mm; fruit fall after flowering | BBCH71 | fruit diameter (mm) | BBCH71 ≤ 10 mm | BBCH | `fruitlet` · `early fruit drop` · `first cover` |
| `OAR72` | Fruit up to 20 mm | BBCH72 | fruit diameter (mm) | BBCH72 ≤ 20 mm | BBCH | `second cover` · `early fruitlet growth` |
| `OAR73` | Second fruit fall | BBCH73 | fruit retained per cluster (count); fruit set (%) | BBCH73 second fruit fall — no fixed value | CTX | `June drop` · `third cover` · `natural fruit drop` |
| `OAR74` | Fruit up to 40 mm; T-stage | BBCH74 stalk forming a T | fruit diameter (mm) | BBCH74 ≤ 40 mm, stalk and fruit forming a T | BBCH | `T-stage` · `fruitlet around 40 mm` |
| `OAR75` | Fruit about half final size | BBCH75 | fruit size (% of final size) | BBCH75 ~50% | BBCH | `fruit sizing` · `summer cover` |
| `OAR76` | Fruit ~60% final size | BBCH76 | fruit size (% of final size) | BBCH76 ~60% | BBCH | `fruit enlargement` |
| `OAR77` | Fruit ~70% final size | BBCH77 | fruit size (% of final size) | BBCH77 ~70% | BBCH | `fruit enlargement` |
| `OAR78` | Fruit ~80% final size | BBCH78 | fruit size (% of final size) | BBCH78 ~80% | BBCH | `late fruit enlargement` |
| `OAR79` | Fruit ~90% final size | BBCH79 | fruit size (% of final size) | BBCH79 ~90% | BBCH | `near final size` · `late cover` · `preharvest transition` |
| `OAR80` | Beginning of ripening | BBCH81 first cultivar-specific colour | over-colour (%); ground colour (chart); starch pattern index; I_AD | BBCH81 first cultivar-specific colour — the value is cultivar-specific | CTX | `beginning of ripening` · `first colour` · `early preharvest` |
| `OAR81` | Advanced ripening | BBCH85 colour intensity increasing | starch pattern index; flesh firmness (N); SSC (%) | BBCH85 colour intensity increasing — no fixed value | CTX | `colour development` · `preharvest maturity checks` |
| `OAR82` | Fruit ripe for picking | BBCH87 | starch pattern index; flesh firmness (N); SSC (%); Streif index | BBCH87; the picking threshold is cultivar-, region- and market-specific | CTX | `harvest` · `picking maturity` |
| `OAR82-01` | Post-harvest handling and storage | outside the BBCH tree; placed after harvest as a sub-stage of `OAR82` | storage temperature (°C); O₂ and CO₂ (%); duration (days); firmness retention (N) | a storage REGIME, not a stage transition | CTX | `postharvest` · `in storage` · `cold storage` · `CA storage` · `shelf life` |
| `OAR83` | Fruit ripe for consumption | BBCH89 typical taste and firmness | flesh firmness (N); SSC (%); titratable acidity | BBCH89 typical taste and firmness — cultivar-specific | CTX | `eating maturity` · `consumption maturity` |
| `OAR90` | Shoot growth completed | BBCH91 terminal bud developed, foliage green | shoot length (% of final shoot length) | BBCH91 100%, terminal bud developed, foliage still fully green | BBCH | `terminal bud set` · `reserve accumulation context` |
| `OAR91` | Leaves begin to discolour | BBCH92 | leaves discoloured (%) | BBCH92 > 0% | BBCH | `leaf yellowing` · `autumn` · `early senescence` |
| `OAR92` | Beginning of leaf fall | BBCH93 | leaves fallen (%) | BBCH93 > 0% | BBCH | `leaf fall begins` · `autumn senescence` |
| `OAR93` | 50% of leaves discoloured | BBCH95 | leaves discoloured (%) | BBCH95 ~50% | BBCH | `mid leaf senescence` · `nutrient remobilization reference` |
| `OAR94` | All leaves fallen | BBCH97 | leaves fallen (%) | BBCH97 100% | BBCH | `leaf fall complete` · `transition to dormancy` |
| `OAR95` | Harvested product | BBCH99 | — | BBCH99 harvested product — a product state, not a transition | — | `harvested product` · `postharvest product state` |
| `NDG00` | Seed germination | no direct BBCH | stratification duration (days at temperature); germination (%) | no fixed value | CTX | `seed germination` · `cotyledon emergence` · `stratified seed` · `sowing` |
| `NDG01` | Juvenile period — unable to flower | no direct BBCH | node number on the seedling axis; years since germination | node number ≤ 77; juvenile period 4–8 years, up to 12 — both carried in §Per-code discriminators for NDG | LIT | `juvenile phase` · `seedling` · `vegetative only` · `no flowering` |
| `NDG02` | Transition / adult vegetative phase — attaining the ability to flower | no direct BBCH | node number on the seedling axis | node number 77–122 — §Per-code discriminators for NDG | LIT | `adult vegetative phase` · `transition period` · `first flowering ability` |
| `NDG03` | Reproductive / adult phase — flowering without artificial stimulation | no direct BBCH | node number on the seedling axis | node number > 122 — §Per-code discriminators for NDG | LIT | `reproductive phase` · `regular flowering` · `fruit-bearing` |
| `NDG04` | Biological aging | no direct BBCH | annual shoot extension (cm); yield trend across seasons | no fixed value | CTX | `biological senescence` · `declining vigour` · `reduced growth rate` |

## Amendment 2026-09-28 (曹) — the shoot and flowering-tail numbering REVERTS; `OAR31` and `OAR56` retire

曹 supplied the stage ladder again and it carries **`OAR30` (BBCH31)** and **`OAR59` (BBCH69 end of
flowering)** — the two codes Amendment 2026-09-04 had renumbered away. Asked directly which table is
authoritative, with the migration cost on the table, he ruled: **revert to this numbering.** The
2026-09-04 blocks above are struck through rather than deleted; they are the record of why these
codes have now moved twice, and a reader who finds an `OAR57` in an old report needs that history to
know which meaning it carried.

### 1. What moved, and the ordering that makes it safe

| block | 2026-09-04 said | now reads | stored fragments carried across |
|---|---|---|---:|
| BBCH31 beginning of shoot growth | `OAR31` | **`OAR30`** | **761** |
| BBCH67 flowers fading | `OAR56` | **`OAR57`** | 34 |
| BBCH69 end of flowering / petal fall | `OAR57` | **`OAR59`** | **1,993** |

`OAR31` and `OAR56` are **RETIRED** — no code, no trigger phrase, not in `VALID_CODES`. The percent
series `OAR32`–`OAR39` is UNTOUCHED (it already read `OARnn = BBCH3n`), and so is everything else on
the ladder: `OAR00`–`OAR13`, the sub-stages `OAR00-00/01/02`, `OAR40`–`OAR47` (including `OAR44`
flower buds visible and `OAR46` pink bud), `OAR50`/`OAR50-00`/`OAR50-01`, `OAR51`–`OAR55`,
`OAR60`–`OAR62`, `OAR70`/`OAR70-00`/`OAR70-01`/`OAR71`–`OAR74`, `OAR80`–`OAR82`, `OAR90`–`OAR94`.

**The ordering warning from 2026-09-04 still binds, in reverse.** `OAR57 → OAR59` runs FIRST, then
`OAR56 → OAR57`. Run the other way round and 34 *flowers fading* fragments merge into 1,993
*end of flowering* ones **and nothing raises**.

### 2. One ambiguity in 曹's table, resolved in the open rather than guessed

His shoot block reads `OAR30 (BBCH31) Beginning of shoot growth` and then `OAR3. (BBCH3.) Shoots
about .0% of final length`. Read literally those two lines both claim BBCH31. The flowering block
settles it: there `OAR5. (BBCH6.)` is a clean +10 offset and `OAR50 (BBCH60)` opens the block, so the
shoot wildcard is likewise a clean 0 offset with `OAR30` opening the block at the first BBCH the
apple scale defines (BBCH31 — there is no BBCH30). **So: `OAR30` = BBCH31, `OAR32`–`OAR39` =
BBCH32–BBCH39, `OAR31` unused.** That reading is also the minimal migration — it moves 761 fragments
instead of shifting the whole percent series twice. If 曹 meant the old one-behind block
(`OAR30`=BBCH31 … `OAR38`=BBCH39), say so and the percent series shifts by one as well.

### 3. What did NOT change, and why — both were put to 曹 with the measurement

- ~~**`OAR50-02` "fruit set" is still NOT admitted.**~~ (★ superseded by Amendment 2026-09-29: 曹 admitted it.) It is in his table again, and §4 above still
  holds mechanically: `lib.stage_codes.spans(["OAR50-02"]) -> [("OAR", 50, 50)]`, so a hyphen
  sub-stage collapses to its parent and fruit set would score at `OAR50` *first flowers open* — the
  wrong end of bloom, the defect that mis-staged five real metamitron/Brevis thinning fragments.
  `OAR70` already carries `Fruit set` as a trigger. 曹's ruling on 2026-09-28: keep it held.
- **Post-harvest stays `OAR82-01`.** 曹 wrote it as "`OAR82-postharvest`"; that string cannot be
  parsed — `lib/stage_codes.py` reads a hyphen as a NUMERIC sub-stage and fails closed on a word, and
  `OAR82-01` already carries **7,955** fragments. Ruling: `OAR82-postharvest` is the human LABEL for
  `OAR82-01`, not a new code. The label is what the tables and skills should say in prose.

### 4. Migration and the places that had to move with it

`tools/migrate_stage_codes.py` (written for the 2026-09-04 run) applies the reverse map, in the order
above, archiving every shard it rewrites to `corpus/fragments/_superseded/` — nothing is deleted
(rule 3). `lib/stage_triggers.py` is GENERATED from this file by `tools/build_stage_triggers.py`, so
it is regenerated rather than hand-edited, and the trigger phrases move with their codes: *Beginning
of shoot growth* to `OAR30`, *Flowers fading* / *Early petal fall* to `OAR57`, and *End of flowering*
/ *Petal fall* / *all petals fallen* to `OAR59`.

---

## Amendment 2026-09-29 (曹) — `OAR50-02` fruit set is ADMITTED; `tight cluster` is `OAR45`

曹 checked his stage ladder against this file and ruled on the four places they still differed
(PROCESS_LOG_V2 2026-09-29-114502):

| # | difference | ruling |
|---|---|---|
| 1 | `OAR50-02` fruit set — in his table, not in `VALID_CODES` | **admit it** (「留着」, then confirmed: 正式收进 VALID_CODES) |
| 2 | `tight cluster` — his table puts it on `OAR45` (BBCH56, green bud); this file had it on `OAR40` and `OAR44` | **follow the table: `OAR45`** |
| 3 | `OAR82-01` post-harvest — absent from his table | **keep** (still the label "OAR82-postharvest", 2026-09-28) |
| 4 | `OAR83` (BBCH89) and `OAR95` (BBCH99) — absent from his table | **keep** |

### 1. How `OAR50-02` is admitted without re-arming the defect that twice kept it out

The blocker in §4 above was mechanical, not a matter of taste: a HYPHEN sub-stage collapses to its
parent point, so `OAR50-02` scored at `OAR50` *first flowers open* — the wrong end of bloom, which
once mis-staged five metamitron / Brevis thinning fragments. §4 already named the fix: fruit set is
the period *end of flowering → beginning of fruit development*, i.e. the span `OAR59–70`.

So the CODE is `OAR50-02`, exactly as 曹 writes it, and its POSITION is that span.
`lib/stage_codes.py` carries this as `SUBSTAGE_SPAN` — the one sub-stage whose position is not its
parent's — and `code_range("OAR50-02") == ("OAR", 59, 70)`. Its `--self-test` asserts both halves:
it overlaps an `OAR59` or an `OAR70–79` window, and it does NOT overlap a window that is only
`OAR50`. Every reader that goes through `code_range` / `overlaps` / `spans` (the ruler and its six
callers, `context_registry`, the coverage routes) gets the band for free; nothing else has to
learn a special case.

**One phrase, one code.** The second reason in §4 was that `OAR70` already listed `Fruit set` as a
trigger. That trigger MOVES to `OAR50-02`; `OAR70` keeps "Fruit growth · Fruit development · Fruit
sizing · summer growth". Nothing is lost for a card windowed on fruit development: the span reaches
`OAR70`.

The Seed manual's `OAR50-02` (Fruit Set) now agrees with this file, so `lib/seed_manual.py`'s
`DIVERGENCE` row for it is removed rather than remapped.

### 2. `tight cluster`

Removed from the `OAR40` point triggers and from the `OAR40–47` general band line (which
`build_stage_triggers` folds onto `OAR40`), added to `OAR45`; the indicator moves from the `OAR44`
row to the `OAR45` row. `Tight cluster to pink` stays on the band — it names a period.

### 3. What was NOT done to the store, and why

Stored codes were **not** blind-migrated. Measured 2026-09-29 (read-only scan of
`corpus/fragments/fragments_*.jsonl`): 572 fragments say *tight cluster* in their text or evidence,
490 of them carry `OAR40` and 30 `OAR44`; 2,677 say *fruit set*, 1,997 carry `OAR70` (864 with no
other code). A word in the text is not the stage the fragment establishes — *"increased fruit set"*
measured at harvest is not a fruit-set timing, and *"from tight cluster to pink"* is a band — so a
map-rewrite in the `migrate_stage_codes.py` shape would be a keyword veto run in reverse. These are
the candidate list for a `tools/stage_tag.py` pass (Claude subagents; ADDS `OAR45` / `OAR50-02`,
DISPUTES an old code into `registry/stage_tag_review.jsonl`, never removes one — rule 3 and rule 7).
That sweep needs 曹's go-ahead and must wait for any running store (the serial-store convention).

---

## Amendment 2026-09-30 (曹) — the shoot percent series is named code by code

曹:「OAR34. Shoots ~40% of final length 以此类推」. `OAR34`–`OAR38` were listed as "Continuing shoot development
(explicit only)", folded into one `OAR34–38` row in the crosswalk and the key-measurement table, so they carried no
name of their own while `OAR32`, `OAR33`, `OAR39` and the flowering (`OAR51`–`OAR54`) and fruit (`OAR75`–`OAR79`)
percent series each did. Now each is its own stage, following BBCH3n = n0% of final length:
`OAR34` ~40% · `OAR35` ~50% · `OAR36` ~60% · `OAR37` ~70% · `OAR38` ~80%. No code was added, removed or renumbered
(all five were already in `VALID_CODES`), so no stored fragment moves; only the names and the per-code rows change.
The band `OAR30–39` ("shoot growth") is unchanged.
The same day the two sibling percent series got the same naming, names only (codes and triggers unchanged):
`OAR51`–`OAR54` "~n0% of flowers open", `OAR75`–`OAR79` "Fruit ~n0% of final size".

