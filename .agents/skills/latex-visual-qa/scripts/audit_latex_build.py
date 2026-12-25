#!/usr/bin/env python3
"""Audit a compiled LaTeX project directory for build, log, and source-hygiene issues."""

from __future__ import annotations

import argparse
import re
import subprocess
import sys
from pathlib import Path
from typing import List, Tuple

RAW_UNICODE_HAZARDS = {
    "→": r"\to",
    "←": r"\leftarrow",
    "↔": r"\leftrightarrow",
    "×": r"\times",
    "≥": r"\ge",
    "≤": r"\le",
    "±": r"\pm",
    "≈": r"\approx",
    "—": "---",
    "–": "--",
    "−": "-",
    "·": r"\cdot",
}

OVERFULL_RE = re.compile(r"Overfull \\hbox \(([0-9.]+)pt too wide\)")


def collect_stem_tex_files(root: Path, stem: str) -> List[Path]:
    """Trace root/<stem>.tex and all recursively \\input/\\include-d .tex files."""
    entry = root / f"{stem}.tex"
    if not entry.is_file():
        return sorted(root.rglob("*.tex"))

    input_re = re.compile(r"\\(?:input|include)\s*\{([^}]+)\}")
    visited: set[Path] = set()
    ordered: List[Path] = []
    stack: List[Path] = [entry.resolve()]

    while stack:
        current = stack.pop()
        if current in visited or not current.is_file():
            continue
        visited.add(current)
        ordered.append(current)

        text = current.read_text(encoding="utf-8", errors="replace")
        found: List[Path] = []
        for line in text.splitlines():
            if line.lstrip().startswith("%"):
                continue
            code = re.split(r"(?<!\\)%", line, maxsplit=1)[0]
            for m in input_re.finditer(code):
                raw_target = m.group(1).strip()
                if not raw_target or "\\" in raw_target:
                    continue
                target = Path(raw_target)
                candidates = []
                if target.is_absolute():
                    candidates.append(target)
                    if target.suffix != ".tex":
                        candidates.append(target.with_suffix(".tex"))
                else:
                    for base in (root, current.parent):
                        c = base / target
                        candidates.append(c)
                        if target.suffix != ".tex":
                            candidates.append(c.with_suffix(".tex"))
                for cand in candidates:
                    if cand.is_file():
                        resolved = cand.resolve()
                        if resolved not in visited:
                            found.append(resolved)
                        break
        # Preserve reading order on stack
        stack.extend(reversed(found))

    return ordered


def audit_tex_sources(root: Path, tex_files: List[Path]) -> Tuple[List[str], List[str], List[str], List[str], List[str]]:
    unicode_hits: List[str] = []
    resize_tabularx_hits: List[str] = []
    bad_footnote_hits: List[str] = []
    dup_label_hits: List[str] = []
    algobox_contract_hits: List[str] = []
    tab_env_re = re.compile(r"\\(begin|end)\{(tabularx?|longtable)\}")
    box_env_re = re.compile(r"\\(begin|end)\{(tcolorbox|primerbox|pitfallbox|keytakeaway|algobox)\}")
    footnote_re = re.compile(r"\\(?:footnote|refnote)\s*(?:\[[^\]]*\])?\{")
    caption_re = re.compile(r"\\caption\s*(?:\[[^\]]*\])?\{")
    label_re = re.compile(r"\\label\{([^}]+)\}")
    labels_seen: dict[str, str] = {}

    for tex in tex_files:
        try:
            rel = str(tex.relative_to(root))
        except ValueError:
            rel = str(tex)
        lines = tex.read_text(encoding="utf-8", errors="replace").splitlines()
        joined = "\n".join(lines)
        if re.search(r"\\resizebox\{[^}]*\}\{[^}]*\}\s*\{%\s*\\begin\{tabularx\}", joined, re.DOTALL):
            resize_tabularx_hits.append(rel)

        # Check algobox Inputs/Output contract
        for m in re.finditer(r"\\begin\{algobox\}(.*?)\\end\{algobox\}", joined, re.DOTALL):
            body = m.group(1)
            line_no = joined[: m.start()].count("\n") + 1
            missing = []
            if "Inputs:" not in body:
                missing.append("Inputs:")
            if "Output:" not in body and "Outputs:" not in body:
                missing.append("Output:")
            if missing:
                algobox_contract_hits.append(f"{rel}:{line_no}: algobox missing {', '.join(missing)}")

        tab_depth = 0
        box_depth = 0
        for idx, line in enumerate(lines, start=1):
            stripped = line.lstrip()
            if stripped.startswith("%"):
                continue
            code = re.split(r"(?<!\\)%", line, maxsplit=1)[0]
            for m in tab_env_re.finditer(code):
                tab_depth = tab_depth + 1 if m.group(1) == "begin" else max(0, tab_depth - 1)
            for m in box_env_re.finditer(code):
                box_depth = box_depth + 1 if m.group(1) == "begin" else max(0, box_depth - 1)
            if footnote_re.search(code):
                if tab_depth > 0:
                    bad_footnote_hits.append(f"{rel}:{idx}: \\footnote/\\refnote inside tabular/longtable")
                elif box_depth > 0:
                    bad_footnote_hits.append(f"{rel}:{idx}: \\footnote/\\refnote inside tcolorbox/callout")
                elif caption_re.search(code):
                    bad_footnote_hits.append(f"{rel}:{idx}: \\footnote/\\refnote inside \\caption")
            for lm in label_re.finditer(code):
                lbl = lm.group(1).strip()
                if lbl in labels_seen:
                    dup_label_hits.append(f"{rel}:{idx}: duplicate \\label{{{lbl}}} (first at {labels_seen[lbl]})")
                else:
                    labels_seen[lbl] = f"{rel}:{idx}"
            for ch, repl in RAW_UNICODE_HAZARDS.items():
                if ch in code:
                    unicode_hits.append(f"{rel}:{idx}: raw '{ch}' (use {repl})")
    return unicode_hits, resize_tabularx_hits, bad_footnote_hits, dup_label_hits, algobox_contract_hits


