# Pedagogical Writing Guide for Technical Reports

A great technical report bridges two audiences: a **domain newcomer** who needs mental models, and an **engineer** who needs exact tensor shapes, thresholds, and file paths.

## 1. The Four-Layer Explanation Pattern
For every non-trivial module (e.g., a dual-grid CNN, pairwise attention bias, or consensus reranker), follow this sequence:
1. **Intuition ("Why does this exist?"):** Explain the bottleneck or physical flaw of the naive alternative in 2–3 plain sentences.
2. **Concrete Example (`primerbox`):** Walk through a specific numerical or physical case (e.g., neutral loss of glucose at `162.05 Da` appearing identically on two molecules of different mass; two isomers differing at `27.9949` vs. `28.0313 Da` colliding inside a `0.25 Da` bin).
3. **Formal Specification:** Present the exact equations, tensor dimensions, tolerances, and model weights.
4. **Source Code Anchor:** Point to exact file paths, class/function names, and JSON result keys (`\code{src/vnext\_model.py}`, `\code{results/phase4\_trials.json}`).

## 2. Explicit Inputs + Formula & Pseudocode Rule
Choose the clearest mathematical or algorithmic representation for each codebase component rather than burying operations inside long sentences:
- **Use Explicit Input $\to$ Formula Blocks** for scoring functions, feature/prior composites, rank ensembles, losses, and indicator-based guards:
  1. Bullet every input symbol with exact dimension, domain, and default parameter values (`z_q \in \mathbb{R}^D`, `\tau = 0.1`, `\lambda_{\text{pop}} = 0.25`).
  2. Display clean, multi-line `align` equations (wrap long sums across lines with `\nonumber \\ &\quad +` so `audit_latex_build.py` sees zero overfull hboxes).
- **Use Breakable `algobox` (`tcolorbox` + `algpseudocode`) Pseudocode** whenever behavior depends on sequential gating thresholds (`lib_max >= 0.90`), fallback branching (`if/elif/else`), iterative conflict resolution (cross-list `DEDUP`), or time/rerun safety guards. Always state `Inputs:` and `Output:` at the top of the box.

### What to Formalize vs. What to Abstract Away
Diagrams show high-level connectivity, not mathematical semantics. Use this boundary consistently across both model architectures and data-pipeline operations:

| Always Formalize (Formulas / Pseudocode) | Abstract Away (Unless Systems Bottleneck) |
| :--- | :--- |
| Input declarations (shapes, units, domains, constants) | PyTorch tensor plumbing (`unsqueeze`, `permute`, `cat`) |
| Grid binning, Fourier/RBF encodings, pooling & residual updates | Low-level masking/scatter mechanics (`masked_fill`, `scatter_add_`) |
| Composite scoring formulas, z-scoring, LLR, RRF, and multi-view losses | AMP `autocast` contexts, `GradScaler`, and device transfers |
| Gating rules, fallback tolerance switches, deduplication priority | Routine NumPy indexing/dtype casts and multiprocessing boilerplate |

*Exception:* Include low-level PyTorch/CUDA mechanics (like on-GPU `bits_lut` lookup tables or GPU-resident batch caches) when they specifically resolve a documented latency or GPU-starvation bottleneck.

## 3. Writing Style Rules
- **Prefer explicit mechanisms over hand-waving:** Instead of *"post-layers refine candidates"*, write each layer's exact matching tolerance, threshold, cutoff, and empirical delta (`+0.0114 MRR@25`).
- **Callout Boxes with Purpose:**
  - `primerbox` (soft blue): Domain intuition & worked numerical proofs.
  - `pitfallbox` (soft red): Data leakage, silent fallbacks, broken assumptions, OOM traps.
  - `keytakeaway` (soft teal): Section-level architectural synthesis.
  - `algobox` (soft gray + navy header): Concise, readable pseudocode for branching pipelines & gating logic.
- **Formatting Hygiene Inside Prose & Pseudocode:**
  - Always format exact column names and symbols consistently using `\code{...}` (never leave raw Markdown backticks in `.tex` files).
  - Never use raw Unicode arrows or symbols (`->`, `>=` in `\code{}` or `$\to$`, `$\ge$` in prose).
  - Add short optional captions `[Short Title]` on any table/figure whose full caption exceeds ~1.5 lines so `\listoftables` and `\listoffigures` wrap cleanly without overfull hboxes.

