# Modular LaTeX Technical Report Structure Template

Use a clean multi-file layout under a dedicated folder (`<report_name>/`):

```text
<report_name>/
├── main.tex
└── sections/
    ├── 01_introduction_and_basics.tex
    ├── 02_io_and_datasets.tex
    ├── 03_databases_and_storage.tex
    ├── 04_architecture_and_dataflow.tex
    ├── 05_pr_history_and_ablations.tex
    └── 06_lessons_and_glossary.tex
```

## Recommended Section Blueprint

1. **Title Page + Frontmatter (`main.tex`):**
   - Metadata summary card (`tcolorbox`) listing source repo & commit range, competition/task, primary evaluation metric, headline result, and target audience.
   - Abstract summarizing what each section teaches.
   - `\tableofcontents`, `\listoffigures`, `\listoftables` on clean pages (`\newpage` separators).
   - Optional watermark for reports:
     ```latex
     \usepackage{draftwatermark}
     \SetWatermarkText{TECHNICAL REPORT}
     \SetWatermarkScale{0.42}
     \SetWatermarkAngle{45}
     \SetWatermarkColor{PrimaryNavy!9}
     ```

2. **Section 1 — Domain Basics & Mathematical Primitives:**
   - Physical/domain intuition diagram (`tikz`) before equations.
   - Domain-specific pitfalls (`pitfallbox`: e.g., adduct mass shifts, structural identity canonicalization / stereoisomer collapsing).
   - Representation encodings (bit-packed fingerprints, continuous descriptors, structural alerts) and scoring heads (Soft Tanimoto, Bayesian LLR, InfoNCE, MRR@K).

3. **Section 2 — Input/Output Formats, Datasets, and Validation Splits:**
   - Exact Parquet / binary / CSV schemas (`tabularx` tables verified directly against code/EDA JSON).
   - Output invariants and exact verifier assertions (`verify_submission.py`).
   - Execution modes (e.g., commit dry-run vs. hidden rerun traps) and clean validation split taxonomy.

4. **Section 3 — Databases, Storage Indices, and Leakage Traps:**
   - Database taxonomy table + orthogonal `3x3` system interaction diagram (`tikz`).
   - Exact windowing tolerances, `searchsorted` mechanics, tiered deduplication order, lazy featurization, and concrete database leakage bugs (`pitfallbox`).

5. **Section 4 — Multi-Generation Architecture & Production Dataflow:**
   - Chronological or generational breakdown (`Generation 1 -> Generation 2 -> Generation 3`).
   - Architecture diagrams (`tikz`) for each major generation + end-to-end production pipeline + Rank-1 / decision logic flowchart.
   - Tables enumerating model hyperparameters, checkpoint names, feature counts, coverage-adaptive fusion weights, and GPU telemetry.

6. **Section 5 — Commit / PR History & Quantitative Ablation Study:**
   - Master PR-by-PR chronological table linking code changes to metric jumps.
   - PGFPlots figures comparing proxy/local scores vs. ground-truth generalization and cumulative layer ablations.
   - Negative / discarded trial ledger (essential so future contributors do not repeat dead ends).

7. **Section 6 — Engineering Lessons & Alphabetical Glossary:**
   - Distilled scientific & systems lessons (profiling bottlenecks, GPU residency vs. CPU stalls, fail-closed production guards).
   - Alphabetical `longtable` glossary defining domain and codebase acronyms for onboarding readers.