def audit_log(log_path: Path, max_overfull_pt: float) -> dict:
    text = log_path.read_text(encoding="utf-8", errors="replace")
    lines = text.splitlines()

    fatal_errors = [f"L{i+1}: {ln}" for i, ln in enumerate(lines) if ln.startswith("!") or re.match(r"^\./.*\.tex:\d+:", ln)]
    undefined_refs = [
        f"L{i+1}: {ln}"
        for i, ln in enumerate(lines)
        if (
            "Undefined" in ln
            or "undefined references" in ln.lower()
            or "undefined citations" in ln.lower()
            or re.search(r"Citation\s+['`].+['']\s+on page\s+\d+\s+undefined", ln)
            or re.search(r"Citation\s+.+\s+undefined", ln)
        )
    ]
    rerun_warns = [f"L{i+1}: {ln}" for i, ln in enumerate(lines) if "Rerun to get" in ln]

    overfull_bad: List[str] = []
    overfull_minor: List[str] = []
    for i, ln in enumerate(lines):
        m = OVERFULL_RE.search(ln)
        if m:
            pts = float(m.group(1))
            entry = f"L{i+1}: {pts:.2f}pt -> {ln}"
            if pts > max_overfull_pt:
                overfull_bad.append(entry)
            else:
                overfull_minor.append(entry)

    return dict(
        fatal_errors=fatal_errors,
        undefined_refs=undefined_refs,
        rerun_warns=rerun_warns,
        overfull_bad=overfull_bad,
        overfull_minor=overfull_minor,
    )


def audit_watermark(tex_files: List[Path]) -> Tuple[bool, List[str]]:
    """Check whether the stem's .tex tree loads eso-pic and defines \\AddToShipoutPictureBG."""
    eso_re = re.compile(r"\\usepackage(?:\[[^\]]*\])?\{[^}]*\beso-pic\b[^}]*\}")
    bg_re = re.compile(r"\\AddToShipoutPictureBG\b")
    has_eso = False
    has_bg = False

    for tex in tex_files:
        for line in tex.read_text(encoding="utf-8", errors="replace").splitlines():
            if line.lstrip().startswith("%"):
                continue
            code = re.split(r"(?<!\\)%", line, maxsplit=1)[0]
            if eso_re.search(code):
                has_eso = True
            if bg_re.search(code):
                has_bg = True
            if has_eso and has_bg:
                return True, []

    missing: List[str] = []
    if not has_eso:
        missing.append(r"\usepackage{eso-pic} not found in stem .tex tree")
    if not has_bg:
        missing.append(r"\AddToShipoutPictureBG not found in stem .tex tree")
    return False, missing


def audit_blg(blg_path: Path) -> List[str]:
    if not blg_path.is_file():
        return []
    issues: List[str] = []
    for idx, ln in enumerate(blg_path.read_text(encoding="utf-8", errors="replace").splitlines(), start=1):
        if ln.startswith("Warning--") or "I found no" in ln or "error message" in ln.lower():
            issues.append(f"{blg_path.name}:{idx}: {ln}")
    return issues


def get_pdf_pages(pdf_path: Path) -> str:
    try:
        out = subprocess.check_output(["pdfinfo", str(pdf_path)], stderr=subprocess.DEVNULL, text=True)
        for ln in out.splitlines():
            if ln.startswith("Pages:"):
                return ln.split(":", 1)[1].strip()
    except Exception:
        pass
    return "unknown"


