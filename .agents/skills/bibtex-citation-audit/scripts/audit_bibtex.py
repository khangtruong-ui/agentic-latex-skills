#!/usr/bin/env python3
"""Audit BibTeX entries, citation coverage, escaping, and .blg diagnostics for a LaTeX stem."""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path
from typing import Dict, List, Set, Tuple

ENTRY_START_RE = re.compile(r"@([A-Za-z]+)\s*\{\s*([^,\s]+)\s*,")
FIELD_RE = re.compile(r"([A-Za-z][A-Za-z0-9_-]*)\s*=\s*")
INPUT_RE = re.compile(r"\\(?:input|include)\s*\{([^}]+)\}")
BIB_RE = re.compile(r"\\bibliography\s*\{([^}]+)\}")
CITE_RE = re.compile(
    r"\\(?:cite|citep|citet|citealt|citealp|citeauthor|citeyear|citeyearpar|nocite)"
    r"\*?(?:\[[^\]]*\]){0,2}\s*\{([^}]+)\}"
)

SKIP_TYPES = {"comment", "preamble", "string"}
RAW_URL_FIELDS = {"url", "doi", "eprint", "howpublished", "file", "isbn", "issn"}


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
        text = cur.read_text(encoding="utf-8", errors="replace")
        found: List[Path] = []
        for line in text.splitlines():
            if line.lstrip().startswith("%"):
                continue
            code = re.split(r"(?<!\\)%", line, maxsplit=1)[0]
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


def extract_balanced_value(text: str, pos: int) -> Tuple[str, int]:
    n = len(text)
    while pos < n and text[pos].isspace():
        pos += 1
    if pos >= n:
        return "", pos
    if text[pos] == "{":
        depth = 0
        start = pos + 1
        i = pos
        while i < n:
            ch = text[i]
            if ch == "\\" and i + 1 < n:
                i += 2
                continue
            if ch == "{":
                depth += 1
            elif ch == "}":
                depth -= 1
                if depth == 0:
                    return text[start:i], i + 1
            i += 1
        return text[start:], n
    if text[pos] == '"':
        start = pos + 1
        i = start
        while i < n:
            if text[i] == "\\" and i + 1 < n:
                i += 2
                continue
            if text[i] == '"':
                return text[start:i], i + 1
            i += 1
        return text[start:], n
    start = pos
    while pos < n and text[pos] not in ",}":
        pos += 1
    return text[start:pos].strip(), pos


def parse_bib_file(bib_path: Path) -> Tuple[List[Dict], List[str]]:
    text = bib_path.read_text(encoding="utf-8", errors="replace")
    entries: List[Dict] = []
    dup_keys: List[str] = []
    seen: Dict[str, int] = {}
    pos = 0
    while True:
        m = ENTRY_START_RE.search(text, pos)
        if not m:
            break
        etype = m.group(1).lower()
        key = m.group(2).strip()
        line_no = text[: m.start()].count("\n") + 1
        if etype in SKIP_TYPES:
            pos = m.end()
            continue

        # Locate matching closing brace for the entry
        brace_idx = text.find("{", m.start())
        depth = 0
        i = brace_idx
        while i < len(text):
            ch = text[i]
            if ch == "\\" and i + 1 < len(text):
                i += 2
                continue
            if ch == "{":
                depth += 1
            elif ch == "}":
                depth -= 1
                if depth == 0:
                    break
            i += 1
        body = text[m.end() : i]
        pos = i + 1

        if key in seen:
            dup_keys.append(f"{bib_path.name}:{line_no}: duplicate key '{key}' (first at L{seen[key]})")
        else:
            seen[key] = line_no

        fields: Dict[str, str] = {}
        fpos = 0
        while fpos < len(body):
            fm = FIELD_RE.search(body, fpos)
            if not fm:
                break
            fname = fm.group(1).lower()
            val, next_pos = extract_balanced_value(body, fm.end())
            fields[fname] = val.strip()
            comma = body.find(",", next_pos)
            fpos = comma + 1 if comma != -1 else len(body)

        entries.append({"file": bib_path.name, "line": line_no, "type": etype, "key": key, "fields": fields})
    return entries, dup_keys


def strip_math_and_url_macros(value: str) -> str:
    # Remove \url{...}, \href{...}{...}, and $...$ spans before checking raw & / _
    out = re.sub(r"\\url\s*\{[^}]*\}", "", value)
    out = re.sub(r"\\href\s*\{[^}]*\}\s*\{", "{", out)
    out = re.sub(r"\$[^$]*\$", "", out)
    return out


