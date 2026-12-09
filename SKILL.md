---
name: literature-note-craft
description: Read a scientific paper and produce chapter-aligned, field-complete, source-anchored structured notes (paper card, chapter summaries, retrievable knowledge points) with verbatim-quote verification. Parses the PDF into the paper's own section structure, guides the agent to fill research question/data/methods/findings/limitations, and reads every quote back against the source to prove each note points to a real location. Use when a task asks to summarize, take structured notes on, extract knowledge from, or answer questions about a research paper, PDF, or scientific document with evidence anchoring.
---

# Literature note craft: chapter-aligned, source-anchored notes

Turn a real paper into notes that (1) follow the paper's own sections, (2) keep
the research question / data / method conditions / findings / limitations, (3)
point every key claim back to a verbatim quote + page, and (4) are retrievable
and comparable. The failure this skill prevents: a fluent summary whose numbers
and claims cannot be checked against the paper.

The pipeline mirrors "compile, then read back": `parse_paper.py` is the
deterministic compiler (paper -> section-aligned index); the agent writes the
note following `references/note-schema.md`; `verify_note.py` is the independent
reader that checks every quote against the source.

## Step 0 — Read input, write the floor result

Read `/input/case.json` and `task.md` completely. Identify: the paper file(s),
the requested note format / question, and the `output_contract` fields. Read the
actual files — never assume content from file names.

Then write the contract-shaped floor deliverable immediately (survives a later
failure). It mirrors `output_contract` whether dict, list or absent, with every
field explicit-null + a reason:

```bash
python /skills/weekly-skill/scripts/init_result.py \
  --case /input/case.json --work /app/work --output /app/output
```

result.json starts `status: "running"`; Step 6 improves it in place.

## Step 1 — Parse the paper into a section-aligned index

```bash
python /skills/weekly-skill/scripts/parse_paper.py \
  --input <paper.pdf|md|txt> --out /app/work/paper_index.json
```

The index has the paper's OWN `sections` with page ranges, per-page text,
best-effort `paragraphs`, `captions`, and a whitespace-normalised `full_text`
for quote search. On `warning` (scanned PDF) or `error`, follow
`references/reading-playbook.md` before proceeding — never take notes on text
you have not actually read.

## Step 2 — Write the structured note (agent judgement)

Read `references/note-schema.md`, then read the paper (the index plus the actual
PDF text). Write `/app/work/note.json` with:

- `paper` — identity only (title, venue, source file, sha256);
- `paper_card` — research question, data, methods, key findings, limitations,
  and the conditions the conclusions depend on;
- `chapter_summaries` — one per REAL paper section, in reading order;
- `knowledge_points` — retrievable atoms (concept / method / variable / finding /
  limitation) with synonyms for dedup.

Every claim carries an `evidence` object with a **verbatim `quote`** + `section`
+ `page`. Write a first honest version early — do not wait for perfection.

## Step 3 — Verify every quote by read-back

```bash
python /skills/weekly-skill/scripts/verify_note.py \
  --note /app/work/note.json --index /app/work/paper_index.json \
  --out /app/work/verification_report.json
```

Every `quote` must appear in the paper (exact, then whitespace/hyphenation
-insensitive). A missing quote is a hard failure: the note claims text the paper
does not contain. Section/page mismatches are warnings to review.

## Step 4 — Fix failures and re-verify

For each missing quote: open the claimed location, copy the paper's words
verbatim (or drop the claim). Do not paraphrase to "fit" and do not weaken the
verifier. Re-run Step 3 until `status: pass`. In `uncertainty`, record every
`not reported`, `cannot judge` and `conflicting statement` with both locations.

## Step 5 — Export reusable formats

Write `/app/output/note.md` (human-readable Markdown, one section per heading,
each claim followed by its `> quote (section, p.N)`) and `/app/output/note.json`
(the machine-readable note). The JSON is the retrievable artifact; the Markdown
is for reading and reuse in writing.

## Step 6 — Fill result.json (deliver early, improve in place)

Fill the Step 0 scaffold: keep every `output_contract` field AT TOP LEVEL, set
`case_id`, and place produced values. A field that could not be produced stays
explicit null with a reason. Canonical value shapes:

```json
{
  "case_id": "<from case.json>",
  "structured_notes": {"path": "output/note.json",
    "schema": "references/note-schema.md"},
  "evidence_map": {"path": "output/note.json",
    "description": "every claim carries a verbatim quote + section/page anchor"},
  "exported_files": [{"path": "output/note.md", "format": "markdown"},
    {"path": "output/note.json", "format": "json"}],
  "verification_report": {"path": "work/verification_report.json",
    "passed": true, "n_quotes": 12, "n_missing": 0, "coverage": 1.0},
  "sources": [{"file": "<paper.pdf>", "sha256": "...",
    "pages": 12, "sections": ["Abstract", "Introduction", "..."]}],
  "uncertainty": ["limitations not in a separate section; stated in Discussion"],
  "change_records": [{"change": "fixed quote kp-3", "reason": "verify fail",
    "step": "3->4 rerun"}],
  "run_status": "complete | partial",
  "partial_limits": null
}
```

Write a first version as soon as Step 2 produces any output, then improve it.

## Step 7 — Final check

Re-read result.json against `output_contract`: every field present or
explicit-null; note.md and note.json exist; verification report `pass`; every
finding quotes a real page. Then validate the contract mechanically:

```bash
python /skills/weekly-skill/scripts/check_result.py \
  --case /input/case.json --result /app/output/result.json
```

## Reference files

- /skills/weekly-skill/references/note-schema.md — note JSON contract + field rules
- /skills/weekly-skill/references/reading-playbook.md — failure/exception matrix
- /skills/weekly-skill/examples/ — worked example (input, note, report)

## Dependencies

Python 3 stdlib only for parse/verify (pdftotext preferred, pdfplumber/pypdf
fallback). No network access needed. PDF text extraction runs via
`pdf-text-tool`/`pdftotext`; OCR for scanned pages uses `ocr-tool`.
