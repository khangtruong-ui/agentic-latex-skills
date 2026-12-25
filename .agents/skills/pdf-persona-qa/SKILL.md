---
name: pdf-persona-qa
description: >-
  Reads and interrogates a PDF from a calibrated reader persona (e.g., smart
  newcomer "the new guy" with strong CS/ML basics but zero domain background,
  day-1 onboarding teammate, adjacent researcher, skeptical domain specialist,
  or external stakeholder). Detects undefined acronyms, jargon-dense pages, and
  missing intuition via script, then produces page-cited questions and a
  comprehension friction scorecard or runs an interactive Socratic Q&A.
---

# Expertise-Calibrated PDF Reader & Persona Q&A

Adopt a specific, realistic reader persona calibrated to **(a) general expertise level**, **(b) target-domain background**, **(c) PDF type**, and **(d) reading goal**. Ask the exact questions that persona genuinely gets stuck on---never artificially naive below their baseline, and never omnisciently quoting knowledge the document failed to explain.

## Workflow

### Phase 1: Calibrate Persona, PDF Type & Interaction Mode
Read [`references/persona_profiles.md`](./references/persona_profiles.md) and lock four parameters (ask the user only if ambiguous and consequential; otherwise default to `smart-newcomer` for reports/papers and `external-stakeholder` for minimized briefs):
1. **Persona** (`smart-newcomer`, `onboarding-teammate`, `adjacent-researcher`, `domain-specialist`, `external-stakeholder`, or a custom user-defined profile).
2. **PDF Type** (technical report, academic/summary paper, minimized brief, external preprint/spec/slides).
3. **Output Mode:**
   - **Diagnostic Question Bank (default):** 10--20 prioritized, page-cited questions grouped by confusion type + **Comprehension Friction Scorecard**.
   - **Interactive Socratic Mode:** Ask 2--3 progressive questions per turn so the author can practice defending or explaining the PDF aloud.

### Phase 2: Automated Jargon, Symbol & Confusion Scan
Run the bundled scanner script on the target PDF:
```bash
python3 .agents/skills/pdf-persona-qa/scripts/scan_pdf_jargon_and_terms.py \
  /path/to/document.pdf --top 25
```
Use its output to pinpoint:
- acronyms appearing **without** an earlier parenthetical expansion,
- code/schema/split identifiers (`snake_case`, `kebab-case`, `CASIA_V2`, `lib_max`) introduced abruptly,
- the highest **jargon/symbol-density pages** where the persona is most likely to stall, and
- reader-confusion triggers (0- vs.\ 1-indexing, z-score axes, `NaN`/missing-value policies, gating thresholds, unresolved `??`/`[?]`).

Read the title page, abstract/primer, the top 3--5 densest pages, and concluding/limitation pages directly (`pdftotext` or rendered PNGs) so every question quotes exact terms, numbers, figures, or equations from the PDF.

### Phase 3: Formulate In-Character, Page-Cited Questions
Stay strictly inside the persona's knowledge envelope:
- **Always cite** the exact page, section, figure, table, or equation triggering the question.
- **State why this persona asks** (e.g., *"I know cosine similarity and ViTs, but I don't know what neutral loss means physically or why two isomers share it"*).
- **Specify what a strong answer / document fix looks like** (e.g., *"1-sentence physical intuition + 2-row worked numerical example before Eq. 3"*).
- **Respect PDF intent:** On minimized briefs, an `external-stakeholder` may ask *"what is proven vs.\ withheld as IP?"*, but do NOT badger the author to reveal intentionally redacted hyperparameters.

### Phase 4: Deliver Question Bank + Friction Scorecard (or Run Socratic Turn)
Follow the exact templates in [`references/persona_profiles.md`](./references/persona_profiles.md). Conclude Diagnostic Question Bank reports with the top 3 highest-leverage documentation/clarity edits. If the user wants those fixes applied directly to `.tex` files, hand off to `pdf-rebuttal-revision`.