def main() -> int:
    ap = argparse.ArgumentParser(description="Audit BibTeX bibliography and citations for a LaTeX stem.")
    ap.add_argument("paper_dir", type=Path, help="Directory containing <stem>.tex and .bib file(s)")
    ap.add_argument("--stem", type=str, default="paper", help="Main document stem (default: paper)")
    ap.add_argument("--bib", type=Path, default=None, help="Explicit .bib path (optional; auto-detected from \\bibliography)")
    args = ap.parse_args()

    paper_dir = args.paper_dir.resolve()
    try:
        tex_files = collect_tex_files(paper_dir, args.stem)
    except FileNotFoundError as exc:
        print(f"[FAIL] {exc}", file=sys.stderr)
        return 2

    cited_keys: Set[str] = set()
    bib_names: List[str] = []
    cite_all = False
    for tex in tex_files:
        for line in tex.read_text(encoding="utf-8", errors="replace").splitlines():
            if line.lstrip().startswith("%"):
                continue
            code = re.split(r"(?<!\\)%", line, maxsplit=1)[0]
            for bm in BIB_RE.finditer(code):
                for item in bm.group(1).split(","):
                    name = item.strip()
                    if name:
                        bib_names.append(name)
            for cm in CITE_RE.finditer(code):
                for k in cm.group(1).split(","):
                    key = k.strip()
                    if key == "*":
                        cite_all = True
                    elif key:
                        cited_keys.add(key)

    bib_paths: List[Path] = []
    if args.bib is not None:
        bp = args.bib if args.bib.is_absolute() else (paper_dir / args.bib)
        bib_paths.append(bp.resolve())
    else:
        for name in dict.fromkeys(bib_names):
            p = Path(name)
            cand = p if p.is_absolute() else (paper_dir / p)
            if cand.suffix != ".bib":
                cand = cand.with_suffix(".bib")
            if cand.is_file():
                bib_paths.append(cand.resolve())

    if not bib_paths:
        print("[FAIL] No .bib files found from --bib or \\bibliography{...}", file=sys.stderr)
        return 2

    all_entries: List[Dict] = []
    dup_keys: List[str] = []
    seen_global: Dict[str, str] = {}
    for bp in bib_paths:
        entries, local_dups = parse_bib_file(bp)
        dup_keys.extend(local_dups)
        for ent in entries:
            k = ent["key"]
            if k in seen_global and not any(f"'{k}'" in d for d in local_dups):
                dup_keys.append(f"{ent['file']}:{ent['line']}: duplicate key '{k}' (first at {seen_global[k]})")
            else:
                seen_global[k] = f"{ent['file']}:L{ent['line']}"
            all_entries.append(ent)

    bib_keys = {e["key"] for e in all_entries}
    missing_fields: List[str] = []
    unescaped_hits: List[str] = []

    for ent in all_entries:
        f = ent["fields"]
        loc = f"{ent['file']}:{ent['line']} ({ent['key']})"
        missing = [req for req in ("author", "title") if not f.get(req)]
        if ent["type"] == "misc":
            if not f.get("year") and not f.get("howpublished"):
                missing.append("year|howpublished")
        else:
            if not f.get("year"):
                missing.append("year")
        if missing:
            missing_fields.append(f"{loc}: missing {', '.join(missing)}")

        for fname, val in f.items():
            if fname in RAW_URL_FIELDS:
                continue
            cleaned = strip_math_and_url_macros(val)
            if re.search(r"(?<!\\)&", cleaned):
                unescaped_hits.append(f"{loc} [{fname}]: unescaped '&'")
            if re.search(r"(?<!\\)_", cleaned):
                unescaped_hits.append(f"{loc} [{fname}]: unescaped '_'")

    missing_in_bib = sorted(cited_keys - bib_keys)
    uncited_in_bib = [] if cite_all else sorted(bib_keys - cited_keys)

    blg_issues: List[str] = []
    blg_path = paper_dir / f"{args.stem}.blg"
    if blg_path.is_file():
        for idx, ln in enumerate(blg_path.read_text(encoding="utf-8", errors="replace").splitlines(), start=1):
            if ln.startswith("Warning--") or "I found no" in ln or "error message" in ln.lower():
                blg_issues.append(f"{blg_path.name}:{idx}: {ln}")

    print(f"Stem: {args.stem} ({len(tex_files)} .tex files, {len(bib_paths)} .bib files)")
    print(f"BibTeX entries: {len(all_entries)} | Cited keys: {len(cited_keys)}")
    print(f"Duplicate keys: {len(dup_keys)}")
    print(f"Missing required fields: {len(missing_fields)}")
    print(f"Unescaped '&' or '_' in text fields: {len(unescaped_hits)}")
    print(f"Cited keys missing from .bib: {len(missing_in_bib)}")
    print(f"Uncited .bib entries: {len(uncited_in_bib)}")
    print(f"BibTeX .blg warnings/errors: {len(blg_issues)}" + ("" if blg_path.is_file() else " (.blg not found)"))

    failed = any([dup_keys, missing_fields, unescaped_hits, missing_in_bib, uncited_in_bib, blg_issues])
    for label, items in [
        ("DUPLICATE KEYS", dup_keys),
        ("MISSING REQUIRED FIELDS", missing_fields),
        ("UNESCAPED CHARACTERS", unescaped_hits),
        ("MISSING IN .BIB", missing_in_bib),
        ("UNCITED .BIB ENTRIES", uncited_in_bib),
        ("BLG WARNINGS/ERRORS", blg_issues),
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
