# Pedagogical Writing Guide for Technical Reports

A great technical report bridges two audiences: a **domain newcomer** who needs mental models, and an **engineer** who needs exact tensor shapes, thresholds, and file paths.

## 1. The Four-Layer Explanation Pattern
For every non-trivial module (e.g., a dual-grid CNN, pairwise attention bias, or consensus reranker), follow this sequence:
1. **Intuition ("Why does this exist?"):** Explain the bottleneck or physical flaw of the naive alternative in 2–3 plain sentences.
2. **Concrete Example (`primerbox`):** Walk through a specific numerical or physical case (e.g., neutral loss of glucose at `162.05 Da` appearing identically on two molecules of different mass; two isomers differing at `27.9949` vs. `28.0313 Da` colliding inside a `0.25 Da` bin).
3. **Formal Specification:** Present the exact equations, tensor dimensions, tolerances, and model weights.
4. **Source Code Anchor:** Point to exact file paths, class/function names, and JSON result keys (`\code{src/vnext\_model.py}`, `\code{results/phase4\_trials.json}`).

## 2. Writing Style Rules
- **Prefer explicit mechanisms over hand-waving:** Instead of *"post-layers refine candidates"*, write each layer's exact matching tolerance, threshold, cutoff, and empirical delta (`+0.0114 MRR@25`).
- **Callout Boxes with Purpose:**
  - `primerbox` (soft blue): Domain intuition & worked numerical proofs.
  - `pitfallbox` (soft red): Data leakage, silent fallbacks, broken assumptions, OOM traps.
  - `keytakeaway` (soft teal): Section-level architectural synthesis.
- **Formatting Hygiene Inside Prose:**
  - Always italicize or `\code{}` exact column names and symbols consistently.
  - Never use raw Unicode arrows or symbols (`->`, `>=` in `\code{}` or `$\to$`, `$\ge$` in prose).
  - Add short optional captions `[Short Title]` on any table/figure whose full caption exceeds ~1.5 lines so `\listoftables` and `\listoffigures` wrap cleanly without overfull hboxes.
