---
name: git-pr-ablation-mining
description: >-
  Extracts chronological commit histories, Pull Request merges, validation
  leakage audits, and structured JSON trial ledgers from a software/ML
  repository to synthesize accurate ablation tables and progress plots. Use when
  documenting what changed between PRs or verifying quantitative experimental
  progressions.
---

# Git, PR & Ablation Ledger Mining

Reconstruct a strictly factual, chronological experimental narrative from git history and JSON metric logs rather than relying on memory or stale markdown summaries.

## Workflow

1. **Extract the chronological git & PR timeline:**
   ```bash
   python3 .agents/skills/git-pr-ablation-mining/scripts/extract_git_pr_timeline.py \
     /path/to/source_repo --limit 40
   ```
   Inspect PR merge commits (`Merge pull request #...`), branch names, commit dates, and touched files to establish phase boundaries.

2. **Cross-reference against JSON trial ledgers & audit reports:**
   - Read `results/*.json` (e.g., `metrics.json`, `phase*_trials.json`, `val_audit.json`, `gpu_telemetry_summary.json`) directly.
   - Verify whether any metric was computed *before* or *after* discovering a validation bug or dataset leakage issue (e.g., Track A vs. Track B, leaky panel vs. identity-disjoint benchmark).
   - Separate **positive kept ablations** from **negative / discarded trials** so the report explains *why* promising ideas were rejected.

3. **Tabulate & Plot Honestly:**
   - Record exact 4-decimal MRR/metric values, confidence intervals (`ci95`), sample counts (`N`), and external leaderboard scores (`LB`) in `booktabs` tables and `pgfplots` figures.
   - Explicitly flag version-to-version caveats (e.g., local proxy overfitting vs. unseen holdout gains, or unsubmitted hand-off notebooks).
