# agentic-latex-skills

Agent instructions (`AGENTS.md`) and modular skills (`.agents/skills/`) for turning complex codebases, git histories, and experiment ledgers into thoroughly grounded, visually verified **LaTeX technical reports** and **concise two-column academic papers**.

---

## Repository Layout

```text
agentic-latex-skills/
├── AGENTS.md                           # Master instructions & quality gates for coding/writing agents
├── CLAUDE.md -> AGENTS.md              # Relative symlink exposing master instructions to Claude Code
├── README.md
├── .claude/
│   └── skills -> ../.agents/skills     # Relative symlink exposing skills to Claude Code
└── .agents/
    └── skills/
        ├── repo-to-latex-report/       # End-to-end modular report synthesis workflow & style templates
        ├── paper-drafting/             # Report-to-paper distillation, IMRaD narrative & 2-col template
        ├── paper-minimization/         # Non-destructive 2-4p external/IP-safe/blind brief & leak auditor
        ├── bibtex-citation-audit/      # Grounded BibTeX verifier (keys, fields, escaping, .blg)
        ├── venue-formatting/           # Two-column float placement, math breaks, URL wrapping & balance
        ├── latex-diagram-design/       # Collision-free TikZ architecture flows & PGFPlots charts
        ├── latex-visual-qa/            # Stem-scoped .log/.blg/watermark auditor + PNG rasterizer
        ├── git-pr-ablation-mining/     # Git/PR/JSON metric miner -> timelines & verified ablation tables
        ├── pdf-peer-review/            # Conference-style PDF peer reviewer, rubric & review-pack script
        ├── pdf-persona-qa/             # Expertise-calibrated reader Q&A ("new guy", specialist) & jargon scan
        └── pdf-rebuttal-revision/      # Point-by-point author rebuttal & grounded .tex patch protocol
```

---

## Skills Included

1. **`repo-to-latex-report`** ([`SKILL.md`](.agents/skills/repo-to-latex-report/SKILL.md))
   Modular report blueprint covering domain primers, worked numerical examples, exact I/O & Parquet/binary schemas, database interactions, multi-generation architectures, PDF watermarks, zero-ambiguity symbol/indexing audit passes, and beginner glossaries. Includes [`report_structure_template.md`](.agents/skills/repo-to-latex-report/references/report_structure_template.md) and [`pedagogical_writing_guide.md`](.agents/skills/repo-to-latex-report/references/pedagogical_writing_guide.md).

2. **`paper-drafting`** ([`SKILL.md`](.agents/skills/paper-drafting/SKILL.md))
   Distills a codebase or full technical report into a concise, reader-first academic paper (~8–12 two-column pages) with thesis-driven IMRaD flow, keep-vs.-omit editorial discipline, closed-form derivations, honest negative ablations, and dual-document layout conventions. Includes [`report_to_paper_guide.md`](.agents/skills/paper-drafting/references/report_to_paper_guide.md) and [`paper_template.tex`](.agents/skills/paper-drafting/references/paper_template.tex).

3. **`bibtex-citation-audit`** ([`SKILL.md`](.agents/skills/bibtex-citation-audit/SKILL.md))
   Grounded BibTeX hygiene workflow and script ([`audit_bibtex.py`](.agents/skills/bibtex-citation-audit/scripts/audit_bibtex.py)) verifying duplicate keys, required fields, unescaped `&`/`_` characters, missing or uncited citation keys across `\input`/`\include` trees, and `.blg` errors/warnings.

4. **`venue-formatting`** ([`SKILL.md`](.agents/skills/venue-formatting/SKILL.md))
   Two-column layout and float-engineering playbook covering `\columnwidth` vs.\ `figure*`/`table*` (`dblfloatfix`), narrow-column equation breaking, breakable bibliography URLs, and balanced final pages (`flushend`/`balance`).

