#!/usr/bin/env python3
"""Audit a minimized LaTeX brief for page limit, leaked terms, code links, and IP/blind hygiene."""

from __future__ import annotations

import argparse
import re
import subprocess
import sys
from pathlib import Path
from typing import List, Set, Tuple

INPUT_RE = re.compile(r"\\(?:input|include)\s*\{([^}]+)\}")
BIB_RE = re.compile(r"\\bibliography\s*\{([^}]+)\}")

REPO_URL_RE = re.compile(r"(?:github\.com/|gitlab\.com/|huggingface\.co/)", re.IGNORECASE)
INTERNAL_ARTIFACT_PATTERNS: List[Tuple[str, re.Pattern[str]]] = [
    ("PR reference", re.compile(r"\bPR\s*~?\\?#\d+")),
    ("Python script filename", re.compile(r"\b[a-zA-Z0-9_]+\.py\b")),
    ("CLI flag", re.compile(r"(?<![A-Za-z0-9-])--[a-z][a-z0-9-]+")),
]
HYPERPARAM_PATTERNS: List[Tuple[str, re.Pattern[str]]] = [
    ("optimizer AdamW", re.compile(r"\bAdamW\b")),
    ("EMA schedule", re.compile(r"\bEMA\b")),
    ("pos_weight term", re.compile(r"\bpos\\?_weight\b")),
    ("regularization lambda value", re.compile(r"\\lambda\s*=\s*\d")),
]
BLIND_PATTERNS: List[Tuple[str, re.Pattern[str]]] = [
    ("author macro", re.compile(r"\\author\s*\{")),
    ("repository URL", REPO_URL_RE),
    ("email address", re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}")),
    ("GitHub/org handle hint", re.compile(r"\b(?:github|gitlab|orcid|linkedin)\b", re.IGNORECASE)),
]


def strip_comment(line: str) -> str:
    if line.lstrip().startswith("%"):
        return ""
    return re.split(r"(?<!\\)%", line, maxsplit=1)[0]


def collect_tex_files(root: Path, stem: str) -> List[Path]:
    entry = root / f"{stem}.tex"
    if not entry.is_file():
        raise FileNotFoundError(f"Main TeX file not found: {entry}")
    visited: Set[Path] = set()
    ordered: List[Path] = []
    stack: List[Path] = [entry.resolve()]

    while stack:
        cur = stack.pop()
        if cur in visited or not cur.is_file():
            continue
        visited.add(cur)
        ordered.append(cur)

        found: List[Path] = []
        for line in cur.read_text(encoding="utf-8", errors="replace").splitlines():
            code = strip_comment(line)
            for m in INPUT_RE.finditer(code):
                raw = m.group(1).strip()
                if not raw or "\\" in raw:
                    continue
                target = Path(raw)
                cands = []
                if target.is_absolute():
                    cands.append(target)
                    if target.suffix != ".tex":
                        cands.append(target.with_suffix(".tex"))
                else:
                    for base in (root, cur.parent):
                        c = base / target
                        cands.append(c)
                        if target.suffix != ".tex":
                            cands.append(c.with_suffix(".tex"))
                for c in cands:
                    if c.is_file():
                        res = c.resolve()
                        if res not in visited:
                            found.append(res)
                        break
        stack.extend(reversed(found))
    return ordered


def collect_bib_files(root: Path, tex_files: List[Path]) -> List[Path]:
    bib_names: List[str] = []
    for tex in tex_files:
        for line in tex.read_text(encoding="utf-8", errors="replace").splitlines():
            code = strip_comment(line)
            for m in BIB_RE.finditer(code):
                for item in m.group(1).split(","):
                    name = item.strip()
                    if name:
                        bib_names.append(name)
    bib_paths: List[Path] = []
    seen: Set[Path] = set()
    for name in bib_names:
        p = Path(name)
        cand = p if p.is_absolute() else (root / p)
        if cand.suffix != ".bib":
            cand = cand.with_suffix(".bib")
        if cand.is_file():
            res = cand.resolve()
            if res not in seen:
                seen.add(res)
                bib_paths.append(res)
    return bib_paths


def compile_deny_patterns(terms: List[str]) -> List[Tuple[str, re.Pattern[str]]]:
    patterns: List[Tuple[str, re.Pattern[str]]] = []
    for raw in terms:
        term = raw.strip()
        if not term or term.startswith("#"):
            continue
        if term.startswith("re:"):
            expr = term[3:]
            patterns.append((term, re.compile(expr, re.IGNORECASE)))
        elif re.fullmatch(r"[A-Za-z0-9_]+", term):
            # Also match LaTeX-escaped underscores in source (e.g., SID_Set -> SID\_Set).
            escaped = re.escape(term).replace("_", r"\\?_")
            patterns.append((term, re.compile(rf"(?<![A-Za-z0-9]){escaped}(?![A-Za-z0-9])", re.IGNORECASE)))
        else:
            escaped = re.escape(term).replace("_", r"\\?_")
            patterns.append((term, re.compile(escaped, re.IGNORECASE)))
    return patterns


def get_pdf_pages(pdf_path: Path) -> int | None:
    try:
        out = subprocess.check_output(["pdfinfo", str(pdf_path)], stderr=subprocess.DEVNULL, text=True)
        for ln in out.splitlines():
            if ln.startswith("Pages:"):
                return int(ln.split(":", 1)[1].strip())
    except Exception:
        return None
    return None


