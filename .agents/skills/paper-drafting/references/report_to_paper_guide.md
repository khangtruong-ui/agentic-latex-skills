# Report-to-Paper Distillation Guide

A **technical report** is an exhaustive onboarding and engineering manual (~30–50 pages, single-column, `TECHNICAL REPORT` watermark, chronological PR history, Parquet schemas, operational safeguards). An **academic paper** is a crisp, thesis-driven scientific argument (~8–12 pages, two-column, subtle `PREPRINT`/`SUMMARY PAPER` watermark by default, conceptual narrative, BibTeX references) optimized for reader comprehension.

---

## 1. Keep vs. Omit Editorial Boundary

| Technical Report Element | Academic Paper Treatment | Rationale |
| :--- | :--- | :--- |
| Domain primer & `primerbox` intuition | **Keep (tightened inline prose)** | Readers outside the domain need mental models (e.g., neutral loss, isomer collapse) without box clutter. |
| Worked numerical examples | **Keep (1 short paragraph or Proposition)** | Concrete examples (e.g., adduct mass inversion, $W=1$ vs.\ $W=3$ flip threshold) maximize clarity. |
| Full Parquet/Arrow column tables | **Omit** -> summarize key stats in 1 paragraph | File schemas help engineers debug pipelines, not readers grasp scientific insight. |
| Kaggle CLI quirks, 25-dataset lists, disk budgets | **Omit** -> brief sentence in Limitations if relevant | Platform operations distract from reproducible methodology. |
| `lzma+base85` packaging, session timeouts, commit hashes | **Omit** | Implementation trivia; link to the repository URL once in the author/title block. |
| Chronological PR #1–#10 narrative | **Restructure conceptually** | Papers organize by *Method* (retrieval, encoders, fusion, decision rules) and *Results* (ablations). |
| Raw `algobox` for every helper function | **Keep only the 1 core decision algorithm** | Use a standard `algorithm` float for the unifying high-level procedure; express scoring in math. |
| Negative ablations & leakage traps | **Keep prominently** | Explaining why naive proxies anti-correlate ($\rho = -0.67$) or why features invert is high-value science. |
| `\refnote{URL}{Citation}` footnotes | **Convert to `references.bib` + `\cite{}`** | Academic venues require structured bibliographies with consistent numbering and URL wrapping. |
| Diagonal `TECHNICAL REPORT` watermark & TOC/LOF/LOT | **Swap watermark to `PREPRINT`/`SUMMARY PAPER`; remove TOC/LOF/LOT** | Consistent document provenance across all generated PDFs (opt-out only for explicit camera-ready submission) without report frontmatter clutter. |
| Standalone Section 6 Glossary | **Omit** -> define symbols inline at first use | Short papers stay self-contained without a separate appendix dictionary. |

---

## 2. Dual-Document Directory Layout

When keeping both the approved technical report and the derived academic paper in the same directory:

```text
<project>_report/
├── technical-report.tex       # Full onboarding manual (TECHNICAL REPORT watermark, single-column)
├── technical-report.pdf
├── sections/                  # Technical report section files (untouched)
├── paper.tex                  # Concise academic paper (PREPRINT watermark, two-column)
├── paper.pdf
├── references.bib             # Grounded BibTeX database (100% cited by paper)
└── paper_sections/            # Distinct section files & label prefixes (sec:p-*, fig:p-*, ...)
    ├── 01_introduction.tex
    ├── 02_preliminaries.tex
    ├── 03_method.tex
    ├── 04_validation_audit.tex
    ├── 05_results.tex
    └── 06_discussion.tex
```

Always pass `--stem technical-report` or `--stem paper` to `audit_latex_build.py` and `audit_bibtex.py` so each document is audited strictly over its own `\input`/`\include` graph.

---

## 3. Turning Results Into Persuasive Tables & Figures

1. **Merge fragmented phase tables into unified comparisons:** Instead of four separate single-PR tables, present:
   - One **knowledge/database taxonomy table** (`table*`) showing scale, role, and key caveat.
   - One **representation, retrieval, and fusion ablation table** (`table*`) spanning positive *and* negative ablations.
   - One **leaderboard progression & authority-scaling table** (`table*`) clearly separating verified scores from pending experiments.
2. **Pair every quantitative table with a mechanistic takeaway:** State *why* a change worked (e.g., milli-Dalton Fourier resolution prevents \ce{CO}/\ce{C2H4} bin collisions) or failed (e.g., missing checkpoints, duplicate-spectrum leakage, over-firing swaps).
3. **Preserve epistemic honesty:** Flag small-split noise floors (e.g., $\approx 130$ public queries $\Rightarrow \pm 0.002$ noise), pending scores, and exact regime scopes (`val_in_pool` vs.\ `val_all`, pre- vs.\ post-`ExtLib`).
