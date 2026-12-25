#!/usr/bin/env python3
"""Scan a PDF for unexpanded acronyms, abrupt code/schema tokens, and jargon-dense pages."""

from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
from collections import Counter
from pathlib import Path
from typing import Dict, List, Tuple

ACRONYM_IGNORE = {
    "A", "I", "II", "III", "IV", "V", "VI", "VII", "VIII", "IX", "X",
    "AI", "ML", "CS", "ID", "VS", "PDF", "URL", "DOI", "FAQ", "FIG", "TAB", "EQ",
    "SEC", "PR", "CSV", "JSON", "YAML", "HTTP", "HTTPS", "API", "CLI", "CPU", "GPU",
    "RAM", "VRAM", "SSD", "GB", "MB", "KB", "MS", "PX", "NM", "MM", "CM", "HZ",
    "OK", "NA", "ND", "AM", "PM", "US", "UK", "EU", "TO", "IN", "OF", "ON", "AT",
    "BY", "OR", "AS", "IS", "IT", "NO", "YES", "MAX", "MIN", "AVG", "STD", "SUM",
    "TOP", "ALL", "END", "FOR", "AND", "THE", "NOT", "NEW", "OLD", "RAW", "REF",
    "TECHNICAL", "REPORT", "SUMMARY", "PAPER", "PREPRINT", "BRIEF", "ANONYMOUS",
    "COMPILED", "ABSTRACT", "REFERENCES", "APPENDIX", "CONTENTS", "FIGURES",
    "TABLES", "TABLE", "FIGURE", "SECTION", "ALGORITHM", "PSEUDOCODE", "INPUTS",
    "OUTPUT", "OUTPUTS", "KEY", "TAKEAWAY", "PRIMER", "TRAP", "NOTE", "DATA",
}

ACRONYM_RE = re.compile(r"\b([A-Z][A-Z0-9]{1,7})\b")
IDENT_RE = re.compile(r"\b([A-Za-z][A-Za-z0-9]*_[A-Za-z0-9_]+|[a-z]+-[a-z0-9]+-[a-z0-9-]+)\b")
MATH_GLYPH_RE = re.compile(r"[=<>±×÷≈≠≤≥∑∏√∈∉∀∃→↔λσμρτδϵεαβγθωφψΔΣΩ]")
TRIGGER_PATTERNS = {
    "indexing_mentions": re.compile(r"\b(?:0-index|1-index|zero-index|one-index|rank\s+0|rank\s+1)\b", re.IGNORECASE),
    "missing_value_mentions": re.compile(r"\b(?:NaN|null|missing\s+value|zero-fill|fallback|default\s+value)\b", re.IGNORECASE),
    "zscore_norm_mentions": re.compile(r"\b(?:z-score|zscore|softmax|normaliz(?:ed|ation)|same-formula)\b", re.IGNORECASE),
    "gate_threshold_mentions": re.compile(r"\b(?:threshold|gating|gate|override|rollback|cutoff)\b", re.IGNORECASE),
    "unresolved_markers": re.compile(r"(?:\[\?\]|(?<![A-Za-z0-9])\?\?(?![A-Za-z0-9?])|\b(?:TODO|TBD|FIXME)\b)"),
}


def get_page_count(pdf_path: Path) -> int:
    out = subprocess.check_output(["pdfinfo", str(pdf_path)], stderr=subprocess.DEVNULL, text=True)
    for line in out.splitlines():
        if line.startswith("Pages:"):
            return int(line.split(":", 1)[1].strip())
    return 0


def extract_page_text(pdf_path: Path, page_num: int) -> str:
    res = subprocess.run(
        ["pdftotext", "-f", str(page_num), "-l", str(page_num), str(pdf_path), "-"],
        capture_output=True,
        text=True,
        check=False,
    )
    return res.stdout if res.returncode == 0 else ""


def is_expanded_near(text: str, term: str) -> bool:
    """Heuristic: check for '... (TERM)' or 'TERM (...)' or 'TERM:' definition patterns."""
    esc = re.escape(term)
    patterns = (
        rf"\b[A-Za-z][A-Za-z0-9\-/ ]{{3,65}}\({esc}(?:\s*[,;][^)]*)?\)",
        rf"\b{esc}\s*\([A-Za-z][A-Za-z0-9\-/ ,;]{{4,65}}\)",
        rf"\b{esc}\s+stands for\b",
        rf"\b{esc}\s*:\s+[A-Z]",
    )
    return any(re.search(p, text) for p in patterns)


