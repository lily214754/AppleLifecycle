# Web review brief — authoritative-source support for remaining unsupported claims (2026-11-04)

Owner (曹, 2026-11-04): 「允许你用网络review 进一步检查」. Two earlier steps left these claims unsupported: the first-pass
judge (one designated source) and the evidence review (the KB evidence retrieved for the question). You now check each
claim against the open web. The claims come from answers to apple-orchard questions; you are not told who wrote them.

## Input
`packets/batch_NN.json`: a list of questions, each with `claims` = [{claim_id, claim, sentence}]. `claim` is the exact
assertion to check; `sentence` is the answer sentence it came from (context only — judge the `claim`).

## What to do per claim
Use WebSearch (and WebFetch to read a page when needed). Decide one verdict:

- `WEB_SUPPORTED` — an AUTHORITATIVE page states the claim with all its conditions. Authoritative = university extension
  or university research pages, government agriculture/biosecurity agencies, peer-reviewed research papers or research
  books, and industry-body technical material (APAL, Future Orchards, Hort Innovation, Hortgro, NC-140, Washington Tree
  Fruit Research Commission and similar). Record `url`, `publisher`, and `quote`: a short span copied VERBATIM from that
  page (≤ 40 words) that states the claim.
- `WEB_CONTRADICTED` — authoritative pages state the opposite or a clearly different value for the same condition, and
  none supports the claim. Record `url`, `publisher`, `quote` for the contradicting statement.
- `NOT_FOUND` — no authoritative page found that states it (including: only non-authoritative support).

## Rules (same as the evidence review; all binding)
- Keep wording strength: "may" does not support "usually"; one option is not "the best"; "some" is not "most".
- Conditions must match (cultivar, rootstock, stage, season, region, units, comparison baseline).
- A claim with several parts is supported only if EVERY part is supported (you may cite up to 3 urls/quotes).
- "About N" is supported by a recommended range for the same measure that contains N.
- NOT authoritative: Wikipedia and other encyclopaedias, forums, Q&A sites, retailers/nurseries' sales pages, blogs,
  news without a named research source, AI-generated pages, and any chatgpt.com page.
- Do not use your own memory as evidence: if you did not find and read the page, it is NOT_FOUND.
- Spend reasonable effort: 1–3 searches per claim; claims under the same question often share sources.

## Output
Write `packets/batch_NN.out.json`: a list with exactly one object per claim_id in the batch:
{"claim_id", "verdict", "url" (string or list), "publisher", "quote" (string or list), "note" (one line)}.
Before finishing, run a Python check that every claim_id appears exactly once, verdicts are from the closed set, and
every WEB_SUPPORTED / WEB_CONTRADICTED has non-empty url and quote. Read no repository file except this brief and your batch.
