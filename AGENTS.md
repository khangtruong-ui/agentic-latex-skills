# Agent Instructions for Technical LaTeX Reports & Scientific Writing

This workspace defines operating rules and reusable modular skills (under `.agents/skills/`) for producing both **publication-grade, beginner-accessible LaTeX technical reports** and **concise, reader-first two-column academic papers** from real software repositories and experiment archives.

> **Compatibility:** `.claude/skills` is a relative symlink to `../.agents/skills`, and `CLAUDE.md` is a relative symlink to `AGENTS.md`, so Claude Code and Antigravity share one copy of the rules and skills. Add or edit instructions in `AGENTS.md` and skills under `.agents/skills/` only.

---

## 1. Non-Negotiable Grounding & Accuracy Contract

1. **Zero invented numbers, schemas, or claims:** Every hyperparameter, tensor shape, column name, file path, commit hash, PR number, validation metric, and ablation delta cited in `.tex` files MUST be directly verified from source files, JSON result ledgers, or git history in the target repository.
2. **Preserve uncertainty & caveats explicitly:** If a validation panel had overlap/leakage before a fix, or a downstream submission has not yet been scored on an external leaderboard, state the exact scope and caveats in both prose and table captions.
3. **Never touch unrelated project files:** Write report sources inside a dedicated report subdirectory (e.g., `<report_name>/main.tex` and `<report_name>/sections/*.tex`) and never overwrite existing unrelated workspace files.

---

## 2. Beginner-First Pedagogical Layering

Assume an intelligent reader who knows general ML/engineering but is new to the specific scientific domain (e.g., computational chemistry, genomics, physics, systems):

1. **Domain Primer First:** Before diving into model layers or loss equations, explain physical intuition inside a `primerbox` or dedicated Section 1 (units, symmetries, core metrics, domain pitfalls).
2. **Worked Numerical Example Before/Alongside Equations:** Pair non-trivial ranking formulas, z-score flips, or physical mass/unit transformations with concrete 2-row numerical walk-throughs.
3. **Explicit Input $\to$ Formula & Pseudocode Specifications:** For scoring models, metadata priors, losses, and multi-stage rerankers, never leave operations as dense prose. First declare every input variable, tensor shape, and hyperparameter explicitly, then show the exact governing equation. Whenever gating thresholds, fallback branches, deduplication priority, or iterative loops cannot be read clearly as formulas alone, write structured pseudocode inside a breakable `algobox` (`tcolorbox` + `algpseudocode`) block.
4. **Abstraction Boundary (What to Formalize vs.\ Omit):** Never assume a pipeline diagram alone makes a complex model or data-pipeline step clear. Always formalize **what the operation computes** (inputs $\to$ mathematical feature/forward equations, fusion weights, loss terms, gating conditions). Deliberately **abstract away** low-level framework plumbing (`unsqueeze`, `permute`, `masked_fill`, `scatter_add_`, `autocast`, array slicing boilerplate) unless a specific optimization (such as on-GPU `bits_lut` bit-unpacking) drives an empirical systems gain.
5. **Architecture & Dataflow Concreteness:** Specify exact inputs, tensor shapes/resolutions, feature families, ensembling weights, fallback triggers, and exact code paths (`\code{src/...}`).
6. **Leakage & Engineering Pitfalls (`pitfallbox`):** Explicitly call out subtle failure modes discovered in the repo (inverted tree splits from zero-overlap pools, silent fallback bugs, OOM chunks, stale global sets).
7. **Grounded Reference Linking (Papers, Docs & Upstream Artifacts):** At the **first introduction** of every domain concept, database, algorithm, baseline model, or upstream notebook, attach a verified clickable citation footnote using `\refnote{URL}{Authors (Year), Venue / Official Docs}` (defined as `\newcommand{\refnote}[2]{\footnote{\href{#1}{#2}}}`). Every DOI, arXiv ID, competition URL, or repo link MUST be verified via web search or directly extracted from repository metadata—**never invent or guess DOIs or URLs**. Place `\refnote{...}` in prose or list items only (never inside `tabular`/`tabularx`, `tcolorbox`, `figure`, or `\caption`); on title-page metadata cards, use inline `\href{URL}{text}` instead.
8. **Zero-Ambiguity Symbol, Scope & Indexing Contract:** Every recurring variable, gating scalar (e.g., `lib_max`/`library_max`), stratum label, or composite proxy (e.g., `LB_PROXY`) MUST be defined at **first introduction** with its exact physical meaning, valid range/units, default value when missing, and any Python vs.\ Parquet column alias—never define a metric circularly by naming only the file column holding it. Enforce **one canonical symbol per concept** across the entire report (no overloading $\sigma$ across sigmoid/std/RBF width/fused score, and no reusing $r$ for both raw score and rank). For every equation, explicitly declare **0- vs.\ 1-indexing**, **z-score normalization axis/scope** (same-formula group vs.\ Top-25 vs.\ whole pool), **missing-value handling** (`NaN` skip vs.\ zero-fill vs.\ fallback), and plain-English semantics of any file/snapshot predicate (e.g., `r_1(L_pre-ext) = r_1(L_pre-uniq)`). Every recurring gating variable, stratum label, proxy metric, and key/rawkey alias MUST appear in the Section~6 Glossary.

