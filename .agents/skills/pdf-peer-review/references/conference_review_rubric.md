# Conference Peer Review Rubric & Output Template

Use this rubric to produce balanced, calibrated, evidence-cited reviews across technical reports, academic papers, and minimized briefs.

---

## 1. Document-Type Calibration Matrix

| Document Type | Primary Scoring Focus | Do NOT Penalize For | Strict Red Flags |
| :--- | :--- | :--- | :--- |
| **Academic / Summary Paper** | Novelty, soundness, baselines, ablations, CIs, reproducibility, limitations, visual clarity | Omitting raw engineering dumps (Parquet column lists, CLI flags, PR logs) | Unsupported generalization claims, missing uncertainty, leaky splits, missing key baselines |
| **Technical Report** | Pedagogical clarity, domain primer, schema/dataflow precision, symbol/glossary completeness, leakage traps | Incremental engineering tone, lack of novel theorem, longer page count | Circular definitions, undefined scalars, inconsistent aliases, missing error/caveat notes |
| **Minimized / IP-Safe Brief** | Conceptual coherence, verified headline CIs, honest scope caveats, clean executive readability | Omitting proprietary backbones, hyperparameters, training mixes, repo links, or internal module names | Overclaiming beyond redacted evidence, hiding known regressions or exclusions, leaking sensitive IP |
| **External Preprint / Spec** | Technical correctness, assumption transparency, empirical validity, edge-case coverage | Formatting differing from LaTeX house templates | Cherry-picked metrics, unverified citations, internal contradictions |

---

## 2. Six Evaluation Axes

1. **Summary & Claim Verification:** Does the paper clearly state what it solves, what it proposes, and what each headline number actually measures?
2. **Soundness & Statistical / Leakage Rigor:** Are proofs, derivations, train/test splits, deduplication checks, and confidence intervals mathematically valid? Are evaluation regimes separated cleanly (e.g., offline vs.\ end-to-end, contaminated vs.\ cleaned subsets)?
3. **Novelty & Significance:** How meaningful is the contribution relative to prior work or standard baselines? (For technical reports, evaluate *engineering and diagnostic value*.)
4. **Experimental Evidence & Ablations:** Are key design choices isolated? Are negative results, plateaus, or subset regressions reported honestly?
5. **Clarity, Visual Presentation & Reproducibility:** Is the notation consistent? Are figures legible without overlapping labels or cramped arrows? Are axes, units, and baselines labeled clearly? Are code/protocol details adequate for the document's disclosure profile?
6. **Limitations & Epistemic Honesty:** Are domain boundaries (known vs.\ unseen distributions, missing negative-class metrics, pending scores) explicitly acknowledged in both Abstract and Discussion?

---

## 3. Rating Scales (Calibrated to NeurIPS / ICML / ICLR Conventions)

### Overall Score (1--10)
- **9--10 (Strong Accept / Exemplar):** Groundbreaking or exemplary rigor; practically zero methodological flaws; compelling evidence and crystal-clear presentation.
- **8 (Accept — Top Tier):** Strong contribution, solid proofs/experiments, honest limitations; only minor polish items remain.
- **7 (Accept):** Good contribution with convincing evidence; clear strengths outweigh addressable weaknesses.
- **6 (Weak Accept / Marginally Above Threshold):** Worth sharing/accepting; sound core idea, minor gaps in ablations, baselines, or clarity.
- **5 (Borderline / Marginally Below Threshold):** Interesting idea or findings, but one or more non-trivial gaps in evidence, clarity, or scope prevent confident approval.
- **4 (Weak Reject):** Promising motivation, but significant methodological, baseline, or presentation weaknesses require major revision.
- **3 (Reject):** Clear flaws in claims, evaluation protocol, or rigor outweigh current contributions.
- **1--2 (Strong Reject):** Fundamentally flawed, unsubstantiated, or severely incomplete.

### Sub-Scores (1--4)
- **Soundness:** `4` Excellent / `3` Good / `2` Fair / `1` Poor
- **Presentation:** `4` Excellent / `3` Good / `2` Fair / `1` Poor
- **Contribution / Utility:** `4` Excellent / `3` Good / `2` Fair / `1` Poor

### Reviewer Confidence (1--5)
- **5:** Absolute certainty; deeply familiar with the exact task, metrics, and literature.
- **4:** Confident, but minor chance of overlooking a narrow detail.
- **3:** Fairly confident; familiar with the broad area, checked key derivations/evidence carefully.
- **2:** Willing to defend assessment, though specialized nuances could affect the conclusion.
- **1:** Broad/educated assessment outside core sub-specialty.

---

## 4. Structured Review Template

```markdown
# Peer Review: <Document Title>

**Document Type:** <academic-paper | technical-report | minimized-brief> | **Pages:** <N> | **Watermark:** <present/text or missing>

## 1. Summary
3--5 concise sentences summarizing the problem, core method/insight, primary quantitative findings, and stated caveats in your own words.

## 2. Strengths
- **[S1]** <Concrete strength> *(p. X, Sec. Y / Fig. Z / Tab. W)*

## 3. Major Weaknesses
- **[W1]** <Substantive flaw, gap, or risk + why it matters> *(p. X, Sec. Y / Eq. Z)*

## 4. Minor Weaknesses & Presentation Polish
- **[M1]** <Notation, caption, layout, typo, or draft-defect note> *(p. X)*

## 5. Questions for Authors
- **[Q1]** <Specific, answerable question tied to a major weakness or ambiguity> *(p. X)*

## 6. Claim-vs.-Evidence Audit Table
| Headline Claim | Cited Location | Supporting Evidence | Verdict |
| :--- | :--- | :--- | :--- |
| <claim> | <p. X, Abstract/Sec. Y> | <Tab. W / Fig. Z / Prop. K> | Supported / Partially Supported / Caveat Missing / Unverified |

## 7. Visual, Layout & Watermark Inspection
- Concise findings from inspected rendered PNG pages (margins/gutters, TikZ/PGFPlots collisions, tables, final-page column balance, watermark legibility, broken glyphs).

## 8. Scores & Recommendation
- **Overall:** X / 10 (<Label>)
- **Soundness:** X / 4 | **Presentation:** X / 4 | **Contribution:** X / 4 | **Confidence:** X / 5

## 9. Prioritized Revision Roadmap
- **P0 (Must-Fix):** ...
- **P1 (Should-Fix):** ...
- **P2 (Nice-to-Have):** ...
```