5. **`latex-diagram-design`** ([`SKILL.md`](.agents/skills/latex-diagram-design/SKILL.md))
   Battle-tested TikZ & PGFPlots rules that prevent cramped/backward arrows, node overlaps behind cross-branch connectors, PGFPlots legend/label collisions, and `tabularx`/`\resizebox` errors. Includes [`tikz_pgfplots_rules.md`](.agents/skills/latex-diagram-design/references/tikz_pgfplots_rules.md).

6. **`latex-visual-qa`** ([`SKILL.md`](.agents/skills/latex-visual-qa/SKILL.md))
   Automated post-build quality gate combining multi-pass `latexmk`, [`audit_latex_build.py`](.agents/skills/latex-visual-qa/scripts/audit_latex_build.py) (stem-scoped `\input`/`\include` tracing for multi-document directories, fatal errors, undefined refs/citations, BibTeX `.blg` checks, overfull hboxes $> 2\text{ pt}$, raw UTF-8 hazards, misplaced footnotes, duplicate `\label{...}` keys, `algobox` `Inputs:`/`Output:` contracts, and universal `eso-pic` + `\AddToShipoutPictureBG` watermark checks with `--allow-no-watermark` opt-out), and [`render_pdf_pages.sh`](.agents/skills/latex-visual-qa/scripts/render_pdf_pages.sh) (`pdftoppm`) for multimodal PNG inspection.

7. **`git-pr-ablation-mining`** ([`SKILL.md`](.agents/skills/git-pr-ablation-mining/SKILL.md))
   Procedure and script ([`extract_git_pr_timeline.py`](.agents/skills/git-pr-ablation-mining/scripts/extract_git_pr_timeline.py)) for extracting commit/PR histories, distinguishing leaky vs. leak-free validation regimes, and building auditable progression tables directly from JSON trial logs.

8. **`paper-minimization`** ([`SKILL.md`](.agents/skills/paper-minimization/SKILL.md))
   Non-destructive workflow for producing a separate 2--4 page two-column external/IP-safe or double-blind brief (`paper-minimized.tex` + `references-minimized.bib`) that hides proprietary recipes, code/internal artifacts, or identifying metadata while preserving verified headline results, honest caveats, and an IP-safe diagonal watermark. Includes [`minimization_guide.md`](.agents/skills/paper-minimization/references/minimization_guide.md), [`minimized_template.tex`](.agents/skills/paper-minimization/references/minimized_template.tex), and [`audit_minimization.py`](.agents/skills/paper-minimization/scripts/audit_minimization.py).

9. **`pdf-peer-review`** ([`SKILL.md`](.agents/skills/pdf-peer-review/SKILL.md))
   Conference-calibrated peer reviewer workflow (NeurIPS/ICML/ICLR/CVPR rubric adapted across academic papers, technical reports, and minimized briefs) with claim-to-evidence auditing, leakage scrutiny, visual PNG inspection, and [`extract_pdf_review_pack.py`](.agents/skills/pdf-peer-review/scripts/extract_pdf_review_pack.py) for automated triage (structure, watermark text, rigor markers, and `??`/`[?]`/`TODO` defect flags). Includes [`conference_review_rubric.md`](.agents/skills/pdf-peer-review/references/conference_review_rubric.md).

10. **`pdf-persona-qa`** ([`SKILL.md`](.agents/skills/pdf-persona-qa/SKILL.md))
    Expertise-calibrated reader & questioning skill ("the new guy", onboarding teammate, adjacent researcher, skeptical domain specialist, external stakeholder, or custom user persona) tailored to PDF type. Uses [`scan_pdf_jargon_and_terms.py`](.agents/skills/pdf-persona-qa/scripts/scan_pdf_jargon_and_terms.py) to flag unexpanded acronyms, abrupt identifiers, and dense pages, producing a page-cited Question Bank + Comprehension Friction Scorecard or running interactive Socratic Q&A. Includes [`persona_profiles.md`](.agents/skills/pdf-persona-qa/references/persona_profiles.md).

