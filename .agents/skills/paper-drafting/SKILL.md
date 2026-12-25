---
name: paper-drafting
description: >-
  Distills a codebase, experiment archive, or long technical report into a
  concise, reader-first academic paper (two-column conference/journal preprint
  with IMRaD structure, formal math, clean ablations, and BibTeX bibliography).
  Use when asked to write an academic paper, convert a technical report into a
  paper, or sharpen a manuscript's narrative and claim-evidence rigor.
---

# Academic Paper Drafting & Report-to-Paper Distillation

Transform an exhaustive technical report or repository into a publication-grade, reader-first academic paper (~8–12 two-column pages) that foregrounds scientific insight, mathematical clarity, and empirical honesty while omitting engineering boilerplate.

## Workflow

### Phase 1: Establish the Thesis & Editorial Boundary
1. Identify the **2–4 central scientific contributions** (novel formulations, closed-form thresholds, discovery of validation leakage, decisive negative/positive ablations).
2. Read [`references/report_to_paper_guide.md`](./references/report_to_paper_guide.md) and decide explicitly what to **keep** vs.\ **omit**:
   - **Keep:** problem motivation, physical/domain intuition (inline in prose), core mathematical equations, canonical symbol definitions, key retrieval/model architectures, validation design & leakage audit, unified ablation tables (including negative results!), limitations, and BibTeX citations.
   - **Omit:** raw Parquet/Arrow column dumps, exact CLI commands, cloud/platform pinning lists, `lzma+base85` packaging hacks, session wall-clock cutoffs, git branch/commit hashes, and standalone glossaries (define terms cleanly where first used).
3. Separate **verified observed facts** from **caveats/pending evaluations** so every claim in the abstract, introduction, and conclusion maps directly to a table, figure, or derivation.

### Phase 2: Two-Column Preprint Scaffolding
Start from [`references/paper_template.tex`](./references/paper_template.tex) inside the project directory alongside the technical report (e.g., `paper.tex`, `references.bib`, and `paper_sections/01_...tex` through `06_...tex`):
- Use **distinct label prefixes** (`sec:p-*`, `fig:p-*`, `tab:p-*`, `eq:p-*`, `alg:p-*`) so labels never collide with `technical-report.tex` in the same folder.
- **Subtle 3-line diagonal background watermark by default** (`\usepackage{eso-pic}` + `\AddToShipoutPictureBG` + TikZ: `PREPRINT` or `SUMMARY PAPER` / `<Project / Short Title>` / `Compiled: \today`, `opacity=0.085`, `text=NavyAccent`; omit *only* when explicitly requested for a camera-ready venue submission). Keep **zero TOC/LOF/LOT and zero colored `tcolorbox` callout clutter.** Use formal academic typography (`\paragraph{}`, `amsthm` propositions/remarks, crisp `algorithm` + `algpseudocode` floats, and `booktabs` tables).
- Use `natbib` (`[numbers,sort&compress]`) + `unsrtnat` with verified `references.bib` entries (see `bibtex-citation-audit`).

### Phase 3: Write by Scientific Concept (Not Chronological PR Log)
Follow the IMRaD narrative arc:
1. **Abstract (~180–250 words):** Problem -> Core methodology & theoretical insight -> Key quantitative results (including validation audit finding) -> Honest scope.
2. **Introduction:** Real-world bottleneck, why naive solutions fail, concise numbered contributions.
3. **Preliminaries & Problem Formulation:** Self-contained domain primer (physics, units, metric leverage, worked 1-paragraph numerical example) + compact dataset contrast (`train` vs.\ `test`).
4. **Methodology (organized conceptually):** Retrieval & fusion -> Encoders & scoring heads -> Ensemble/disambiguation -> Guarded decision/authority rules (include propositions/derivations and one compact `algorithm` float).
5. **Experimental Setup & Validation Audit:** Identity-disjoint splits, leakage/distribution-shift audit, and subtle traps that invalidated naive proxies.
6. **Results & Ablations:** Progression plots, unified ablation tables (positive + negative results side by side), and mechanistic explanation of *why* winning levers succeed and regressions fail.
7. **Discussion, Limitations & Conclusion:** Generalizable lessons, statistical noise floors, unverified/pending experiments, and deployment caveats.

### Phase 4: Hygiene, Formatting & Verification
1. Apply **zero-ambiguity symbols**: define every recurring scalar (e.g., `lib_max`) at first use with physical meaning, units/range, and missingness policy; declare 0- vs.\ 1-indexing and z-score normalization axes; avoid symbol overloading.
2. Apply `venue-formatting` for narrow-column math breaks, `figure*`/`table*` float placement, balanced final-page columns, and wrapped bibliography URLs.
3. Audit citations with `bibtex-citation-audit` (`audit_bibtex.py --stem paper`).
4. Compile and visually inspect **every rendered page** with `latex-visual-qa` (`audit_latex_build.py --stem paper` + `render_pdf_pages.sh`).
