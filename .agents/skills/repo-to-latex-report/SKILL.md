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
- Apply the universal 3-line diagonal background watermark via `\AddToShipoutPictureBG` (`eso-pic` + TikZ) showing `TECHNICAL REPORT`, the competition or project name, and `Compiled: \today` (`opacity=0.085`), unless the user explicitly asks for an unwatermarked output.

### Phase 3: Pedagogical Writing & Deep Technical Concreteness
Follow [`references/pedagogical_writing_guide.md`](./references/pedagogical_writing_guide.md):
- **Formula-First + Explicit Inputs + Pseudocode:** Never bury mathematical scoring operations or conditional routing inside prose paragraphs. For scoring models, priors, and losses, explicitly declare every input (shapes, units, hyperparameters) and write the exact equation. Where formulas alone cannot express thresholds, early-exit guards, or deduplication priority, render structured pseudocode inside an `algobox` (`tcolorbox` + `algpseudocode`).
- **Grounded Clickable Reference Footnotes:** At the first introduction of each domain standard, database, foundational ML/domain paper, tool, or upstream notebook/dataset, verify the canonical DOI, arXiv ID, or official docs URL (via web search or repo metadata—zero fabricated URLs) and attach `\refnote{URL}{Citation}` in prose (inline `\href` inside title-page metadata cards; never bare `\footnote`/`\refnote` inside `tabular`/`tabularx`, `tcolorbox`, or `\caption`).
- **Symbol Self-Containment & Indexing Clarity:** Define every cross-section gating scalar (e.g., `lib_max`/`library_max`), stratum label, and composite metric (e.g., `LB_PROXY`) once at first introduction in a dedicated `primerbox` or definition block—covering physical meaning, units/range, missing-value default, and code vs.\ artifact aliases. Enforce unique symbols across the whole report (never collide $\sigma$, $r$, etc.), explicitly state **0- vs.\ 1-indexing**, z-score normalization scope, and missing-value policy (`NaN` vs.\ `0`), and translate file/snapshot predicates into plain English immediately beneath the equation.
- **Pair formulas with intuition:** precede dense mathematical notation with a plain-English `primerbox` or worked numerical example showing *why* a mechanism works (e.g., why neutral-loss grids complement fragment grids, or why $W=1$ z-scoring can never flip a 2-isomer pair).
- **Escape every TeX hazard:** zero raw Unicode arrows/operators (`\to`, `\times`, `\ge`, `\le` only), escape `& _ % # ^` outside math mode (especially inside `\paragraph{}` and `\caption{}`), and wrap heading math in `\texorpdfstring`.

### Phase 4: Report-Wide De-Abstraction & Ambiguity Audit Pass
Before final compilation, scan every section—especially **data retrieval/filtering pipelines**, **library matching/prior formulas**, and **all model generations**—with both checks:
1. **De-Abstraction Check:**
   - Does any algorithm, neural encoder, ensemble, or data loader rely only on prose or a high-level diagram?
   - If it computes a score, feature map, neural forward pass, or rank fusion, add an explicit **Inputs $\to$ Formulas** specification while stripping away low-level PyTorch/NumPy tensor plumbing (`permute`, `unsqueeze`, `masked_fill`).
   - If it branches on thresholds, widens search fallbacks, or loops over candidates/conflicts, add a concise breakable **`algobox` pseudocode** block.
2. **Zero-Ambiguity Audit Checklist:**
   - **Orphan / late-defined variables:** Is any scalar, split tag (`c1/c2/c3`, `weak/nonweak`), or composite metric used in prose, a table, or a flowchart before it is formally defined?
   - **Circular artifact definitions:** Does any definition merely point at a Parquet column name (e.g., "$\mathrm{lib\_max} = \max \code{library\_max}$") instead of explaining the physical quantity it measures?
   - **Symbol collisions & alias drift:** Are the same letters overloaded (e.g., $\sigma$ for sigmoid, std, RBF width, and fused score; $r$ for both raw score and rank), or does a diagram/equation drift between aliases (`lib_max` vs.\ `library_max`, `N1A` vs.\ `H1N1`)?
   - **Index base, normalization scope & missingness:** Does every equation declare 0- vs.\ 1-indexing, the exact population of any `zscore(...)` or `\operatorname{softmax}`, pre-logged vs.\ raw input features, and missing-entry fill (`NaN` vs.\ `0` vs.\ default)?
   - **Opaque snapshot predicates:** Is every equality across intermediate CSVs/files translated into a 1-sentence plain-English condition?
   - **Glossary completeness:** Are every recurring gating variable, stratum label, composite proxy, and key/alias distinction included alphabetically in Section~6?

### Phase 5: Diagramming & Visual QA
1. Design architecture pipelines and ablation plots with `latex-diagram-design` (`\resizebox{\textwidth}{!}`, orthogonal routing, wide clearances).
2. Run `latex-visual-qa` (`latexmk` -> `audit_latex_build.py` -> `render_pdf_pages.sh` -> inspect rendered PNGs) until errors, undefined refs, overfull hboxes $> 2\text{ pt}$, and visual overlaps are all zero.