def main() -> int:
    ap = argparse.ArgumentParser(description="Audit a minimized LaTeX brief for length and hidden-detail leakage.")
    ap.add_argument("report_dir", type=Path, help="Directory containing <stem>.tex and optional <stem>.pdf")
    ap.add_argument("--stem", type=str, default="paper-minimized", help="Document stem (default: paper-minimized)")
    ap.add_argument("--max-pages", type=int, default=4, help="Maximum allowed PDF page count (default: 4)")
    ap.add_argument("--deny", action="append", default=[], help="Forbidden term or 're:<regex>' (repeatable)")
    ap.add_argument("--deny-file", type=Path, default=None, help="Newline-delimited file of forbidden terms/regexes")
    ap.add_argument("--allow-code-links", action="store_true", help="Allow repository URLs in .tex files")
    ap.add_argument("--allow-hyperparams", action="store_true", help="Allow optimizer/hyperparameter markers in .tex")
    ap.add_argument("--blind", action="store_true", help="Enable strict double-blind anonymization checks")
    args = ap.parse_args()

    root = args.report_dir.resolve()
    try:
        tex_files = collect_tex_files(root, args.stem)
    except FileNotFoundError as exc:
        print(f"[FAIL] {exc}", file=sys.stderr)
        return 2
    bib_files = collect_bib_files(root, tex_files)
    pdf_path = root / f"{args.stem}.pdf"

    deny_terms = list(args.deny)
    if args.deny_file is not None:
        if not args.deny_file.is_file():
            print(f"[FAIL] --deny-file not found: {args.deny_file}", file=sys.stderr)
            return 2
        deny_terms.extend(args.deny_file.read_text(encoding="utf-8", errors="replace").splitlines())
    deny_patterns = compile_deny_patterns(deny_terms)

    page_hits: List[str] = []
    artifact_hits: List[str] = []
    hyper_hits: List[str] = []
    deny_hits: List[str] = []
    blind_hits: List[str] = []

    pages_display = "no PDF"
    if pdf_path.is_file():
        pages = get_pdf_pages(pdf_path)
        if pages is not None:
            pages_display = f"{pages} (limit {args.max_pages})"
            if pages > args.max_pages:
                page_hits.append(f"{pdf_path.name}: {pages} pages exceeds --max-pages {args.max_pages}")
        else:
            pages_display = "unknown (pdfinfo unavailable)"

    for tex in tex_files:
        rel = str(tex.relative_to(root))
        for idx, line in enumerate(tex.read_text(encoding="utf-8", errors="replace").splitlines(), start=1):
            code = strip_comment(line)
            if not code.strip():
                continue

            if not args.allow_code_links and REPO_URL_RE.search(code):
                artifact_hits.append(f"{rel}:{idx}: repository URL -> {code.strip()[:90]}")
            for label, pat in INTERNAL_ARTIFACT_PATTERNS:
                if pat.search(code):
                    artifact_hits.append(f"{rel}:{idx}: {label} -> {code.strip()[:90]}")

            if not args.allow_hyperparams:
                for label, pat in HYPERPARAM_PATTERNS:
                    if pat.search(code):
                        hyper_hits.append(f"{rel}:{idx}: {label} -> {code.strip()[:90]}")

            if args.blind:
                for label, pat in BLIND_PATTERNS:
                    if pat.search(code):
                        blind_hits.append(f"{rel}:{idx}: {label} -> {code.strip()[:90]}")

            for label, pat in deny_patterns:
                if pat.search(code):
                    deny_hits.append(f"{rel}:{idx}: denied term '{label}' -> {code.strip()[:90]}")

    for bib in bib_files:
        rel = str(bib.relative_to(root))
        for idx, line in enumerate(bib.read_text(encoding="utf-8", errors="replace").splitlines(), start=1):
            code = strip_comment(line)
            if not code.strip():
                continue
            for label, pat in deny_patterns:
                if pat.search(code):
                    deny_hits.append(f"{rel}:{idx}: denied term '{label}' -> {code.strip()[:90]}")

    print(f"Stem: {args.stem} ({len(tex_files)} .tex files, {len(bib_files)} .bib files)")
    print(f"Pages: {pages_display}")
    print(f"Denied terms configured: {len(deny_patterns)}")
    print(f"Page-limit violations: {len(page_hits)}")
    print(f"Repo/internal-artifact hits: {len(artifact_hits)}")
    print(f"Hyperparameter markers: {len(hyper_hits)}" + (" (allowed)" if args.allow_hyperparams else ""))
    print(f"Blind-review violations: {len(blind_hits)}" + ("" if args.blind else " (not enabled)"))
    print(f"Explicit denied-term hits: {len(deny_hits)}")

    failed = any([page_hits, artifact_hits, hyper_hits, blind_hits, deny_hits])
    for label, items in [
        ("PAGE LIMIT", page_hits),
        ("REPO / INTERNAL ARTIFACTS", artifact_hits),
        ("HYPERPARAMETER MARKERS", hyper_hits),
        ("BLIND-REVIEW VIOLATIONS", blind_hits),
        ("DENIED TERMS", deny_hits),
    ]:
        if items:
            print(f"\n--- {label} ---")
            for it in items[:40]:
                print(" ", it)

    if failed:
        print("\n[MINIMIZATION AUDIT FAILED]")
        return 1
    print("\n[MINIMIZATION AUDIT PASSED]")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
