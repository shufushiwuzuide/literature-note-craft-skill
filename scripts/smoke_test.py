#!/usr/bin/env python3
"""smoke_test.py — end-to-end self-check: paper -> index -> note -> verify.

Runs parse_paper.py + verify_note.py on the bundled example and fails (exit 1)
if any step fails. This is the "does it still work after a change" gate and
documents the exact runtime call sequence.

Usage:
  python smoke_test.py [--work DIR]
Exit: 0 = example passes; 1 = a step failed.
"""
from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SKILL = os.path.dirname(HERE)


def run(cmd):
    return subprocess.run(cmd, capture_output=True, text=True, timeout=300)


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--work", default=os.path.join(os.getcwd(), "smoke_work"))
    args = ap.parse_args()
    os.makedirs(args.work, exist_ok=True)

    paper = os.path.join(SKILL, "examples", "sample-paper.md")
    note = os.path.join(SKILL, "examples", "sample-note.json")
    index = os.path.join(args.work, "paper_index.json")
    report = os.path.join(args.work, "verification_report.json")

    steps = {}
    r = run([sys.executable, os.path.join(HERE, "parse_paper.py"),
             "--input", paper, "--out", index])
    steps["parse_paper"] = r.returncode
    if r.returncode != 0:
        print(json.dumps({"smoke": "literature-note-craft", "status": "FAIL",
                          "steps": steps, "error": r.stdout[-300:]},
                         ensure_ascii=False, indent=2))
        sys.exit(1)

    r = run([sys.executable, os.path.join(HERE, "verify_note.py"),
             "--note", note, "--index", index, "--out", report])
    steps["verify_note"] = r.returncode
    ok = steps["parse_paper"] == 0 and steps["verify_note"] == 0
    summary = json.loads(r.stdout) if r.stdout.strip() else {}
    print(json.dumps({"smoke": "literature-note-craft",
                      "status": "OK" if ok else "FAIL",
                      "steps": steps,
                      "verify_summary": summary},
                     ensure_ascii=False, indent=2))
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