11. **`pdf-rebuttal-revision`** ([`SKILL.md`](.agents/skills/pdf-rebuttal-revision/SKILL.md))
    Closes the review/Q&A loop by triaging feedback into four buckets (`DIRECT_FIX`, `VERIFY_FIRST`, `LIMITATION`, `SIGNPOST`), applying minimal grounded `.tex` patches that preserve multi-document prefixes, watermarking, and minimization boundaries, and producing a point-by-point author rebuttal / revision ledger. Includes [`rebuttal_and_patch_protocol.md`](.agents/skills/pdf-rebuttal-revision/references/rebuttal_and_patch_protocol.md).

---

## Quick Usage

### Option A: Copy into any project repository
```bash
cp AGENTS.md /path/to/your-project/
ln -sfn AGENTS.md /path/to/your-project/CLAUDE.md
mkdir -p /path/to/your-project/.agents/skills /path/to/your-project/.claude
cp -r .agents/skills/* /path/to/your-project/.agents/skills/
ln -sfn ../.agents/skills /path/to/your-project/.claude/skills
```
In this repository, `.claude/skills` is symlinked to `../.agents/skills` and `CLAUDE.md` is symlinked to `AGENTS.md`, so Claude Code and Antigravity share the exact same single source of truth.

### Option B: Install globally for agent runtimes
Symlink the individual skills into your agent configuration directory (e.g., `~/.gemini/config/skills/` or `~/.codex/skills/`):
```bash
for s in .agents/skills/*; do
  ln -sfn "$(pwd)/$s" "$HOME/.gemini/config/skills/$(basename "$s")"
done
```

### Running the bundled verification utilities
```bash
# Audit a compiled technical report or academic paper (stem-scoped; verifies watermark by default)
python3 .agents/skills/latex-visual-qa/scripts/audit_latex_build.py /path/to/report_dir --stem paper

# Opt out of watermark enforcement only for explicit camera-ready submissions
python3 .agents/skills/latex-visual-qa/scripts/audit_latex_build.py /path/to/report_dir --stem paper --allow-no-watermark

# Audit BibTeX entries, citations, escaping, and .blg diagnostics
python3 .agents/skills/bibtex-citation-audit/scripts/audit_bibtex.py /path/to/report_dir --stem paper

# Audit a minimized external/IP-safe or double-blind brief for page count and hidden-term leaks
python3 .agents/skills/paper-minimization/scripts/audit_minimization.py /path/to/report_dir --stem paper-minimized --max-pages 4 --deny TermA

# Extract a conference peer-review triage pack (+ optional rendered key pages)
python3 .agents/skills/pdf-peer-review/scripts/extract_pdf_review_pack.py /path/to/report_dir/paper.pdf --out-dir /tmp/review_pack --render-pages key --strict

# Scan a PDF for unexpanded acronyms, abrupt code identifiers, and jargon-dense pages
python3 .agents/skills/pdf-persona-qa/scripts/scan_pdf_jargon_and_terms.py /path/to/report_dir/paper.pdf --top 20

# Render specific pages for visual inspection
.agents/skills/latex-visual-qa/scripts/render_pdf_pages.sh /path/to/report_dir/paper.pdf /tmp/preview 1 3 5 7

# Extract chronological commit & PR merge timeline from a source repository
python3 .agents/skills/git-pr-ablation-mining/scripts/extract_git_pr_timeline.py /path/to/source_repo --limit 40
```

---

## Notes
- **Universal watermarking:** Every generated LaTeX PDF (`technical-report`, `paper`, `paper-minimized`, and standalone notes) carries a subtle 3-line diagonal `eso-pic` background watermark (`opacity=0.085`) by default; omit *only* when an unwatermarked camera-ready output is explicitly requested (`--allow-no-watermark`).
- For `unsrtnat`/BibTeX entries without a publication year (software, living web databases), use `year = {n.d.}` and `note = {Accessed YYYY}` rather than inventing a year.
- Avoid naming custom TikZ node styles after reserved keys such as `out` or `in`; use `outbox`/`inp` instead.
- For PGFPlots `nodes near coords` on steep curves, either place manual directional labels or add `fixed zerofill, precision=3` to prevent trailing-zero drops and line crossings.
