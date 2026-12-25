# Rebuttal & Grounded Patch Protocol

Use this protocol to turn peer-review critiques or persona Q&A friction lists into defensible author responses and minimal, verified `.tex` edits.

---

## 1. Triage Matrix

| Bucket | When to Assign | Allowed Action | Rebuttal Phrasing Pattern |
| :--- | :--- | :--- | :--- |
| **`DIRECT_FIX`** | Missing intuition, unexpanded acronym, ambiguous index/scope, cramped TikZ/table, missing caveat | Edit `.tex` using verified existing facts | *"Agreed---we clarified X in Sec. Y (p. Z) and added..."* |
| **`VERIFY_FIRST`** | Disputed number, CI, split count, or citation | Re-read source JSON/code/git ledger; correct `.tex` if wrong, or cite verified source | *"We re-verified `<artifact>`; the exact value is X (updated in Tab. Y / confirmed on p. Z)."* |
| **`LIMITATION`** | Valid request for new experiment, dataset, or theoretical proof not currently available | Add explicit caveat/future-work statement in `.tex` (no fake numbers!) | *"Thank you for highlighting this gap. We do not yet have X; we explicitly note this scope limit in Sec. Y (p. Z)."* |
| **`SIGNPOST`** | Fact already present in PDF, missed by reviewer due to buried placement | Keep core result + tighten Abstract/Intro/table signpost so it stands out | *"This is reported in Tab. Y (p. Z); to make it clearer, we added an explicit pointer in Sec. X."* |

---

## 2. Guardrails During Patching

1. **Zero metric inflation or silent deletion:** Never delete a negative ablation or caveat just because a reviewer criticized it.
2. **Multi-document isolation:** Do not cross-contaminate `technical-report.tex`, `paper.tex`, and `paper-minimized.tex`. Confirm which stem(s) are in scope before editing.
3. **Preserve minimization boundaries:** If a reviewer of `paper-minimized.tex` asks for proprietary details (hyperparameters, backbone names, exact splits), answer conceptually and note the disclosure boundary rather than leaking sensitive IP.
4. **Preserve universal watermarks:** Keep `\usepackage{eso-pic}` and `\AddToShipoutPictureBG` intact (or update `Compiled: \today` cleanly on rebuild).
5. **Re-run every gate on every touched stem:** `latexmk`, `audit_latex_build.py`, `audit_bibtex.py` (if BibTeX), `audit_minimization.py` (if minimized), and visual PNG inspection.

---

## 3. Point-by-Point Rebuttal / Revision Ledger Template

```markdown
# Point-by-Point Rebuttal & Revision Ledger: <Document Stem>

**Target PDF:** `<stem>.pdf` (updated from X pages to Y pages) | **Verification:** Build [PASS], BibTeX [PASS/N/A], Minimization [PASS/N/A], Visual QA [PASS]

## Executive Summary of Changes
- 2--4 bullets summarizing the highest-impact revisions made.

## Detailed Responses

| ID | Concern (Summary) | Bucket | Response | Exact Change (`file` / PDF p.) |
| :--- | :--- | :--- | :--- | :--- |
| W1 | ... | DIRECT_FIX | ... | `paper_sections/04_...tex` (p. X) |
| Q1 | ... | VERIFY_FIRST | ... | Verified in `<ledger>`; clarified p. Y |
| W2 | ... | LIMITATION | ... | Added caveat in Sec. Z (p. W) |
| M1 | ... | SIGNPOST | ... | Added pointer in Abstract & Tab. T (p. 1, 5) |
```
