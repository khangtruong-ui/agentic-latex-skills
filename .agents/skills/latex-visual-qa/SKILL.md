---
name: latex-visual-qa
description: >-
  Compiles multi-file LaTeX projects cleanly, audits .log and .tex sources for
  errors, undefined references, overfull hboxes, and raw UTF-8 hazards, and
  renders PDF pages to PNG for visual inspection. Use after any LaTeX edit and
  before declaring a report complete.
---

# LaTeX Build Audit & Visual QA Gate

Never rely solely on `pdflatex` returning exit code 0 on an old cached run. Run the full log audit and visual PNG inspection workflow after every structural, diagram, table, or watermark change.

## Automated Verification Workflow

1. **Compile cleanly (multiple passes via `latexmk`):**
   ```bash
   cd /path/to/report_dir
   latexmk -pdf -synctex=1 -interaction=nonstopmode -file-line-error main.tex
   ```
   *(If a prior failed run left corrupted `.toc`, `.lof`, `.lot`, or `.aux` files, delete `main.aux main.toc main.lof main.lot main.out` first and rerun `latexmk`.)*

2. **Run the automated build & source auditor:**
   ```bash
   python3 .agents/skills/latex-visual-qa/scripts/audit_latex_build.py /path/to/report_dir
   ```
   This verifies:
   - `main.pdf` exists and reports exact page count (`pdfinfo`),
   - zero LaTeX fatal errors (`!`),
   - zero `Undefined` references/citations or `Rerun` warnings,
   - zero `Overfull \hbox` warnings above the threshold (`2.0 pt` default),
   - zero raw non-ASCII Unicode math/arrow/dash glyphs inside `.tex` sources,
   - zero forbidden `\resizebox` + `tabularx` combinations,
   - zero bare `\footnote` or `\refnote` macros placed inside `tabular`/`tabularx`/`longtable`, `tcolorbox`/`primerbox`/`pitfallbox`/`keytakeaway`/`algobox`, or `\caption{...}` (where footnotes silently vanish or misplace),
   - zero duplicate `\label{...}` keys across `.tex` files, and
   - every `algobox` block explicitly declares both `Inputs:` and `Output:` (or `Outputs:`).

3. **Rasterize key pages to PNG for visual inspection:**
   ```bash
   .agents/skills/latex-visual-qa/scripts/render_pdf_pages.sh \
     /path/to/report_dir/main.pdf /tmp/report_preview 1 13 20-23
   ```
   *(Omit trailing page specs to render all pages.)*

4. **Visual Inspection Checklist (inspect PNGs with image-reading tool):**
   - **Title Page & Watermark:** Clean vertical balance, zero overflow of metadata box, legible 3-line diagonal watermark (`TECHNICAL REPORT` / competition or project name / `Compiled: \today`) sitting behind content cleanly.
   - **Every TikZ Diagram:** Zero overlapping boxes, zero backward-turning or clipped arrows, arrows cleanly clear nearby boxes, text comfortably fits inside rounded rectangles/cylinders.
   - **Every PGFPlots Chart:** Legends, panel titles, axis labels, bar value numbers, and scatter point callouts have clean breathing room with zero collisions.
   - **Formulas, `algobox` Pseudocode & Tables:** Displayed equations fit within text margins without overflow, `algobox` blocks indent and break cleanly across pages, table headers align with data, and `\texttt{}` identifiers wrap properly.
   - **Symbol, Indexing & Equation Self-Containment:** Cross-section gating variables (e.g., `lib_max`/`library_max`) and snapshot predicates are clearly defined without circular references, 0- vs.\ 1-indexing and z-score normalization scopes are stated near equations, symbols do not collide across sections, and recurring terms appear in the Glossary.
   - **Footnotes & Reference Links:** Clickable footnote blocks sit cleanly above the page footer with crisp separator rules, zero overfull long URLs/DOIs, and zero collision with the watermark or page numbers.

5. **Clean up temporary preview PNGs** (`rm -rf /tmp/report_preview`) once verified.
