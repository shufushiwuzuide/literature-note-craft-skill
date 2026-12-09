# Note schema — the structured-note contract

The note is a single JSON file (`note.json`) written by the agent after reading
the paper, organised under the paper's OWN sections, with every key claim
carrying a verbatim `quote` + anchor. `verify_note.py` reads this back and
checks every quote against the parsed paper.

## Top level

```json
{
  "paper": { ... },
  "paper_card": { ... },
  "chapter_summaries": [ ... ],
  "knowledge_points": [ ... ]
}
```

`paper` carries identity; `paper_card` is the one-glance comparable summary;
`chapter_summaries` follows the paper's actual argument order (对得上);
`knowledge_points` are the retrievable atoms (用得上). Every claim in all three
latter blocks carries `evidence`.

## The one rule that matters: evidence

Any dict that carries a `quote` is an evidence object. `verify_note.py` finds
every such object anywhere in the note and checks the quote verbatim.

```json
{
  "quote": "our model establishes a new single-model state-of-the-art BLEU score of 41.8",
  "section": "Abstract",
  "page": 1,
  "paragraph": 0
}
```

| field | required | meaning |
|-|-|-|
| `quote` | yes | verbatim text copied from the paper (whitespace may collapse across line wraps; do not paraphrase, do not fix the author's wording) |
| `section` | recommended | the paper's own section heading where the quote lives |
| `page` | recommended | PDF page number (1-based) |
| `paragraph` | optional | paragraph index within the page (from `paper_index.json`) |
| `kind` | optional | e.g. `research_question` / `method` / `finding` / `limitation` / `concept` / `variable` |

`section` and `page` are checked softly (warnings on mismatch); `quote` is
checked hard (missing quote = the note fails verification).

## paper (identity, no evidence required)

```json
{
  "title": "...", "authors": "...", "venue": "...", "year": 2020,
  "arxiv_id": "...", "doi": "...", "source_file": "paper.pdf",
  "sha256": "<from paper_index.json>"
}
```

Fill only what the source states; leave unknown fields as `null` or omit them.

## paper_card — the comparable one-glance summary

```json
{
  "research_question":   { "statement": "...", "evidence": [ { "quote": "...", "section": "...", "page": 1 } ] },
  "data":                { "statement": "...", "evidence": [ ... ] },
  "methods":             { "statement": "...", "evidence": [ ... ] },
  "key_findings":        { "statements": [ { "statement": "...", "evidence": [ ... ] } ] },
  "limitations":         { "statement": "...", "evidence": [ ... ] },
  "conclusion_conditions": { "statement": "conditions the conclusions depend on", "evidence": [ ... ] }
}
```

The last field (`conclusion_conditions`) is what "留得住" is about: the
premises (dataset, metric, setting, assumptions) that make the findings valid.
If the paper does not state them, write `"not reported"` and say so in
`uncertainty` — do not invent conditions.

## chapter_summaries — follow the paper's own structure

One entry per actual paper section, in reading order:

```json
{
  "heading": "Results",
  "start_page": 5,
  "purpose": "what this section does in the argument",
  "summary": "the section's content, in the paper's terms",
  "evidence": [ { "quote": "...", "section": "Results", "page": 5 } ]
}
```

Use the paper's real headings, not a generic template. If the paper's sections
are unnumbered or unusually named, copy them as they appear. Sections the paper
does not have (e.g. a separate "Limitations") must not be invented; record the
absence in `uncertainty`.

## knowledge_points — retrievable atoms

```json
{
  "id": "kp-1",
  "label": "single-model SOTA BLEU 41.8 (EN-DE newstest2014)",
  "kind": "finding",          // concept | method | variable | finding | limitation
  "statement": "one-sentence, self-contained statement",
  "synonyms": ["BLEU", "EN-DE"],   // for dedup/retrieval
  "evidence": [ { "quote": "...", "section": "...", "page": ... } ]
}
```

Rules: one statement per point; normalise abbreviations and synonyms in
`synonyms`; if two points say the same thing, merge them — never leave
contradictory duplicates.

## What the note must NOT do

- No paraphrase passed off as a quote: `quote` must be copyable from the paper.
- No numbers that are not in the paper; missing values are `null` + `not reported`.
- No section invented to satisfy a template.
- Every "not reported" / "cannot judge" / "conflicts" statement must be listed
  in the top-level `uncertainty` array with the conflicting locations.
