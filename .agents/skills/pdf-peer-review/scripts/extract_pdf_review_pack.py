#!/usr/bin/env python3
"""Extract structured text, metadata, rigor markers, defect flags, and PNGs for PDF peer review."""

from __future__ import annotations

import argparse
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path
from typing import Dict, List, Set

WATERMARK_LABELS = (
    "TECHNICAL REPORT",
    "SUMMARY PAPER",
    "PREPRINT",
    "TECHNICAL BRIEF",
    "ANONYMOUS BRIEF",
    "WORKING PAPER",
    "TECHNICAL NOTE",
    "DRAFT",
)

HEADING_RE = re.compile(
    r"^\s*(?:(\d+(?:\.\d+){0,2})\s+([A-Z][^\n]{2,85})|(Abstract|References|Appendix|Conclusion|Limitations|Discussion)\b[^\n]{0,40})\s*$"
)
FIG_REF_RE = re.compile(r"\b(?:Figure|Fig\.)\s*\d+\b")
TAB_REF_RE = re.compile(r"\b(?:Table|Tab\.)\s*\d+\b")
ALG_REF_RE = re.compile(r"\b(?:Algorithm|Alg\.|Pseudocode:)\s*\d*\b")
PROP_REF_RE = re.compile(r"\b(?:Proposition|Theorem|Lemma)\s*\d+\b")

DEFECT_PATTERNS = {
    "unresolved_ref_qq": re.compile(r"(?<![A-Za-z0-9])\?\?(?![A-Za-z0-9?])"),
    "unresolved_cite_bracket": re.compile(r"\[\?\]"),
    "placeholder_todo": re.compile(r"\b(?:TODO|TBD|FIXME)\b"),
}

RIGOR_PATTERNS = {
    "confidence_intervals": re.compile(r"\b(?:95\s*%\s*CI|confidence interval|paired\s+95|bootstrap)\b", re.IGNORECASE),
    "ablations": re.compile(r"\bablat(?:ion|ions|ed)\b", re.IGNORECASE),
    "leakage_or_overlap_audit": re.compile(r"\b(?:leak(?:age|y)?|overlap(?:s|ping)?|contaminat(?:ed|ion)|deduplicat(?:ed|ion))\b", re.IGNORECASE),
    "limitations_or_caveats": re.compile(r"\b(?:limitation(?:s)?|caveat(?:s)?|regression(?:s)?|unseen|pending)\b", re.IGNORECASE),
    "negative_results": re.compile(r"\b(?:negative result(?:s)?|discarded|plateau(?:s|ed)?|fail(?:s|ed|ure)?|anti-correlat)\b", re.IGNORECASE),
    "repo_links": re.compile(r"(?:github\.com/|gitlab\.com/|huggingface\.co/)", re.IGNORECASE),
    "statistical_tests": re.compile(r"\b(?:p\s*[<=>]\s*0\.\d+|spearman|pearson|wilcoxon|mcnemar|t-test|auroc)\b", re.IGNORECASE),
}


def parse_pdfinfo(pdf_path: Path) -> Dict[str, str]:
    info: Dict[str, str] = {}
    out = subprocess.check_output(["pdfinfo", str(pdf_path)], stderr=subprocess.DEVNULL, text=True)
    for line in out.splitlines():
        if ":" in line:
            k, v = line.split(":", 1)
            info[k.strip()] = v.strip()
    return info


def extract_page_text(pdf_path: Path, page_num: int) -> str:
    res = subprocess.run(
        ["pdftotext", "-f", str(page_num), "-l", str(page_num), str(pdf_path), "-"],
        capture_output=True,
        text=True,
        check=False,
    )
    return res.stdout if res.returncode == 0 else ""


def infer_doc_type(pdf_path: Path, full_text: str, page_count: int) -> str:
    name = pdf_path.stem.lower()
    upper_head = full_text[:6000].upper()
    if "minimized" in name or "TECHNICAL BRIEF" in upper_head or "ANONYMOUS BRIEF" in upper_head:
        return "minimized-brief"
    if "technical-report" in name or "TECHNICAL REPORT" in upper_head or (page_count >= 18 and "TABLE OF CONTENTS" in upper_head):
        return "technical-report"
    if "SUMMARY PAPER" in upper_head or "PREPRINT" in upper_head or "ABSTRACT" in upper_head:
        return "academic-paper"
    return "general-pdf"