## 4. Grounded Reference Footnotes at First Introduction
Newcomers reading a technical report benefit enormously from one-click links to the original papers, database portals, software docs, and upstream notebooks right where each concept first appears:
- **Verify every URL/DOI before writing:** Confirm canonical DOIs, arXiv IDs, official documentation sites, and Kaggle/GitHub URLs via web search or the target repository's own metadata/notebooks. Never guess or hallucinate a DOI.
- **Macro & Citation Format:** Define `\newcommand{\refnote}[2]{\footnote{\href{#1}{#2}}}` in the preamble and write concise citations in prose:
  - *Good (in prose):* `...using \code{ICEBERG}\refnote{https://doi.org/10.1021/acs.analchem.3c05175}{Goldman, Li \& Coley, ICEBERG, \textit{Anal.\ Chem.} (2024); preprint \href{https://arxiv.org/abs/2304.13136}{arXiv:2304.13136}.}`
  - *Good (title-page card):* `\textbf{Source Repository:} & \href{https://github.com/org/repo}{\code{repo}}`
  - *Bad (lost/broken footnote):* Placing `\footnote` or `\refnote` inside `tabular`, `tabularx`, `\caption`, `figure`, or `tcolorbox`.
- **TeX-Safe Escaping Inside `\refnote`:** Escape `&` (`\&`), `_` (`\_`), `%` (`\%`), and accents (`\"u`) in the displayed citation text. Use `\texttt{}` (or `\code{}`) cleanly for URLs/notebook slugs; avoid raw Unicode.
- **One Anchor per Concept:** Attach the link at first meaningful introduction (typically Section 1 for domain basics, Section 2/3 for libraries & databases, and Section 4 for model architectures & upstream notebooks) rather than repeating the same footnote on every mention.

## 5. Zero-Ambiguity Symbol, Indexing & Predicate Hygiene
Readers lose trust immediately when a formula references an unexplained file column, reuses a letter with two meanings, or switches index bases silently. Apply these six rules across every equation, `algobox`, table, and diagram:

| Rule | Bad (Ambiguous) | Good (Self-Contained) |
| :--- | :--- | :--- |
| **Physical meaning, never circular aliases** | "$\mathrm{lib\_max}(m) = \max\code{library\_max}$ from `frozen_candidate_evidence.parquet`." | Define once in a `primerbox`: "$\mathrm{lib\_max}(m) \in [0, 1]$ is molecule $m$'s maximum MS/MS cosine similarity against exact-mass-matched training-library spectra ($0.0$ if unmatched); stored as `lib_max` in Python and column `library_max` in `frozen_candidate_evidence.parquet`." |
| **Translate snapshot predicates** | "$m \in \mathcal{W} \iff r_1(L_{\text{pre-ext}}) = r_1(L_{\text{pre-uniq}})$." | List the chronological snapshot files, then write a 1-sentence plain-English gloss immediately beneath: "i.e., `ExtLib` left Rank~1 unchanged." |
| **Zero symbol collisions** | Using $\sigma$ for sigmoid, std, RBF width, and fused score; $r_k(u)$ for raw score alongside $r_i$ for rank. | Reserve $r_i$ strictly for rank, $s_k(u)$ for raw score, $\sigma_k$ for std, $\sigma_{\text{RBF}}$ for kernel width, and $u_{\text{NEON}}(j)$ for fused score. |
| **Declare 0- vs.\ 1-indexing** | "$-\log(1+i)$" without saying whether Rank~1 is $i=0$ or $i=1$. | State explicitly: "0-indexed $i \in \{0, \dots, 24\}$ (Rank~1 has $i=0$, $-\log(1+0)=0$)" vs.\ "1-indexed $r_i \in \{1, \dots, 25\}$." |
| **State z-score scope & missingness** | "$\operatorname{zscore}(s_k)$" without axis or `NaN` behavior. | State: "$\operatorname{zscore}_{\mathcal{G}}$ standardizes strictly within same-formula group $\mathcal{G}$ (missing entries filled as $0$)" vs.\ "finite-only Top-25 z-score (missing entries stay `NaN`)." |
| **Separate pre-logged vs.\ raw inputs** | "$w_{\text{sid}}\,\text{lsid}_i + w_{\text{lot}}\,\log(1+\text{lotus}_i)$" unexplained. | Note explicitly that `lsid` is already stored as $\log(1+\text{count})$ in the data shards, whereas `lotus` is a raw integer count. |

Also verify every `algobox` starts with both `Inputs:` (declaring every threshold, score variable, and wall-clock unit) and `Output:`, and ensure all diagram nodes use the exact canonical variable names defined in prose (clarifying whenever a flowchart depicts *effective* routing vs.\ *physical* execution order).
