# Paper Minimization Guide: Keep vs. Abstract vs. Hide

A **full academic paper** (`paper.tex`, ~6--12 pages) documents reproducible methodology, diagnostic discoveries, complete ablations, and repository links. A **minimized external brief** (`paper-minimized.tex`, ~2--4 pages) communicates *what problem is solved, the core conceptual insight, verified results, and honest scope* without disclosing proprietary recipes or internal engineering artifacts.

---

## 1. Keep vs. Abstract vs. Hide Matrix

| Content Category | External / IP-Safe Brief (Default) | Double-Blind Anonymized (`--blind`) | Rationale |
| :--- | :--- | :--- | :--- |
| Problem motivation & domain intuition | **Keep** (concise prose) | **Keep** | Frames the scientific contribution without exposing IP. |
| Backbone, encoder, & adapter names | **Hide** (abstract to *Classical Detector* / *Generative Specialist*) | **Hide** or follow venue rule | Protects proprietary stack choices and model recipes. |
| Hyperparameters, optimizers, schedules, LR, batch sizes | **Hide** | **Hide** (unless venue requires) | Prevents trivial replication of training recipes. |
| Exact training datasets & sampling mixes | **Hide** (state only deduplication / leak-audit outcome) | **Hide** | Protects curated data pipelines and weighting. |
| Exact router/fusion equations, feature vectors, weights | **Abstract** (describe zero-param vs.\ calibrated modes qualitatively) | **Abstract** | Preserves intuition while hiding engineered features. |
| Non-proprietary theoretical bounds & propositions | **Keep** (concise statement + proof sketch) | **Keep** | Demonstrates rigor without leaking implementation. |
| Source code URLs, repo names, scripts (`*.py`), CLI flags | **Hide** | **Hide** (strictly forbidden) | Removes internal tooling paths and identifying links. |
| PR numbers, internal version history (`v1`--`v5`), hardware/precision tags | **Hide** | **Hide** | Eliminates internal development chronology. |
| Layer-wise debugging & failed tuning variant sweeps | **Abstract** (one summary sentence of plateau range) | **Abstract** | Keeps the motivating finding without internal laundry. |
| Public benchmark names, protocol metrics, 95\% CIs | **Keep** (exact verified numbers) | **Keep** | Grounded evaluation requires exact, uninflated numbers. |
| Data/leakage exclusions & honest limitations | **Keep** (e.g., excluding contaminated subset, regressions, scope caveats) | **Keep** | Honesty invariant: never hide caveats that bound claims. |
| Bibliography (`references-minimized.bib`) | **Scope** (public benchmark & problem refs only) | **Scope** (no identifying self-citations) | Prevents hidden method names from leaking via References. |
| Author name & affiliation | **Keep** (no repo URL) | **Hide** (replace with *Anonymous Authors*) | Matches external brief vs.\ double-blind review needs. |
| Diagonal background watermark (`eso-pic`) | **Keep** (`TECHNICAL BRIEF` / IP-safe topic / `Compiled: \today`) | **Keep** (`ANONYMOUS BRIEF` / topic / `Compiled: \today`, zero identifiers) | Universal PDF provenance by default; watermark text must pass `--deny` / `--blind` checks. |

---

## 2. Multi-Document Directory Convention

When a single project directory stores the full technical report, full academic paper, and minimized brief side by side:

```text
<project>_report/
|-- technical-report.tex           # Full onboarding manual (TECHNICAL REPORT watermark, 1-col)
|-- technical-report.pdf
|-- sections/                      # Technical report sections (untouched)
|-- paper.tex                      # Full academic paper (PREPRINT watermark, 2-col, ~6-12 pages)
|-- paper.pdf
|-- references.bib                 # Complete bibliography (100% cited by paper.tex)
|-- paper_sections/                # Label prefix: sec:p-*, fig:p-*, tab:p-*, eq:p-*
|-- paper-minimized.tex            # Minimized external brief (TECHNICAL BRIEF watermark, 2-col, 2-4 pages)
|-- paper-minimized.pdf
|-- references-minimized.bib       # Scoped bibliography (100% cited by paper-minimized.tex)
`-- paper_minimized_sections/      # Label prefix: sec:m-*, fig:m-*, tab:m-*, eq:m-*
    |-- 01_overview.tex
    |-- 02_approach.tex
    |-- 03_results.tex
    `-- 04_scope.tex
```

Always pass the matching `--stem` flag to all auditors:
- `audit_latex_build.py <dir> --stem paper-minimized`
- `audit_bibtex.py <dir> --stem paper-minimized`
- `audit_minimization.py <dir> --stem paper-minimized --max-pages 4`

---

## 3. Redaction Quality Checklist

1. **Zero dangling references:** After removing detailed sections or citations, verify zero undefined `\ref`, `\Cref`, or `\cite` warnings.
2. **No side-channel leaks in `.bib`, captions, or TikZ labels:** Audit figure node text, plot legends, table headers, footnotes, and bibliography entries---not just body prose.
3. **Balanced, airy 2--4 page layout:** Do not cram a 10-page paper into 4 pages with tiny fonts; synthesize tight prose and keep only the highest-signal figures and tables.
4. **Honesty preserved:** Every remaining metric matches the verified source paper exactly, and key limitations (known-domain scope, subset overlaps/exclusions, notable regressions, missing negative-class evaluation) remain clearly stated.