def detect_watermark(pages_text: List[str]) -> Dict[str, object]:
    if not pages_text:
        return {"present": False, "matched_labels": [], "compiled_dates": [], "pages_with_label": 0}
    matched: Set[str] = set()
    dates: Set[str] = set()
    pages_with = 0
    date_re = re.compile(r"Compiled:\s*([A-Z][a-z]+\s+\d{1,2},\s+\d{4}|\d{4}-\d{2}-\d{2})")
    for text in pages_text:
        upper = text.upper()
        found_on_page = False
        for lbl in WATERMARK_LABELS:
            if lbl in upper:
                matched.add(lbl)
                found_on_page = True
        if found_on_page:
            pages_with += 1
        for dm in date_re.finditer(text):
            dates.add(dm.group(1))
    return {
        "present": bool(matched),
        "matched_labels": sorted(matched),
        "compiled_dates": sorted(dates),
        "pages_with_label": pages_with,
    }


def render_pages(pdf_path: Path, pages_dir: Path, page_nums: List[int], dpi: int) -> List[str]:
    if pages_dir.exists():
        shutil.rmtree(pages_dir)
    pages_dir.mkdir(parents=True, exist_ok=True)
    rendered: List[str] = []
    for p in sorted(set(page_nums)):
        prefix = pages_dir / f"page-{p:03d}"
        subprocess.run(
            ["pdftoppm", "-png", "-r", str(dpi), "-f", str(p), "-l", str(p), "-singlefile", str(pdf_path), str(prefix)],
            check=False,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )
        out_png = prefix.with_suffix(".png")
        if out_png.is_file():
            rendered.append(str(out_png))
    return rendered