def main() -> int:
    ap = argparse.ArgumentParser(description="Scan a PDF for unexpanded acronyms, abrupt identifiers, and dense pages.")
    ap.add_argument("pdf_path", type=Path, help="Path to PDF file")
    ap.add_argument("--top", type=int, default=20, help="Max items to report per list (default: 20)")
    ap.add_argument("--json", action="store_true", help="Emit JSON output")
    args = ap.parse_args()

    pdf_path = args.pdf_path.resolve()
    if not pdf_path.is_file():
        print(f"[FAIL] PDF not found: {pdf_path}", file=sys.stderr)
        return 2

    page_count = get_page_count(pdf_path)
    pages_text = [extract_page_text(pdf_path, p) for p in range(1, page_count + 1)]

    acronym_counts: Counter[str] = Counter()
    acronym_first: Dict[str, int] = {}
    acronym_expanded_at: Dict[str, int] = {}
    ident_counts: Counter[str] = Counter()
    ident_first: Dict[str, int] = {}
    page_density: List[Tuple[int, float, int, int, int]] = []
    trigger_counts: Counter[str] = Counter()

    for idx, text in enumerate(pages_text, start=1):
        words = max(1, len(text.split()))
        page_acros = 0
        for m in ACRONYM_RE.finditer(text):
            term = m.group(1)
            if term in ACRONYM_IGNORE or term.isdigit():
                continue
            if not any(c.isalpha() for c in term):
                continue
            acronym_counts[term] += 1
            page_acros += 1
            if term not in acronym_first:
                acronym_first[term] = idx
            if term not in acronym_expanded_at and is_expanded_near(text, term):
                acronym_expanded_at[term] = idx

        page_idents = 0
        for m in IDENT_RE.finditer(text):
            ident = m.group(1)
            if len(ident) < 4 or ident.startswith("__"):
                continue
            ident_counts[ident] += 1
            page_idents += 1
            if ident not in ident_first:
                ident_first[ident] = idx

        glyphs = len(MATH_GLYPH_RE.findall(text))
        # Density heuristic weighted toward acronyms, code tokens, and math operators per 100 words.
        score = round(((page_acros * 1.4) + (page_idents * 2.0) + (glyphs * 0.8)) / (words / 100.0), 2)
        page_density.append((idx, score, page_acros, page_idents, glyphs))

        for t_name, t_re in TRIGGER_PATTERNS.items():
            trigger_counts[t_name] += len(t_re.findall(text))

    unexpanded = []
    late_expanded = []
    for term, count in acronym_counts.most_common():
        first_p = acronym_first[term]
        exp_p = acronym_expanded_at.get(term)
        if exp_p is None and count >= 2:
            unexpanded.append({"term": term, "count": count, "first_page": first_p})
        elif exp_p is not None and exp_p > first_p and count >= 2:
            late_expanded.append({"term": term, "count": count, "first_page": first_p, "expanded_page": exp_p})

    top_idents = [
        {"identifier": ident, "count": count, "first_page": ident_first[ident]}
        for ident, count in ident_counts.most_common(args.top)
    ]
    dense_pages = [
        {"page": p, "density_score": s, "acronyms": a, "identifiers": i, "math_glyphs": g}
        for p, s, a, i, g in sorted(page_density, key=lambda x: x[1], reverse=True)[: min(8, page_count)]
    ]

    result = {
        "pdf": str(pdf_path),
        "pages": page_count,
        "unique_acronyms": len(acronym_counts),
        "unique_identifiers": len(ident_counts),
        "unexpanded_acronyms": unexpanded[: args.top],
        "late_expanded_acronyms": late_expanded[: args.top],
        "top_identifiers": top_idents,
        "densest_pages": dense_pages,
        "confusion_triggers": dict(trigger_counts),
    }

    if args.json:
        print(json.dumps(result, indent=2))
    else:
        print(f"PDF: {pdf_path.name} ({page_count} pages) | Acronyms: {len(acronym_counts)} | Identifiers: {len(ident_counts)}")
        print("Top jargon/symbol-dense pages:")
        for dp in dense_pages[:5]:
            print(
                f"  - p.{dp['page']}: score={dp['density_score']} "
                f"(acronyms={dp['acronyms']}, idents={dp['identifiers']}, math={dp['math_glyphs']})"
            )
        print(f"Unexpanded recurring acronyms (showing up to {min(10, args.top)} of {len(unexpanded)}):")
        for item in unexpanded[: min(10, args.top)]:
            print(f"  - {item['term']} (count={item['count']}, first p.{item['first_page']})")
        if late_expanded:
            print(f"Late-expanded acronyms ({len(late_expanded)} total):")
            for item in late_expanded[: min(6, args.top)]:
                print(
                    f"  - {item['term']} (first p.{item['first_page']}, "
                    f"expanded p.{item['expanded_page']}, count={item['count']})"
                )
        if top_idents:
            print(f"Top code/schema identifiers (showing up to {min(8, args.top)}):")
            for item in top_idents[: min(8, args.top)]:
                print(f"  - {item['identifier']} (count={item['count']}, first p.{item['first_page']})")
        print("Confusion triggers: " + ", ".join(f"{k}={v}" for k, v in trigger_counts.items()))

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
