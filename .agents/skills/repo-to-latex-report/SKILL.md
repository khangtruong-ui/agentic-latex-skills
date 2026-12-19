---
name: repo-to-latex-report
description: >-
  Synthesizes a complex software or ML repository, its schemas, databases,
  model architectures, and git/PR experiment history into a comprehensive,
  beginner-friendly modular LaTeX technical report with diagrams and strict
  factual grounding. Use when asked to write or deepen a LaTeX technical report
  from a codebase.
---

# Repository-to-LaTeX Technical Report Synthesis

Turn a raw codebase and experiment archive into a structured, self-contained LaTeX manual that onboards newcomers to both the scientific/domain fundamentals and the exact engineering implementation.

## Workflow

### Phase 1: Codebase & Artifact Reconnaissance (Before Writing `.tex`)
1. Read root documentation (`README.md`, `METHODOLOGY.md`, `AGENTS.md`, `phase*/README.md`) to build a map of files, checkpoints, and milestones.
2. Inspect exact data schemas and statistics rather than summarizing from memory:
   - Read schema/EDA JSONs (`results/eda_summary.json`, Arrow/Parquet inspectors).
   - Read dataloader, candidate-retrieval, model-forward, fusion, post-processing, and verification modules directly.
   - Read git/PR history and trial ledgers using the `git-pr-ablation-mining` skill.
3. Separate **verified observed facts** from **caveats/gaps** (e.g., local proxy scores vs. unseen holdout vs. hidden leaderboard).

### Phase 2: Modular Scaffolding & Preamble Design
Follow [`references/report_structure_template.md`](./references/report_structure_template.md):
- Isolate the report in its own directory (e.g., `<project>_report/main.tex` + `sections/01_...tex` through `sections/06_...tex`).
- Load `\usepackage[htt]{hyphenat}` (`\allowbreak` + wrappable `\code{}`), `lmodern`, `microtype`, `booktabs`, `tabularx`, `longtable`, `tikz`, `pgfplots` (`\pgfplotsset{compat=1.18}`), `eso-pic`, `algpseudocode`, `tcolorbox` (`primerbox`, `pitfallbox`, `keytakeaway`, `algobox`), `hyperref`, and `cleveref`.
- For non-camera-ready internal or technical reports, add a 3-line diagonal background watermark via `\AddToShipoutPictureBG` (`eso-pic` + TikZ) showing `TECHNICAL REPORT`, the competition or project name, and `Compiled: \today` (`opacity=0.085`).

### Phase 3: Pedagogical Writing & Deep Technical Concreteness
Follow [`references/pedagogical_writing_guide.md`](./references/pedagogical_writing_guide.md):
- **Formula-First + Explicit Inputs + Pseudocode:** Never bury mathematical scoring operations or conditional routing inside prose paragraphs. For scoring models, priors, and losses, explicitly declare every input (shapes, units, hyperparameters) and write the exact equation. Where formulas alone cannot express thresholds, early-exit guards, or deduplication priority, render structured pseudocode inside an `algobox` (`tcolorbox` + `algpseudocode`).
- **Grounded Clickable Reference Footnotes:** At the first introduction of each domain standard, database, foundational ML/domain paper, tool, or upstream notebook/dataset, verify the canonical DOI, arXiv ID, or official docs URL (via web search or repo metadata—zero fabricated URLs) and attach `\refnote{URL}{Citation}` in prose (inline `\href` inside title-page metadata cards; never bare `\footnote`/`\refnote` inside `tabular`/`tabularx`, `tcolorbox`, or `\caption`).
- **Pair formulas with intuition:** precede dense mathematical notation with a plain-English `primerbox` or worked numerical example showing *why* a mechanism works (e.g., why neutral-loss grids complement fragment grids, or why $W=1$ z-scoring can never flip a 2-isomer pair).
- **Escape every TeX hazard:** zero raw Unicode arrows/operators (`\to`, `\times`, `\ge`, `\le` only), escape `& _ % # ^` outside math mode (especially inside `\paragraph{}` and `\caption{}`), and wrap heading math in `\texorpdfstring`.

### Phase 4: Report-Wide De-Abstraction Audit Pass
Before final compilation, scan every section—especially **data retrieval/filtering pipelines**, **library matching/prior formulas**, and **all model generations**—with this check:
- Does any algorithm, neural encoder, ensemble, or data loader rely only on prose or a high-level diagram?
- If it computes a score, feature map, neural forward pass, or rank fusion, add an explicit **Inputs $\to$ Formulas** specification while stripping away low-level PyTorch/NumPy tensor plumbing (`permute`, `unsqueeze`, `masked_fill`).
- If it branches on thresholds, widens search fallbacks, or loops over candidates/conflicts, add a concise breakable **`algobox` pseudocode** block.

### Phase 5: Diagramming & Visual QA
1. Design architecture pipelines and ablation plots with `latex-diagram-design` (`\resizebox{\textwidth}{!}`, orthogonal routing, wide clearances).
2. Run `latex-visual-qa` (`latexmk` -> `audit_latex_build.py` -> `render_pdf_pages.sh` -> inspect rendered PNGs) until errors, undefined refs, overfull hboxes $> 2\text{ pt}$, and visual overlaps are all zero.