def main() -> int:
    ap = argparse.ArgumentParser(description="Extract structured review pack from a PDF for conference-style peer review.")
    ap.add_argument("pdf_path", type=Path, help="Path to PDF file")
    ap.add_argument("--out-dir", type=Path, default=None, help="Optional directory to write review_pack.json, pages_text.txt, and rendered PNGs")
    ap.add_argument("--render-pages", choices=["none", "key", "all"], default="none", help="Pages to rasterize when --out-dir is set")
    ap.add_argument("--dpi", type=int, default=130, help="Rasterization DPI for rendered pages (default: 130)")
    ap.add_argument("--json", action="store_true", help="Emit JSON summary to stdout")
    ap.add_argument("--strict", action="store_true", help="Exit 1 if unresolved defect markers (??, [?], TODO, TBD, FIXME) appear")
    args = ap.parse_args()

    pdf_path = args.pdf_path.resolve()
    if not pdf_path.is_file():
        print(f"[FAIL] PDF not found: {pdf_path}", file=sys.stderr)
        return 2

    info = parse_pdfinfo(pdf_path)
    page_count = int(info.get("Pages", "0"))
    pages_text: List[str] = [extract_page_text(pdf_path, p) for p in range(1, page_count + 1)]
    full_text = "\n".join(pages_text)

    words_per_page = [len(t.split()) for t in pages_text]
    headings: List[Dict[str, object]] = []
    fig_hits: Set[str] = set()
    tab_hits: Set[str] = set()
    alg_hits: Set[str] = set()
    prop_hits: Set[str] = set()
    key_pages: Set[int] = {1, page_count} if page_count >= 1 else set()
    defects: Dict[str, List[str]] = {k: [] for k in DEFECT_PATTERNS}

    for idx, text in enumerate(pages_text, start=1):
        for fm in FIG_REF_RE.finditer(text):
            fig_hits.add(re.sub(r"\s+", " ", fm.group(0).replace("Fig.", "Figure")))
            if len(key_pages) < 12:
                key_pages.add(idx)
        for tm in TAB_REF_RE.finditer(text):
            tab_hits.add(re.sub(r"\s+", " ", tm.group(0).replace("Tab.", "Table")))
            if len(key_pages) < 12:
                key_pages.add(idx)
        for am in ALG_REF_RE.finditer(text):
            alg_hits.add(re.sub(r"\s+", " ", am.group(0)))
        for pm in PROP_REF_RE.finditer(text):
            prop_hits.add(re.sub(r"\s+", " ", pm.group(0)))

        for line in text.splitlines():
            s = line.strip()
            if s and HEADING_RE.match(s) and len(headings) < 60:
                headings.append({"page": idx, "heading": s})
            for d_name, d_re in DEFECT_PATTERNS.items():
                if d_re.search(s):
                    defects[d_name].append(f"p.{idx}: {s[:95]}")

    rigor_counts = {k: len(pat.findall(full_text)) for k, pat in RIGOR_PATTERNS.items()}
    watermark = detect_watermark(pages_text)
    doc_type = infer_doc_type(pdf_path, full_text, page_count)
    total_defects = sum(len(v) for v in defects.values())

    rendered_files: List[str] = []
    if args.out_dir is not None:
        out_dir = args.out_dir.resolve()
        out_dir.mkdir(parents=True, exist_ok=True)
        pages_txt_path = out_dir / "pages_text.txt"
        with pages_txt_path.open("w", encoding="utf-8") as fh:
            for idx, text in enumerate(pages_text, start=1):
                fh.write(f"\n===== PAGE {idx} / {page_count} =====\n")
                fh.write(text)
        if args.render_pages == "all":
            rendered_files = render_pages(pdf_path, out_dir / "pages", list(range(1, page_count + 1)), args.dpi)
        elif args.render_pages == "key":
            rendered_files = render_pages(pdf_path, out_dir / "pages", sorted(key_pages), args.dpi)

    pack = {
        "pdf": str(pdf_path),
        "bytes": pdf_path.stat().st_size,
        "pages": page_count,
        "page_size": info.get("Page size", "unknown"),
        "creation_date": info.get("CreationDate", "unknown"),
        "inferred_doc_type": doc_type,
        "total_words": sum(words_per_page),
        "avg_words_per_page": round(sum(words_per_page) / max(1, page_count), 1),
        "watermark": watermark,
        "counts": {
            "headings_detected": len(headings),
            "figures_referenced": len(fig_hits),
            "tables_referenced": len(tab_hits),
            "algorithms_referenced": len(alg_hits),
            "propositions_referenced": len(prop_hits),
            "draft_defects": total_defects,
        },
        "rigor_markers": rigor_counts,
        "defects": {k: v[:20] for k, v in defects.items() if v},
        "headings_sample": headings[:25],
        "rendered_pages": rendered_files,
    }

    if args.out_dir is not None:
        (args.out_dir.resolve() / "review_pack.json").write_text(json.dumps(pack, indent=2), encoding="utf-8")

    if args.json:
        print(json.dumps(pack, indent=2))
    else:
        print(f"PDF: {pdf_path.name} | Type: {doc_type} | Pages: {page_count} | Words: {pack['total_words']:,} ({pack['avg_words_per_page']}/p)")
        wm_lbls = ", ".join(watermark["matched_labels"]) if watermark["present"] else "NONE"
        wm_dates = ", ".join(watermark["compiled_dates"]) if watermark["compiled_dates"] else "n/a"
        print(f"Watermark text: {wm_lbls} | Pages matched: {watermark['pages_with_label']}/{page_count} | Compiled: {wm_dates}")
        print(
            f"Structure: {len(fig_hits)} figs, {len(tab_hits)} tabs, "
            f"{len(alg_hits)} algs/pseudocode, {len(prop_hits)} props/thms"
        )
        print(
            "Rigor markers: "
            + ", ".join(f"{k}={v}" for k, v in rigor_counts.items())
        )
        print(f"Draft/build defects (??, [?], TODO, TBD, FIXME): {total_defects}")
        for d_name, hits in defects.items():
            if hits:
                print(f"  [{d_name}] {len(hits)} hit(s):")
                for h in hits[:5]:
                    print(f"    - {h}")
        if rendered_files:
            print(f"Rendered PNGs ({len(rendered_files)}): {args.out_dir.resolve() / 'pages'}")

    if args.strict and total_defects > 0:
        print("\n[REVIEW PACK STRICT CHECK FAILED]")
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
