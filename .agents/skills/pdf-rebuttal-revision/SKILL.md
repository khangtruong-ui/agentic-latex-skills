---
name: pdf-rebuttal-revision
description: >-
  Converts conference peer-review critiques, persona Q&A friction lists, or
  external reviewer comments into grounded, minimal LaTeX (.tex) patches and a
  structured point-by-point author rebuttal / revision ledger. Preserves strict
  factual grounding, multi-document label prefixes, watermarking, and
  minimization boundaries, then re-verifies with all build/citation/visual audits.
---

# PDF Rebuttal & Grounded Revision Workflow

Close the loop between critique (`pdf-peer-review`, `pdf-persona-qa`, or external reviewer comments) and verified `.tex` improvements---plus a crisp, respectful point-by-point rebuttal or revision ledger.

## Workflow

### Phase 1: Triage Every Critique Into Four Buckets
Read [`references/rebuttal_and_patch_protocol.md`](./references/rebuttal_and_patch_protocol.md) and tag every reviewer item (`W#`, `M#`, `Q#`):
1. **Direct `.tex` Fix:** Clarity, missing definitions/intuition, notation ambiguity, table/figure readability, typo, or broken visual layout fixable purely from verified existing facts.
2. **Verify Against Repo / Ledger First:** Any numeric, schema, split, or ablation dispute---check the real code/JSON/git ledger before editing `.tex` or replying. Never guess or defend a stale number.
3. **Needs New Experiment / Acknowledge Limitation:** Valid gap requiring new compute or data not yet available---explicitly scope it as a **limitation or future work** rather than fabricating or promising unrun results.
4. **Misunderstanding + Signpost Clarification:** Point politely to the exact section/table/page that already addresses the concern *and* tighten signposting in `.tex` so future readers won't miss it.

### Phase 2: Apply Grounded, Minimal `.tex` Patches
- Edit only the relevant stem (`sections/`, `paper_sections/`, or `paper_minimized_sections/`).
- Preserve non-overlapping `\label` prefixes (`sec:p-*` vs.\ `sec:m-*`).
- Preserve the **universal 3-line diagonal watermark** (`eso-pic` + `\AddToShipoutPictureBG`) unless the user explicitly requested an unwatermarked camera-ready PDF.
- When revising `paper-minimized.tex`, strictly respect redaction/blind boundaries (never paste proprietary backbones, hyperparameters, or repo URLs into a minimized brief while addressing a reviewer question).
- Never invent experiments, citations, DOIs, or error bars.

### Phase 3: Write the Point-by-Point Rebuttal / Revision Ledger
Follow the template in [`references/rebuttal_and_patch_protocol.md`](./references/rebuttal_and_patch_protocol.md):
- One row or subsection per comment ID (`W1`, `Q1`, `M1`).
- Quote/paraphrase the concern concisely, state the bucket, give the grounded response, and link the **exact edited `.tex` file + resulting PDF page/section**.
- Keep tone objective, collegial, and concise (zero defensiveness, zero hand-waving).

### Phase 4: Recompile & Run All Applicable QA Gates
1. Clean rebuild (`latexmk -g -pdf ...` with `-bibtex` when BibTeX is used).
2. `audit_latex_build.py <dir> --stem <stem>` (zero errors, refs, `.blg` issues, overfull $> 2.0\text{ pt}$, watermark present).
3. `audit_bibtex.py <dir> --stem <stem>` (for `paper` and `paper-minimized`).
4. `audit_minimization.py <dir> --stem paper-minimized --max-pages 4 ...` (for minimized briefs).
5. `render_pdf_pages.sh` + visually inspect every modified page PNG for layout/overflow/watermark regressions.
