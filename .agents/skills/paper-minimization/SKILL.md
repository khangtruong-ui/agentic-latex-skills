---
name: paper-minimization
description: >-
  Distills an existing academic paper or technical report into a concise,
  non-destructive 2--4 page minimized external/IP-safe brief (or double-blind
  anonymized version) that hides sensitive implementation recipes, code/internal
  artifacts, or identifying metadata while preserving verified headline metrics,
  conceptual intuition, and honest caveats.
---

# Paper Minimization & Redacted External Briefs

Produce a separate, publication-clean **2--4 page two-column brief** (`paper-minimized.tex` $\to$ `paper-minimized.pdf`) from an existing academic paper or technical report without overwriting or modifying the original manuscript.

## Workflow

### Phase 1: Define Disclosure Profile & Redaction Boundary
1. Confirm the disclosure profile with the user (or apply the requested profile):
   - **External / IP-Safe Brief (default):** Hides proprietary backbones, adapters, hyperparameters, exact training data mixes, internal feature/router equations, source code URLs, script/module names, PR numbers, internal version logs, and failed-tuning laundry while keeping author attribution, conceptual architecture, high-level theory, verified headline results, and honest caveats.
   - **Double-Blind Anonymized (`--blind`):** Additionally removes author names, affiliations, repository links, and self-identifying references.
   - **Custom Redaction List (`--deny` / `--deny-file`):** Enforces explicit forbidden terms or regexes across both `.tex` and `.bib` files.
2. Read [`references/minimization_guide.md`](./references/minimization_guide.md) for the **Keep vs.\ Abstract vs.\ Hide** matrix.
3. **Honesty & Grounding Invariant:** Hiding details means *abstracting or omitting*, never inventing numbers, inflating metrics, cherry-picking subsets, or suppressing core caveats (known-domain scope, leakage exclusions, subset regressions, or unmeasured false-positive rates).

### Phase 2: Non-Destructive Multi-Document Scaffolding
Never edit `paper.tex`, `paper_sections/`, `references.bib`, or `technical-report.tex`. Create a parallel stem inside the same report directory starting from [`references/minimized_template.tex`](./references/minimized_template.tex):

```text
<project>_report/
|-- paper-minimized.tex
|-- paper-minimized.pdf
|-- references-minimized.bib          # ONLY entries cited by paper-minimized.tex
`-- paper_minimized_sections/
    |-- 01_overview.tex
    |-- 02_approach.tex
    |-- 03_results.tex
    `-- 04_scope.tex
```

- Use **distinct label prefixes** (`sec:m-*`, `fig:m-*`, `tab:m-*`, `eq:m-*`, `prop:m-*`) so labels never collide with `paper.tex` (`sec:p-*`) or `technical-report.tex`.
- **Always create a scoped `references-minimized.bib`:** Never point `paper-minimized.tex` at the full `references.bib`, which leaks hidden method citations and fails `audit_bibtex.py` with uncited entries.

### Phase 3: Abstract Architecture, Figures & Tables
1. **Black-Box Conceptual Diagrams:** Replace backbone-level TikZ graphs with clean conceptual boxes (e.g., *Classical Detector (Frozen)*, *Generative Specialist (Learned)*, *Whole-Mask Router*) with zero proprietary module names or dimensions.
2. **Conceptual Theory & Operating Modes:** Keep short, non-proprietary theoretical intuition (e.g., a union IoU ceiling proposition) and describe operating modes qualitatively rather than printing exact feature vectors, regularization constants, or training recipes.
3. **Focused Evidence:** Consolidate tables into a compact headline comparison (`table*`) and per-domain summary; keep plots focused on complementary performance and fusion-rule comparisons while dropping internal hyperparameter or architecture-screening bars.
4. **Target Length & Style:** Aim for **2--4 two-column pages**, balanced final-page columns (`flushend`), zero TOC/LOF/LOT, zero colored `tcolorbox` banners, and an IP-safe 3-line diagonal background watermark (`\usepackage{eso-pic}` + `\AddToShipoutPictureBG`: `TECHNICAL BRIEF` / `<IP-Safe Short Topic>` / `Compiled: \today`, or `ANONYMOUS BRIEF` under `--blind`, `opacity=0.085`; watermark text MUST never leak denied, proprietary, or identifying terms; omit *only* on explicit camera-ready opt-out).

### Phase 4: Multi-Gate Verification
Run all four gates after compiling `paper-minimized.tex` (`latexmk -pdf -bibtex -synctex=1 -interaction=nonstopmode -file-line-error paper-minimized.tex`):

1. **Build & Typography Audit (`latex-visual-qa`):**
   ```bash
   python3 .agents/skills/latex-visual-qa/scripts/audit_latex_build.py \
     /path/to/report_dir --stem paper-minimized
   ```
2. **Scoped Bibliography Audit (`bibtex-citation-audit`):**
   ```bash
   python3 .agents/skills/bibtex-citation-audit/scripts/audit_bibtex.py \
     /path/to/report_dir --stem paper-minimized
   ```
3. **Minimization & Leakage Audit:**
   ```bash
   python3 .agents/skills/paper-minimization/scripts/audit_minimization.py \
     /path/to/report_dir --stem paper-minimized --max-pages 4 \
     --deny TermA --deny TermB
   ```
   Pass `--blind` for anonymized drafts, `--deny-file terms.txt` for long lists, or `--allow-code-links` / `--allow-hyperparams` only when explicitly permitted by the user.
4. **Visual PNG QA:** Render every page with `render_pdf_pages.sh` and inspect every PNG for overlaps, gutter/margin overflows, readable legends/tables, balanced final columns, and clean page count ($\le 4$ pages). Confirm the original `paper.tex` and `paper.pdf` remain untouched.
