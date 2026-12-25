---
name: venue-formatting
description: >-
  Formats two-column academic manuscripts and camera-ready conference/journal
  preprints: float placement (figure*/table* with dblfloatfix), narrow-column
  equation breaking, URL wrapping in References, column balancing, and clean
  academic visual hygiene. Use when laying out or fixing two-column LaTeX papers.
---

# Two-Column Venue & Preprint Formatting Playbook

Two-column layouts (~3.3 in / 8.4 cm per column on A4 or Letter) punish wide equations, careless floats, and unbreakable URLs. Apply these rules when formatting academic papers.

## 1. Float Placement: Single-Column vs. Spanning (`*`)
- **Single-column floats (`figure`, `table`):** Size content strictly to `\columnwidth` (e.g., `\resizebox{\columnwidth}{!}{...}` for TikZ/tabular, or `tabularx{\columnwidth}`). Best for compact tables ($\le 3$–$4$ short columns), decision trees, and single-column `algorithm` blocks.
- **Full-width spanning floats (`figure*`, `table*`):** Load `\usepackage{dblfloatfix}` and place with `[t]` or `[tb]`. Size content to `\textwidth`. Reserve for multi-panel PGFPlots (`groupplots`), wide architecture pipelines, and 5+ column ablation/comparison tables.
- **Never wrap `tabularx` inside `\resizebox`:** Use `tabularx{\columnwidth}` (or `\textwidth`) with `Y` (`>{\raggedright\arraybackslash}X`) columns, OR wrap a fixed-column `tabular` inside `\resizebox`.

## 2. Narrow-Column Equation Hygiene
- Keep single-line displayed equations under ~38–42 math tokens so they never bleed into the gutter.
- Break multi-term equations with `align` or `multline`, using `\nonumber \\ &\quad +` or `\begin{aligned}` indentation.
- Prefer `\Bigl(`, `\Bigr)` and `\tfrac` inside tight inline or aligned expressions only where legible.
- For long monospace identifiers inside narrow columns, load `\usepackage[htt]{hyphenat}` and insert `\allowbreak` at underscore/CamelCase boundaries.

## 3. Bibliography URL Wrapping & Hyperlinks
Two-column References overflow easily on DOIs and Kaggle/GitHub URLs. Always include:
```latex
\usepackage[numbers,sort&compress]{natbib}
\usepackage{url}
\def\UrlBreaks{\do\/\do-\do.\do_\do:\do?\do=\do&}
\usepackage[colorlinks=true, ..., breaklinks=true]{hyperref}
```
Avoid forcing `url` strings into `\code{}` without breakable characters.

## 4. Final-Page Column Balancing
Load `\usepackage{flushend}` (or `\usepackage{balance}` with `\balance` on the final page) so the two columns of the concluding References page end at roughly equal height. If `flushend` clashes with a trailing spanning float, switch to `balance`.

## 5. Academic Visual Polish Checklist
- **Title/Author/Abstract block:** Full-width spanning header via `\twocolumn[\begin{@twocolumnfalse}...\end{@twocolumnfalse}]`, subtle top/bottom hairline rules, clean author & repo link.
- **No internal-report clutter (retain subtle watermark by default):** Remove `\tableofcontents`, `\listoffigures`, `\listoftables`, and colored `tcolorbox` banners. Keep the subtle 3-line `eso-pic` diagonal watermark (`PREPRINT` / `SUMMARY PAPER` / `TECHNICAL BRIEF`, `opacity=0.085`) by default unless a camera-ready venue explicitly prohibits watermarks.
- **Consistent typography:** Compact `\titlespacing*`, `\microtype`, `\booktabs` (zero vertical rules), `\cleveref` cross-references (`\Cref{fig:...}`, `\Cref{tab:...}`, `\eqref{eq:...}`).
- **Post-build check:** Run `latex-visual-qa` (`audit_latex_build.py --stem paper` + inspect all rasterized PNGs) to verify zero gutter overflow, balanced last page, and clean float spacing.
