#!/usr/bin/env python3
"""Extract chronological commit & PR merge timeline plus results JSON inventory from a git repository."""

from __future__ import annotations

import argparse
import re
import subprocess
import sys
from pathlib import Path

PR_MERGE_RE = re.compile(r"Merge pull request #(\d+) from (\S+)")


def git_lines(repo: Path, args: list[str]) -> list[str]:
    out = subprocess.check_output(["git", "-C", str(repo), *args], stderr=subprocess.STDOUT, text=True)
    return out.splitlines()


def main() -> int:
    ap = argparse.ArgumentParser(description="Mine chronological commit/PR timeline and JSON result files.")
    ap.add_argument("repo", type=Path, help="Path to source git repository")
    ap.add_argument("--limit", type=int, default=40, help="Max commits to inspect (default: 40)")
    ap.add_argument("--merges-only", action="store_true", help="Show only PR merge commits")
    args = ap.parse_args()

    repo = args.repo.resolve()
    if not (repo / ".git").exists():
        print(f"[ERROR] Not a git repository: {repo}", file=sys.stderr)
        return 2

    fmt = "%h\t%cs\t%s"
    lines = git_lines(repo, ["log", f"-n{args.limit}", "--reverse", f"--pretty=format:{fmt}"])

    print(f"=== REPOSITORY TIMELINE: {repo} ({len(lines)} commits shown) ===")
    for ln in lines:
        parts = ln.split("\t", 2)
        if len(parts) < 3:
            continue
        sha, date_str, subj = parts
        m = PR_MERGE_RE.search(subj)
        if args.merges_only and not m:
            continue
        tag = f"[PR #{m.group(1)} | {m.group(2)}]" if m else "[commit]"
        print(f"{date_str}  {sha}  {tag:36s}  {subj}")

    results_dir = repo / "results"
    if results_dir.is_dir():
        json_files = sorted(results_dir.glob("*.json"))
        print(f"\n=== RESULTS LEDGER FILES ({len(json_files)} JSON files) ===")
        for jf in json_files:
            print(f"  {jf.relative_to(repo)} ({jf.stat().st_size:,} bytes)")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
