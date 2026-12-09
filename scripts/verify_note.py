#!/usr/bin/env python3
"""verify_note.py — read every note quote back against the parsed paper text.

The literature-note equivalent of "read-back": every key note must point to a
verbatim quote from the source. This script walks the note JSON, collects every
evidence object that carries a "quote", and checks the quote actually appears
in the parsed paper (exact, then whitespace/hyphen/punctuation-insensitive).
It also checks each claimed section heading exists and reports the page where
each quote was really found.

Design rules:
  * a quote that is NOT in the paper is a hard failure (exit 1) — never let a
    paraphrase pass as a verbatim anchor;
  * section/page mismatches are reported as warnings (section auto-detection
    and PDF page offsets are imperfect), not hard failures;
  * the report lists every item with its JSON path so the agent can fix it.

Usage:
  python verify_note.py --note note.json --index paper_index.json [--out report.json]
Exit codes: 0 = all quotes found, 1 = >=1 quote missing, 2 = bad input.
"""
from __future__ import annotations

import argparse
import json
import os
import re
import sys

WORD_RE = re.compile(r"[\w]+", re.UNICODE)


def normalize(s):
    return re.sub(r"\s+", " ", s).strip()


def loose(s):
    """Keep only word chars (letters/digits incl. CJK); drop spaces/punct."""
    return "".join(WORD_RE.findall(s))


def walk_evidence(node, path, out):
    """Recursively collect every dict that has a string 'quote' key."""
    if isinstance(node, dict):
        q = node.get("quote")
        if isinstance(q, str) and q.strip():
            out.append({
                "path": path,
                "quote": normalize(q),
                "section": node.get("section"),
                "page": node.get("page"),
                "paragraph": node.get("paragraph"),
                "kind": node.get("kind"),
            })
        for k, v in node.items():
            walk_evidence(v, "%s.%s" % (path, k) if path else str(k), out)
    elif isinstance(node, list):
        for i, v in enumerate(node):
            walk_evidence(v, "%s[%d]" % (path, i), out)


def find_pages(quote, page_texts):
    """Return 1-based page numbers where the quote appears (exact, then loose)."""
    q, lq = normalize(quote), loose(quote)
    hits = []
    for p in page_texts:
        t, lt = normalize(p["text"]), loose(p["text"])
        if q and q in t:
            hits.append(p["page"])
        elif lq and lq in lt:
            hits.append(p["page"])
    return hits


def section_exists(section, index):
    """Check a claimed section heading appears in the paper."""
    if not section:
        return True, None
    s = normalize(str(section)).lower()
    for sec in index.get("sections", []):
        if normalize(sec["heading"]).lower() == s:
            return True, "auto_section"
    # fall back: heading text appears as a line somewhere
    for p in index.get("pages", []):
        for line in p["text"].splitlines():
            if normalize(line).lower() == s:
                return True, "line_on_page_%d" % p["page"]
    return False, None


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--note", required=True, help="note.json path")
    ap.add_argument("--index", required=True, help="paper_index.json path")
    ap.add_argument("--out", default=None, help="verification report output")
    args = ap.parse_args()

    try:
        with open(args.note, "r", encoding="utf-8-sig") as f:
            note = json.load(f)
        with open(args.index, "r", encoding="utf-8-sig") as f:
            index = json.load(f)
    except (OSError, json.JSONDecodeError) as e:
        print("[verify_note] cannot read inputs: %s" % e, file=sys.stderr)
        sys.exit(2)

    full_text = normalize(index.get("full_text", ""))
    loose_full = loose(full_text)
    page_texts = index.get("pages", [])

    items = []
    walk_evidence(note, "", items)

    checked = []
    for it in items:
        q, lq = it["quote"], loose(it["quote"])
        exact = bool(q) and q in full_text
        fuzzy = (not exact) and bool(lq) and lq in loose_full
        pages = find_pages(it["quote"], page_texts)
        sec_ok, sec_src = section_exists(it["section"], index) if it["section"] else (True, None)
        page_ok = (it["page"] is None) or (not pages) or (pages[0] == it["page"] or
                    abs(pages[0] - it["page"]) <= 1)
        checked.append({
            "path": it["path"], "quote": it["quote"][:160],
            "section": it["section"], "claimed_page": it["page"],
            "found": exact or fuzzy, "exact": exact, "fuzzy": fuzzy,
            "actual_pages": pages, "page_ok": page_ok,
            "section_ok": sec_ok, "section_source": sec_src,
        })

    n_exact = sum(1 for c in checked if c["exact"])
    n_fuzzy = sum(1 for c in checked if c["fuzzy"] and not c["exact"])
    n_missing = sum(1 for c in checked if not c["found"])
    n_section = sum(1 for c in checked if c["section"] is not None)
    n_section_ok = sum(1 for c in checked if c["section"] is not None and c["section_ok"])
    n_page_bad = sum(1 for c in checked if c["claimed_page"] is not None and not c["page_ok"])

    report = {
        "status": "pass" if n_missing == 0 else "fail",
        "n_quotes": len(checked),
        "n_exact": n_exact,
        "n_fuzzy": n_fuzzy,
        "n_missing": n_missing,
        "n_section_claims": n_section,
        "n_section_ok": n_section_ok,
        "n_page_mismatch": n_page_bad,
        "coverage": (len(checked) - n_missing) / len(checked) if checked else 1.0,
        "checked": checked,
    }
    if args.out:
        os.makedirs(os.path.dirname(os.path.abspath(args.out)) or ".", exist_ok=True)
        with open(args.out, "w", encoding="utf-8") as f:
            json.dump(report, f, ensure_ascii=False, indent=1)
    print(json.dumps({k: v for k, v in report.items() if k != "checked"},
                     ensure_ascii=False))
    sys.exit(0 if n_missing == 0 else 1)


if __name__ == "__main__":
    main()
