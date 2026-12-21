# TikZ, PGFPlots & Responsive Table Rules

## 1. TikZ Anti-Overlap & Anti-Inversion Rules

### Why "Backwards-Turning Arrows" Happen
When two connected nodes `A` and `B` have nearly identical `x` coordinates—or when `cylinder` shapes inflate height because `aspect` is too large (`>= 0.25`) or text wraps to 5+ lines—`B.west` can sit slightly left of `A.east`, forcing `\draw (A) -- (B)` or `|-` paths to hook backwards.

**Fixes (apply every time):**
- Keep `node distance` generous: **at least `1.0cm` vertically** and **`0.85cm–1.15cm` horizontally** between adjacent node boxes.
- For database `cylinder` shapes (`shape border rotate=90`): use `aspect=0.16`, `minimum height=1.15cm`, and **max 3 short lines of text**.
- Use explicit `|-` / `-|` orthogonal elbows with clear standoff stubs (`-- ++(0.40, 0) |- (target.west)`) instead of diagonal `--` lines across multi-column diagrams.
- **Cross-row drop-in / sidecar nodes:** Never anchor a sidecar node using `left=... of bottom_right` unless `bottom_right` is already guaranteed to sit strictly *below* every upper-row node! Instead, anchor the sidecar `below=0.80cm of lower_branch_right`, and align the downstream node via `(upstream_col |- sidecar)`.

### Palette & Typography Defaults
- Keep `font=\scriptsize` inside TikZ nodes so boxes stay compact cleanly.
- Escape every `&`, `_`, `%` inside TikZ node text (`\&`, `\_`, `\%`).
- **Avoid reserved TikZ style names:** never name a custom node style `out` or `in` (reserved for edge exit/entry angles); use `outbox` / `inp` instead.
- Wrap the `tikzpicture` in `\resizebox{\textwidth}{!}{% ... }` inside `figure[htbp]`.

---

## 2. PGFPlots Anti-Collision Rules

- **Multi-panel layouts (`groupplots`):** Always set `group style={group size=2 by 1, horizontal sep=1.75cm}` and `width=0.44\textwidth` to prevent y-axis labels of panel 2 colliding with panel 1.
- **Legends vs. Titles/Bars:** Keep `\legend{...}` outside or cleanly anchored (`at={(0.5, 1.03)}, anchor=south` with `title` raised or moved to caption; or bottom-right inside scatter plots with empty quadrant).
- **Value labels (`nodes near coords`):** Add `enlarge y limits={upper, value=0.14}` or explicit `ymax=1.08`, and lock precision via `nodes near coords style={font=\tiny, /pgf/number format/fixed, /pgf/number format/fixed zerofill, /pgf/number format/precision=3}`.

---

## 3. Booktabs Table Rules

1. **Zero vertical borders** (`|` prohibited); use `\toprule`, `\midrule`, `\bottomrule` from `booktabs`.
2. **Choose ONE responsive width strategy per table (never mix both):**
   - *Strategy A (preferred for prose/schema columns):* `\begin{tabularx}{\linewidth}{@{}l>{\raggedright\arraybackslash}p{3.2cm}Y@{}}` with `\newcolumntype{Y}{>{\raggedright\arraybackslash}X}`. Never wrap `tabularx` in `\resizebox`.
   - *Strategy B (wide numeric matrices):* `\resizebox{\linewidth}{!}{\begin{tabular}{@{}lcccc@{}} ... \end{tabular}}`.
3. **Identifier wrapping:** Use `\allowbreak` inside long monospace names (`V11MultiSpec\allowbreak IsomerCrossPhys`) and `\usepackage[htt]{hyphenat}` globally.
