---
name: latex-diagram-design
description: >-
  Designs collision-free, publication-grade TikZ pipeline diagrams, PGFPlots
  benchmark charts, and booktabs tables for LaTeX reports. Use when creating or
  fixing TikZ node layouts, orthogonal arrow routing, cylinder database
  schemas, multi-panel PGFPlots figures, or responsive LaTeX tables.
---

# LaTeX Diagram, Chart & Table Design

Prevent the classic LaTeX diagram failures—cramped/backward-turning arrows, nodes overlapping cross-branch connectors, PGFPlots legend/title collisions, and `tabularx`/`\resizebox` crashes—by designing with strict geometric invariants from the start.

## Core Design Workflow

1. **Choose the right layout family** from [`references/tikz_pgfplots_rules.md`](./references/tikz_pgfplots_rules.md):
   - System & DB interactions: strict `3x3` orthogonal grid (`node distance=1.05cm and 1.15cm`, cylinder `aspect=0.16`, max 3 lines per node).
   - Multi-engine or split/merge flows: use TikZ `calc` midpoint placement (`at ($ (A.east)!0.5!(B.east) + (2.6cm, 0) $)`) and keep auxiliary/bottom boxes strictly **below the lowest Row-2 node** (`below=0.80cm of row2_right` + `(col_right |- aux_box)`).
   - Decision trees & loops: orthogonal `|-` / `-|` paths with explicit `++(dx, 0)` clearance stubs.
2. **Wrap wide TikZ figures in `\resizebox{\textwidth}{!}{...}`**, never exceeding 4–5 horizontal columns per row, with `text width <= 3.6cm` and `\scriptsize` inside boxes.
3. **Charts with `pgfplots`:**
   - Set `\pgfplotsset{compat=1.18}`.
   - For multi-panel `groupplot`, enforce `horizontal sep >= 1.75cm` and `width=0.44\textwidth`.
   - For bar charts with `nodes near coords`, raise `ymax` to at least `1.08` (or `+12%` headroom) and format numbers explicitly (`/pgf/number format/fixed, precision=3`).
   - Place scatter point labels with explicit directional anchors (`above right`, `below left`) checked visually on PNGs.
4. **Tables (`booktabs` only):**
   - Zero vertical rules (`|`).
   - Use `tabularx{\linewidth}` with `p{...}` + `Y` (`>{\raggedright\arraybackslash}X`), OR `tabular` inside `\resizebox{\linewidth}{!}{...}`—**never** `tabularx` inside `\resizebox`.
5. **Verify visually via `latex-visual-qa`:** Every new diagram or chart MUST be inspected as a rasterized PNG (`pdftoppm -png -r 130`).