---

## 3. Strict `pdflatex` & Typography Hygiene

1. **Zero Raw Unicode Math/Symbols in `.tex`:** Never write raw `→`, `↔`, `×`, `≥`, `≤`, `—` (except standard `--` / `---`), `±`, or Greek glyphs inside `pdflatex` `.tex` files. Use LaTeX commands (`\to`, `\leftrightarrow`, `\times`, `\ge`, `\le`, `\pm`, `---`, `--`) inside `$...$` or standard macros.
2. **Escape Special Characters:** Always escape `&`, `_`, `%`, `#`, `^` outside math mode (`\&`, `\_`, `\%`, `\#`, `\^`), including inside `\section{}`, `\paragraph{}`, `\caption{}`, table cells, and TikZ nodes! Unescaped `&` in `\paragraph{A & B}` breaks compilation with `Misplaced alignment tab character`.
3. **Code Formatting & Wrapping:** Load `\usepackage[htt]{hyphenat}` and define `\newcommand{\code}[1]{\texttt{#1}}`. Insert `\allowbreak` inside extra-long CamelCase or underscored identifiers inside narrow table columns.
4. **Booktabs-Only Tables (Zero Vertical Rules):**
   - Use `\toprule`, `\midrule`, `\bottomrule` from `booktabs`. Never use `|` vertical borders.
   - Use `tabularx{\linewidth}` with ragged-right `p{...}` + `Y` (`>{\raggedright\arraybackslash}X`) columns, OR wrap a fixed-column `tabular` inside `\resizebox{\linewidth}{!}{...}`. **NEVER wrap `tabularx` inside `\resizebox`** (triggers `Package array Error`).
   - Add a concise optional `[short caption]` whenever a table or figure caption is long so `\listoftables` / `\listoffigures` never produce overfull hboxes.
5. **PDF Bookmark Safety (`hyperref`):** Wrap any math in headings with `\texorpdfstring{$...$}{ascii}`, e.g., `\texorpdfstring{$\to$}{->}`.
6. **Universal Watermarking Policy & References (All Generated PDFs):**
   - **Every generated PDF carries a subtle 3-line diagonal background watermark by default** using `eso-pic` (`\AddToShipoutPictureBG`) + TikZ (`rotate=45`, `anchor=center`, `align=center`, `text=PrimaryNavy` or `NavyAccent`, `opacity=0.085`) sitting cleanly behind content. Omit the watermark *only* when the user explicitly requests an unwatermarked camera-ready or venue-restricted PDF (`audit_latex_build.py --allow-no-watermark`):
     - *Technical reports* (`technical-report.tex` -> `technical-report.pdf`): `TECHNICAL REPORT` / `<Project Name>` / `Compiled: \today`, plus clickable `\refnote{URL}{Citation}` footnotes in prose.
     - *Academic / Summary papers* (`paper.tex` -> `paper.pdf`): `PREPRINT` (or `SUMMARY PAPER`) / `<Project / Short Title>` / `Compiled: \today`; still zero TOC/LOF/LOT and zero colored `tcolorbox` banners; two-column preprint layout (`dblfloatfix`, `flushend`), distinct `\label` prefixes (`sec:p-*`, `fig:p-*`, ...), and formal BibTeX (`references.bib` + `natbib` + `unsrtnat` + `\cite{}`) audited with `audit_bibtex.py`.
     - *Minimized briefs* (`paper-minimized.tex` -> `paper-minimized.pdf`): `TECHNICAL BRIEF` (or `ANONYMOUS BRIEF` under `--blind`) / `<IP-Safe Short Topic>` / `Compiled: \today` --- **watermark text MUST obey all redaction/blind rules** (zero denied, proprietary, or identifying terms); still 2--4 pages, zero TOC/LOF/LOT, zero colored `tcolorbox` banners, scoped `references-minimized.bib`, distinct `\label` prefixes (`sec:m-*`, `fig:m-*`, ...), audited with `audit_minimization.py` (plus `audit_latex_build.py` and `audit_bibtex.py`).
     - *Any other standalone LaTeX PDF*: apply the same 3-line diagonal watermark with an appropriate document-class label (`TECHNICAL NOTE`, `DRAFT`, `WORKING PAPER`, etc.) / `<Topic>` / `Compiled: \today`.
