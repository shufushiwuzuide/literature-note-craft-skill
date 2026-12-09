# Literature Note Craft — chapter-aligned, source-anchored notes

A Skill for the Playground task **阅读10｜文献总结与结构化笔记** (literature
summarisation and structured notes). It turns a real paper into notes that
follow the paper's own sections, keep the research question / data / method
conditions / findings / limitations, and point every key claim back to a
verbatim quote + page — and it proves the pointing by reading every quote back
out of the parsed text.

The failure this skill prevents: a fluent summary whose numbers and claims
cannot be checked against the paper.

## What it does

1. **Chapter alignment (对得上)** — `parse_paper.py` extracts the paper's OWN
   section headings with page ranges; the note is organised under those
   headings, not a generic template.
2. **Key-info retention (留得住)** — `references/note-schema.md` defines a
   paper card (research question, data, methods, key findings, limitations,
   conclusion conditions) plus chapter summaries and knowledge points.
3. **Source anchoring (找得回)** — every claim carries an `evidence` object with
   a **verbatim `quote`** + section + page. `verify_note.py` reads every quote
   back against the parsed paper (exact, then whitespace/hyphenation
   -insensitive) and fails hard on a quote the paper does not contain.
4. **Reusability (用得上)** — output is JSON (retrievable, comparable) plus
   Markdown (readable), with a fixed schema and synonyms for dedup.

## Layout

```
SKILL.md                       # agent-facing workflow (start here)
README.md                      # this file
references/
  note-schema.md               # note JSON contract + field rules + anchor format
  reading-playbook.md          # failure/exception matrix (scanned, 2-col, long, non-English, ...)
scripts/
  parse_paper.py               # paper -> section-aligned, page-annotated index
  verify_note.py               # read-back verification of every quote/anchor
  init_result.py               # contract-shaped result.json scaffold (floor deliverable)
  check_result.py              # result.json vs case output_contract validation
  smoke_test.py                # end-to-end self-check on the bundled example
examples/
  sample-paper.md              # synthetic fixture (clearly marked, NOT a real paper)
  sample-note.json             # example note (marked as example)
  run.md                       # commands + example outputs
GITHUB_URL.txt
```

## Requirements

- Python 3 stdlib only for parse/verify; `pdftotext` preferred for PDFs
  (`pdfplumber` / `pypdf` fallback). No network access needed at runtime.
- Scanned (image-only) PDFs are flagged for OCR (`ocr-tool`) — see
  `references/reading-playbook.md`.

## Quick start (the full chain)

```
python scripts/parse_paper.py --input paper.pdf --out work/paper_index.json
python scripts/verify_note.py --note note.json --index work/paper_index.json --out work/verification_report.json
python scripts/smoke_test.py
```

Contract handling (case start / end):

```
python scripts/init_result.py --case /input/case.json --work /app/work --output /app/output
python scripts/check_result.py --case /input/case.json --result /app/output/result.json
```

## Method

The core is **compile, then read back against the compiled output**:
`parse_paper.py` is the deterministic compiler (paper → section-aligned index);
the agent writes the note following `note-schema.md`; `verify_note.py` is the
independent reader that checks every quote. The agent's scientific judgement is
exercised at exactly two points — reading the paper and writing the note
(Step 2) — while the anchor verification is fully automatic. A quote that is
not in the paper is a hard failure, not a warning: a paraphrase must never pass
as a verbatim anchor.

## Limitations

- `parse_paper.py` section auto-detection is best-effort (numbered + known
  headings); unnumbered, unusual headings are still citeable because the
  verifier checks the quote first and treats section/page as soft warnings.
- Page numbers are PDF 1-based page indices and can differ from the paper's
  printed numbering; the verifier reports the page where the quote was really
  found.
- This skill does not judge the paper's quality or statistics; it records what
  the paper states, with `not reported` for what it does not.

## Maintenance / self-check

Run `python scripts/smoke_test.py` after any change; it parses and verifies the
bundled example and fails on any regression. The example (`sample-paper.md`) is
a synthetic fixture, clearly marked as not a real paper.
