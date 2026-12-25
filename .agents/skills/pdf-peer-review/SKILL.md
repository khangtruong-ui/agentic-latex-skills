---
name: pdf-peer-review
description: >-
  Acts as a rigorous, constructive conference peer reviewer (NeurIPS/ICML/ICLR/CVPR
  style) for any PDF: extracts structured metadata, headings, watermark status,
  rigor markers, and draft defects via script, visually inspects key rendered pages,
  audits claim-to-evidence alignment and leakage risks, and outputs a page-cited
  rubric-scored review with concrete revision priorities.
---

# Conference-Style PDF Peer Review

Review any academic paper, summary preprint, technical report, or minimized brief with the rigor, fairness, and specificity of a senior Area Chair / conference reviewer. Every critique MUST cite an exact page, section, figure, table, or equation from the PDF---never invent flaws or emit generic boilerplate.

## Workflow

### Phase 1: Automated Extraction & Visual Triage
1. Run the bundled triage script to build a structured review pack:
   ```bash
   python3 .agents/skills/pdf-peer-review/scripts/extract_pdf_review_pack.py \
     /path/to/document.pdf --out-dir /tmp/review_pack --render-pages key
   ```
   Pass `--render-pages all` for short papers/briefs ($\le 10$ pages) or `--strict` to fail if unresolved draft markers (`??`, `[?]`, `TODO`, `TBD`, `FIXME`) appear in extracted PDF text.
2. Read the generated `review_pack.json` and `pages_text.txt` (or read pages directly via `read_file`) to map:
   - inferred document type (`technical-report`, `minimized-brief`, or `academic-paper`),
   - section structure, page budget, figure/table/algorithm/proposition counts,
   - watermark status and compiled date,
   - build/draft defects (`??`, `[?]`, `TODO`, `TBD`, `FIXME`), and
   - epistemic rigor markers (confidence intervals, ablations, leakage/overlap audits, limitations, negative results, repository links).
3. **Visually inspect rendered PNGs** (`<out-dir>/pages/*.png`) for page 1, concluding/references page, and figure/table-dense pages: check typography, overlapping labels, arrow clarity, gutter/margin overflows, watermark legibility, and column balance.

### Phase 2: Claim-to-Evidence & Soundness Audit
1. Extract every headline claim from the Abstract, Introduction, and Conclusion (metrics, deltas, theoretical guarantees, generalization scope, failure diagnoses).
2. Trace each claim to its supporting table, figure, proof, or citation:
   - Flag **ungrounded or overstated claims** (e.g., claiming OOD generalization when tests cover known generator families, or reporting point deltas without uncertainty vs. noise floor).
   - Audit **validation & leakage hygiene** (train/test overlap, deduplication, split contamination, metric gaming, missing negative-class evaluation).
   - Check **missing baselines / unfair comparisons** (resolution mismatches, offline vs. end-to-end gaps, single-seed variance).
   - Check **mathematical clarity & notation consistency** (undefined symbols, indexing ambiguity, unstated normalization axes, missing edge cases).

### Phase 3: Document-Type Calibrated Rubric Scoring
Read [`references/conference_review_rubric.md`](./references/conference_review_rubric.md) and calibrate expectations to the PDF's purpose:
- **Academic / Summary Paper:** Full NeurIPS/ICML/ICLR/CVPR scrutiny on novelty, baselines, ablations, statistical rigor, reproducibility, clarity, and limitations.
- **Technical Report:** Emphasize onboarding clarity, domain primer accuracy, schema/dataflow completeness, symbol/glossary hygiene, leakage audits, and reproducibility over conference novelty.
- **Minimized / IP-Safe Brief:** Do **NOT** penalize intentional redactions (omitted backbones, hyperparameters, repo URLs, or internal modules). *Do* strictly audit internal consistency, honesty of caveats, clarity of conceptual claims, verified headline intervals, and absence of hype.

### Phase 4: Structured, Actionable Review Output
Follow the exact report template in [`references/conference_review_rubric.md`](./references/conference_review_rubric.md):
1. **Summary & Document Context** (inferred type, page count, core contribution in your own words).
2. **Strengths** (bulleted, citing exact pages/tables/figures).
3. **Major Weaknesses** (substantive soundness, evidence, leakage, or clarity issues with exact citations).
4. **Minor Weaknesses & Presentation Polish** (notation, visual layout, captions, typos, broken markers).
5. **Questions for Authors** (specific, answerable questions tied to the rebuttal phase).
6. **Claim-vs.-Evidence Audit Table** (`Claim | Cited Location | Supporting Evidence | Verdict`).
7. **Visual / Layout / Watermark Notes** (grounded in inspected PNGs).
8. **Scores & Confidence** (Overall 1--10, Soundness 1--4, Presentation 1--4, Contribution 1--4, Confidence 1--5, calibrated to document type).
9. **Prioritized Revision Roadmap** (`P0 Must-Fix` / `P1 Should-Fix` / `P2 Nice-to-Have`).

Clean up `/tmp/review_pack` when finished (unless the user asked to keep artifacts). If the user wants revisions applied to `.tex` sources, hand off to `pdf-rebuttal-revision`.