7. **Stale Auxiliary Cleanup:** If a syntax error aborts mid-run and corrupts `.toc`, `.lof`, `.lot`, or `.aux`, delete stale aux files before rerunning `latexmk`.

---

## 4. Mandatory Visual & Log QA Gate (No Unverified PDFs)

A PDF is **not done** when `pdflatex` merely exits 0 once. Every report must pass all four checks:

1. Clean multi-pass compilation via `latexmk -pdf -synctex=1 -interaction=nonstopmode -file-line-error main.tex`.
2. Automated log audit (`audit_latex_build.py`): `0` fatal errors, `0` undefined references/citations, `0` overfull hboxes exceeding `2.0 pt`, and `eso-pic` + `\AddToShipoutPictureBG` watermark present (pass `--allow-no-watermark` only for explicit camera-ready opt-out).
3. Rasterize the title page, every TikZ/PGFPlots figure page, and dense tables to PNG via `render_pdf_pages.sh` (`pdftoppm -png -r 130`).
4. **Inspect rendered PNGs visually** for text overlap, clipped node labels, backward/cramped arrows, colliding legend/scatter annotations, watermark legibility, and page-break splits—fixing geometry in `.tex` and re-verifying until clean.

---

## 5. Skill Routing Table

| Task | Activate Skill | Path |
| :--- | :--- | :--- |
| Synthesize a codebase into a modular, beginner-friendly LaTeX report | `repo-to-latex-report` | `.agents/skills/repo-to-latex-report/SKILL.md` |
| Distill a codebase or report into a concise, reader-first academic paper | `paper-drafting` | `.agents/skills/paper-drafting/SKILL.md` |
| Produce a non-destructive 2--4 page minimized/IP-safe or blind brief | `paper-minimization` | `.agents/skills/paper-minimization/SKILL.md` |
| Build and audit grounded BibTeX bibliographies (`references.bib`, `.blg`) | `bibtex-citation-audit` | `.agents/skills/bibtex-citation-audit/SKILL.md` |
| Format two-column preprints, spanning floats, URL wrapping & balancing | `venue-formatting` | `.agents/skills/venue-formatting/SKILL.md` |
| Design collision-free TikZ pipelines & PGFPlots charts | `latex-diagram-design` | `.agents/skills/latex-diagram-design/SKILL.md` |
| Compile, audit logs (`.log`/`.blg`, `--stem`), render PNGs & visual QA | `latex-visual-qa` | `.agents/skills/latex-visual-qa/SKILL.md` |
| Mine git commits, PRs, audits, and JSON ledgers into ablation tables | `git-pr-ablation-mining` | `.agents/skills/git-pr-ablation-mining/SKILL.md` |
| Review any PDF like a conference peer reviewer (rubric, claim audit, triage) | `pdf-peer-review` | `.agents/skills/pdf-peer-review/SKILL.md` |
| Interrogate a PDF as a calibrated reader persona ("new guy", specialist, etc.) | `pdf-persona-qa` | `.agents/skills/pdf-persona-qa/SKILL.md` |
| Turn review/Q\&A feedback into grounded `.tex` edits and point-by-point rebuttals | `pdf-rebuttal-revision` | `.agents/skills/pdf-rebuttal-revision/SKILL.md` |

---

## 6. Multi-Document Convention (Technical Report + Academic Paper + Minimized Brief)

When a single project directory houses an exhaustive onboarding manual, a distilled research paper, and/or a minimized external brief, keep distinct entry stems (`technical-report.tex` / `technical-report.pdf` + `sections/`, `paper.tex` / `paper.pdf` + `paper_sections/` + `references.bib`, and `paper-minimized.tex` / `paper-minimized.pdf` + `paper_minimized_sections/` + `references-minimized.bib`), use non-overlapping `\label{...}` prefixes (`sec:p-*` vs.\ `sec:m-*`), and always pass `--stem <name>` to `audit_latex_build.py`, `audit_bibtex.py`, and `audit_minimization.py`.
