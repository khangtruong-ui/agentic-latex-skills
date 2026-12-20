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
   - Metadata summary card (`tcolorbox` + `tabularx`) listing source repo (as inline `\href{<repo_url>}{\code{<repo_name>}}`) & commit range, competition/task (as inline `\href{<competition_url>}{...}`), primary evaluation metric, headline result, and target audience. Never use `\footnote`/`\refnote` inside the metadata card.
   - Abstract summarizing what each section teaches.
   - `\tableofcontents`, `\listoffigures`, `\listoftables` on clean pages (`\newpage` separators).
   - Clickable reference-footnote helper macro (requires `hyperref`):
     ```latex
     \newcommand{\refnote}[2]{\footnote{\href{#1}{#2}}}
     ```
   - Multi-line background watermark for internal/technical reports (`\usepackage{eso-pic}`, placed after `\definecolor` definitions):
     ```latex
     \AddToShipoutPictureBG{%
       \begin{tikzpicture}[remember picture, overlay]
         \node[
           rotate=45, anchor=center, align=center,
           text=PrimaryNavy, opacity=0.085
         ] at (current page.center) {%
           {\sffamily\bfseries\fontsize{42}{48}\selectfont TECHNICAL REPORT}\\[0.35em]
           {\sffamily\bfseries\fontsize{24}{28}\selectfont <Competition / Project Name>}\\[0.25em]
           {\sffamily\fontsize{15}{18}\selectfont Compiled: \today}%
         };
       \end{tikzpicture}%
     }
     ```
   - Breakable `algobox` style (`\usepackage{algpseudocode}`):
     ```latex
     \newtcolorbox{algobox}[1]{
       enhanced, breakable,
       colback=SoftGray, colframe=PrimaryNavy!80,
       coltitle=white, fonttitle=\bfseries\small,
       title={Pseudocode: #1},
       boxrule=0.7pt, arc=3pt, left=7pt, right=7pt, top=5pt, bottom=5pt,
       fontupper=\footnotesize
     }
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
   - Dedicated `primerbox` defining cross-section gating variables (e.g., `lib_max` / Parquet column `library_max`) **once** with physical meaning, valid range, storage aliases, and missing-value default before their first formula/flowchart use.

5. **Section 4 — Multi-Generation Architecture & Production Dataflow:**
   - Chronological or generational breakdown (`Generation 1 -> Generation 2 -> Generation 3`).
   - Architecture diagrams (`tikz`) for each major generation + end-to-end production pipeline + Rank-1 / decision logic flowchart (explicitly clarifying physical cell order vs.\ effective per-query routing).
   - Tables enumerating model hyperparameters, checkpoint names, feature counts, coverage-adaptive fusion weights, and GPU telemetry.
   - Explicit symbol/indexing declarations (`0-` vs.\ `1-indexed`, z-score scope, `NaN` vs.\ zero-fill) and plain-English glosses beneath any file/snapshot predicates.

6. **Section 5 — Commit / PR History & Quantitative Ablation Study:**
   - Master PR-by-PR chronological table linking code changes to metric jumps.
   - PGFPlots figures comparing proxy/local scores vs. ground-truth generalization and cumulative layer ablations.
   - Negative / discarded trial ledger (essential so future contributors do not repeat dead ends).

7. **Section 6 — Engineering Lessons & Alphabetical Glossary:**
   - Distilled scientific & systems lessons (profiling bottlenecks, GPU residency vs. CPU stalls, fail-closed production guards).
   - Alphabetical `longtable` glossary defining domain and codebase acronyms, **plus every recurring gating scalar, stratum label, composite proxy metric, key/rawkey distinction, and primary intermediate artifact**.
