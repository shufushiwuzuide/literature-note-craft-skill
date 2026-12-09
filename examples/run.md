# Run commands and outputs (EXAMPLE OUTPUTS)

`sample-paper.md` is a **synthetic fixture written only to demonstrate the
interface** — it is NOT a real paper. `sample-note.json` is the corresponding
example note. Both are examples, not official case results.

Environment: Python 3.x, stdlib only (no pdftotext needed for the `.md` input).

## Commands

```
python scripts/parse_paper.py --input examples/sample-paper.md --out work/paper_index.json
python scripts/verify_note.py --note examples/sample-note.json \
    --index work/paper_index.json --out work/verification_report.json
python scripts/smoke_test.py
```

## parse_paper stdout

```json
{"status": "ok", "backend": "text", "pages": 1, "sections": 7, "captions": 0}
```

The 7 sections are the paper's own headings in order: `(front matter)`,
`Abstract`, `1. Introduction`, `2. Methods`, `3. Results`, `4. Discussion`,
`5. Limitations`.

## verify_note stdout

```json
{"status": "pass", "n_quotes": 16, "n_exact": 16, "n_fuzzy": 0, "n_missing": 0,
 "n_section_claims": 16, "n_section_ok": 16, "n_page_mismatch": 0, "coverage": 1.0}
```

All 16 quotes in the note appear verbatim in the paper at the claimed sections.
A paraphrase would fail: changing `reaching 72.4%` to `reaching 73.4%` makes
`verify_note.py` report `n_missing: 1` and exit 1 (tamper detection).

## Sample read-back check (from the verification report)

```json
{
  "path": "paper_card.key_findings.statements[0].evidence[0]",
  "quote": "Yield rose from 41.2% at 20 °C to a maximum of 72.4% at 60 °C, then fell to 55.0% at 80 °C",
  "section": "Abstract",
  "found": true,
  "exact": true,
  "actual_pages": [1]
}
```
