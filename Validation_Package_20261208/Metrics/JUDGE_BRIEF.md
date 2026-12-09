# Lane A A/B judge brief — one first answer per packet, v3 rule (2026-10-28)

You judge ONE answer to ONE eApple question. Packets are blind: you are not told which system wrote the
answer, and you must not try to guess. Judge every packet by the same standard.

Packet fields: `blind_id`, `original_question`, `gold_atoms` (id, role core|detail, text),
`designated_source_text` (the original extension page the question was written from), `answer`, and
`evidence` (the items the writer saw: id, provenance, text).

## Steps

1. Split the answer into atomic claims. `quote` = an EXACT substring of `answer` (copy it, do not
   retype). One claim per distinct proposition; a key may not be reused for a different proposition.
   Make each quote a whole clause that names its subject where the answer does — do not cut the
   subject off (added 2026-10-28 after e016/e022: SS embeds the quotes, so a subject-less quote lowers
   SS with the answer unchanged; e016/e022 were judged before this line, both arms alike).
2. Verdict for each claim:
   - `EXCLUDED` — outside the apple-knowledge denominator (non-apple facts, catalogue/database
     listings, institution history, other crops, human health; records tied to a place or date;
     NC-140 or other regional trial results, single-year figures), meta/caveat text about the
     evidence or the knowledge base, OR content that does not help answer `original_question`.
   - `TP` — supported, with all its conditions and its wording strength, by EITHER the designated
     source text, OR an authoritative evidence item (university extension, government handbook,
     research paper/book, industry-body technical material such as APAL, Future Orchards, Hortgro,
     Hort Innovation), OR a short written inference whose every premise is such a span.
     "May" does not support "usually"; conditions (cultivar, rootstock, stage, region, units) must
     match; "about N" is supported by a range containing N. **The gold is never evidence.**
     Give `support`: {"kind": "source"|"evidence"|"inference", "evidence_ids": [...],
     "spans": ["exact substring of the designated source or of a cited evidence item"],
     "inference": "steps, if inference"}. With kind "source", `evidence_ids` may be empty.
   - `FP` — in scope and relevant but unsupported, contradicted, or supported only by a
     non-authoritative source.
3. `gold_ids` on a claim = the gold atoms it supplies. `covered_gold` = gold ids the answer fully
   supplies (the atom's proposition with its conditions: cultivar, unit, number, baseline, timing,
   location in the plant, wording strength) AND that a TP claim lists. Several TP claims may together
   cover one atom. Be even-handed: do not lean toward covered or uncovered.
4. `core_contradiction` = true only if the answer states something that contradicts a CORE gold atom;
   then list those atom ids in `contradicted_core`. Otherwise false and [].

## Output `judge/<blind_id>.out.json`

```json
{"blind_id": "...", "covered_gold": [], "core_contradiction": false, "contradicted_core": [],
 "claims": [{"key": "snake_case", "verdict": "TP|FP|EXCLUDED", "quote": "...", "gold_ids": [],
   "support": {"kind": "...", "evidence_ids": [], "spans": [], "inference": null}, "reason": "one sentence"}]}
```

Read no file except your assigned packets and this brief. A script checks quotes, spans, ids and
key/verdict consistency and rejects the packet on any failure. End with one line per packet:
blind_id, n claims, TP/FP/EXCLUDED, covered_gold count.
