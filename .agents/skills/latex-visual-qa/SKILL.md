---
name: latex-visual-qa
description: >-
  Compiles multi-file LaTeX projects cleanly, audits .log, .blg, and .tex sources
  for errors, undefined references/citations, overfull hboxes, and raw UTF-8
  hazards, and renders PDF pages to PNG for visual inspection. Use after any
  LaTeX edit and before declaring a report or paper complete.
---

# LaTeX Build Audit & Visual QA Gate

Never rely solely on `pdflatex` returning exit code 0 on an old cached run. Run the full log audit and visual PNG inspection workflow after every structural, diagram, table, bibliography, or watermark change.

## Automated Verification Workflow

1. **Compile cleanly (multiple passes via `latexmk`):**
   - Standalone technical report (no BibTeX):
     ```bash
     cd /path/to/report_dir
     latexmk -pdf -synctex=1 -interaction=nonstopmode -file-line-error technical-report.tex
     ```
   - Academic paper (with BibTeX):
     ```bash
     cd /path/to/report_dir
     latexmk -pdf -bibtex -synctex=1 -interaction=nonstopmode -file-line-error paper.tex
     ```
   *(If a prior failed run left corrupted `.toc`, `.lof`, `.lot`, `.bbl`, or `.aux` files, delete the stale aux files for that stem first and rerun `latexmk`.)*

2. **Run the automated build & source auditor:**
   ```bash
   python3 .agents/skills/latex-visual-qa/scripts/audit_latex_build.py /path/to/report_dir --stem paper
   ```
   - **Stem-scoped tracing:** By default, the auditor starts at `<stem>.tex` and recursively follows `\input{...}` and `\include{...}` so two documents in the same directory (e.g., `technical-report.tex` and `paper.tex`) never trigger false-positive cross-document duplicate-label hits. Pass `--all-tex` only when you intentionally want to scan every `.tex` file in the directory.
   - This verifies:
     - `<stem>.pdf` exists and reports exact page count (`pdfinfo`),
     - zero LaTeX fatal errors (`!`),
     - zero `Undefined` references/citations, `Citation ... undefined`, or `Rerun` warnings,
     - zero BibTeX `.blg` errors or warnings (`Warning--`, `I found no`, `error message`) when `<stem>.blg` exists,
     - zero `Overfull \hbox` warnings above the threshold (`2.0 pt` default),
     - zero raw non-ASCII Unicode math/arrow/dash glyphs inside `.tex` sources,
     - zero forbidden `\resizebox` + `tabularx` combinations,
     - zero bare `\footnote` or `\refnote` macros placed inside `tabular`/`tabularx`/`longtable`, `tcolorbox`/`primerbox`/`pitfallbox`/`keytakeaway`/`algobox`, or `\caption{...}` (where footnotes silently vanish or misplace),
     - zero duplicate `\label{...}` keys across the stem's `.tex` tree,
     - every `algobox` block explicitly declares both `Inputs:` and `Output:` (or `Outputs:`), and
     - universal 3-line diagonal watermark packages/hook (`\usepackage{eso-pic}` + `\AddToShipoutPictureBG`) are present (pass `--allow-no-watermark` *only* for explicit camera-ready opt-out).

3. **Rasterize key pages (or all pages for papers) to PNG:**
   ```bash
   .agents/skills/latex-visual-qa/scripts/render_pdf_pages.sh \
     /path/to/report_dir/paper.pdf /tmp/paper_preview
   ```
   *(Pass trailing page specs such as `1 13 20-23` to render selected pages of a long report.)*

4. **Visual Inspection Checklist (inspect PNGs with image-reading tool):**
   - **Technical Reports:**
     - Clean vertical balance on title page, zero overflow of metadata box, legible 3-line diagonal watermark (`TECHNICAL REPORT` / competition or project name / `Compiled: \today`) sitting behind content cleanly.
     - Cross-section gating variables (e.g., `lib_max`/`library_max`) and snapshot predicates are clearly defined without circular references, 0- vs.\ 1-indexing and z-score normalization scopes are stated near equations, symbols do not collide across sections, and recurring terms appear in the Glossary.
     - Clickable footnote blocks sit cleanly above the page footer with crisp separator rules, zero overfull long URLs/DOIs, and zero collision with the watermark or page numbers.
   - **Two-Column Academic Papers & Minimized Briefs:**
     - Single-column spanning title/author/abstract header sits crisply above balanced two-column prose; subtle 3-line diagonal watermark (`PREPRINT`/`SUMMARY PAPER` or IP-safe `TECHNICAL BRIEF`/`ANONYMOUS BRIEF`, `opacity=0.085`) sits legibly behind columns, figures, and tables (unless explicitly opted out); zero TOC/LOF/LOT and zero colored `tcolorbox` clutter.
     - Zero text, math, or `\texttt{}` identifiers spilling across the central column gutter or outer margins.
     - Single-column displayed equations fit comfortably inside `~3.3 in` columns; wide derivations, multi-panel plots, and large tables span both columns cleanly via `figure*`/`table*` without awkward orphan whitespace.
     - Final page columns are balanced (`flushend` or `balance`).
     - Bibliography entries wrap long URLs and DOIs cleanly with zero overfull lines.
   - **Shared Diagram, Chart & Table Checks:**
     - Every TikZ diagram: zero overlapping boxes, zero backward-turning or clipped arrows, arrows cleanly clear nearby boxes, text comfortably fits inside shapes.
     - Every PGFPlots chart: legends, panel titles, axis labels, bar value numbers, and scatter point callouts have clean breathing room with zero collisions.
     - Every `booktabs` table & algorithm block: headers align with data, zero vertical borders, clean indentation and spacing.

5. **Clean up temporary preview PNGs** (`rm -rf /tmp/paper_preview`) once verified.