def main() -> int:
    ap = argparse.ArgumentParser(description="Audit compiled LaTeX build log and .tex source hygiene.")
    ap.add_argument("report_dir", type=Path, help="Directory containing <stem>.tex, <stem>.log, and <stem>.pdf")
    ap.add_argument("--stem", type=str, default="main", help="Main document stem (default: main)")
    ap.add_argument("--max-overfull-pt", type=float, default=2.0, help="Fail if overfull hbox exceeds this width in pt")
    ap.add_argument("--all-tex", action="store_true", help="Scan all *.tex files recursively instead of following <stem>.tex inputs")
    ap.add_argument(
        "--allow-no-watermark",
        action="store_true",
        help="Allow PDFs without eso-pic + \\AddToShipoutPictureBG (camera-ready opt-out only)",
    )
    args = ap.parse_args()

    report_dir = args.report_dir.resolve()
    log_path = report_dir / f"{args.stem}.log"
    pdf_path = report_dir / f"{args.stem}.pdf"
    blg_path = report_dir / f"{args.stem}.blg"

    if not log_path.is_file():
        print(f"[FAIL] Log file not found: {log_path}", file=sys.stderr)
        return 2
    if not pdf_path.is_file():
        print(f"[FAIL] PDF not found: {pdf_path}", file=sys.stderr)
        return 2

    tex_files = sorted(report_dir.rglob("*.tex")) if args.all_tex else collect_stem_tex_files(report_dir, args.stem)
    log_res = audit_log(log_path, args.max_overfull_pt)
    blg_issues = audit_blg(blg_path)
    uni_hits, rtx_hits, bfn_hits, dup_lbl_hits, algo_hits = audit_tex_sources(report_dir, tex_files)
    wm_ok, wm_missing = audit_watermark(tex_files)
    wm_failed = (not wm_ok) and (not args.allow_no_watermark)
    pages = get_pdf_pages(pdf_path)
    size_bytes = pdf_path.stat().st_size

    print(f"PDF: {pdf_path} ({pages} pages, {size_bytes:,} bytes)")
    print(f"Scanned .tex files ({'all' if args.all_tex else args.stem}): {len(tex_files)}")
    print(f"Fatal errors: {len(log_res['fatal_errors'])}")
    print(f"Undefined refs/cites: {len(log_res['undefined_refs'])}")
    print(f"Rerun warnings: {len(log_res['rerun_warns'])}")
    print(f"BibTeX .blg warnings/errors: {len(blg_issues)}" + ("" if blg_path.is_file() else " (no .blg)"))
    print(f"Overfull hboxes > {args.max_overfull_pt:.1f}pt: {len(log_res['overfull_bad'])} (minor <= {args.max_overfull_pt:.1f}pt: {len(log_res['overfull_minor'])})")
    print(f"Raw Unicode hazards in .tex: {len(uni_hits)}")
    print(f"Forbidden resizebox+tabularx: {len(rtx_hits)}")
    print(f"Misplaced footnotes (table/box/caption): {len(bfn_hits)}")
    print(f"Duplicate labels: {len(dup_lbl_hits)}")
    print(f"Algobox missing Inputs/Output: {len(algo_hits)}")
    wm_status = "present" if wm_ok else ("MISSING (allowed)" if args.allow_no_watermark else "MISSING")
    print(f"Watermark (eso-pic + \\AddToShipoutPictureBG): {wm_status}")

    failed = any(
        [
            log_res["fatal_errors"],
            log_res["undefined_refs"],
            log_res["rerun_warns"],
            blg_issues,
            log_res["overfull_bad"],
            uni_hits,
            rtx_hits,
            bfn_hits,
            dup_lbl_hits,
            algo_hits,
            wm_failed,
        ]
    )

    for label, items in [
        ("FATAL ERRORS", log_res["fatal_errors"]),
        ("UNDEFINED REFS/CITES", log_res["undefined_refs"]),
        ("RERUN WARNINGS", log_res["rerun_warns"]),
        ("BIBTEX .BLG ISSUES", blg_issues),
        ("OVERFULL HBOXES", log_res["overfull_bad"]),
        ("RAW UNICODE IN .TEX", uni_hits),
        ("RESIZEBOX + TABULARX", rtx_hits),
        ("MISPLACED FOOTNOTES", bfn_hits),
        ("DUPLICATE LABELS", dup_lbl_hits),
        ("ALGOBOX CONTRACT", algo_hits),
        ("MISSING WATERMARK", wm_missing if wm_failed else []),
    ]:
        if items:
            print(f"\n--- {label} ---")
            for it in items[:25]:
                print(" ", it)

    if failed:
        print("\n[AUDIT FAILED]")
        return 1
    print("\n[AUDIT PASSED]")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
