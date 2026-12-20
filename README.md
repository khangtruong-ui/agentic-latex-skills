# agentic-latex-skills

Agent instructions (`AGENTS.md`) and modular skills (`.agents/skills/`) for turning complex codebases, git histories, and experiment ledgers into thoroughly grounded, visually verified LaTeX technical reports—and structured cleanly for future academic paper writing skills.

---

## Repository Layout

```text
agentic-latex-skills/
├── AGENTS.md                           # Master instructions & quality gates for coding/writing agents
├── README.md
└── .agents/
    └── skills/
        ├── repo-to-latex-report/       # End-to-end modular report synthesis workflow & style templates
        ├── latex-diagram-design/       # Collision-free TikZ architecture flows & PGFPlots charts
        ├── latex-visual-qa/            # Log auditor (Python) + PNG rasterizer (Bash) + inspection loop
        └── git-pr-ablation-mining/     # Git/PR/JSON metric miner -> timelines & verified ablation tables
```

---

## Skills Included

1. **`repo-to-latex-report`** ([`SKILL.md`](.agents/skills/repo-to-latex-report/SKILL.md))
   Modular report blueprint covering domain primers, worked numerical examples, exact I/O & Parquet/binary schemas, database interactions, multi-generation architectures, PDF watermarks, zero-ambiguity symbol/indexing audit passes, and beginner glossaries. Includes [`report_structure_template.md`](.agents/skills/repo-to-latex-report/references/report_structure_template.md) and [`pedagogical_writing_guide.md`](.agents/skills/repo-to-latex-report/references/pedagogical_writing_guide.md).

2. **`latex-diagram-design`** ([`SKILL.md`](.agents/skills/latex-diagram-design/SKILL.md))
   Battle-tested TikZ & PGFPlots rules that prevent cramped/backward arrows, node overlaps behind cross-branch connectors, PGFPlots legend/label collisions, and `tabularx`/`\resizebox` errors. Includes [`tikz_pgfplots_rules.md`](.agents/skills/latex-diagram-design/references/tikz_pgfplots_rules.md).

3. **`latex-visual-qa`** ([`SKILL.md`](.agents/skills/latex-visual-qa/SKILL.md))
   Automated post-build quality gate combining multi-pass `latexmk`, [`audit_latex_build.py`](.agents/skills/latex-visual-qa/scripts/audit_latex_build.py) (catches fatal errors, undefined refs/citations, overfull hboxes $> 2\text{ pt}$, raw UTF-8 hazards, misplaced footnotes in tables/boxes/captions, duplicate `\label{...}` keys, and `algobox` blocks missing `Inputs:`/`Output:`), and [`render_pdf_pages.sh`](.agents/skills/latex-visual-qa/scripts/render_pdf_pages.sh) (`pdftoppm`) for multimodal PNG inspection.

4. **`git-pr-ablation-mining`** ([`SKILL.md`](.agents/skills/git-pr-ablation-mining/SKILL.md))
   Procedure and script ([`extract_git_pr_timeline.py`](.agents/skills/git-pr-ablation-mining/scripts/extract_git_pr_timeline.py)) for extracting commit/PR histories, distinguishing leaky vs. leak-free validation regimes, and building auditable progression tables directly from JSON trial logs.

---

## Quick Usage

### Option A: Copy into any project repository
```bash
cp AGENTS.md /path/to/your-project/
mkdir -p /path/to/your-project/.agents/skills
cp -r .agents/skills/* /path/to/your-project/.agents/skills/
```

### Option B: Install globally for agent runtimes
Symlink the individual skills into your agent configuration directory (e.g., `~/.gemini/config/skills/` or `~/.codex/skills/`):
```bash
for s in .agents/skills/*; do
  ln -sfn "$(pwd)/$s" "$HOME/.gemini/config/skills/$(basename "$s")"
done
```

### Running the bundled verification utilities
```bash
# Audit a compiled LaTeX directory
python3 .agents/skills/latex-visual-qa/scripts/audit_latex_build.py /path/to/report_dir

# Render specific pages for visual inspection
.agents/skills/latex-visual-qa/scripts/render_pdf_pages.sh /path/to/report_dir/main.pdf /tmp/preview 1 13 20-23

# Extract chronological commit & PR merge timeline from a source repository
python3 .agents/skills/git-pr-ablation-mining/scripts/extract_git_pr_timeline.py /path/to/source_repo --limit 40
```

---

## Roadmap (Planned Paper Skills)
- `paper-drafting`: Conference/journal manuscript templates, claim-evidence matrices, and concise mathematical exposition.
- `bibtex-citation-audit`: Bibliography hygiene, DOI/arXiv consistency, and uncited/missing key detection.
- `venue-formatting`: Two-column float engineering, NeurIPS/ICML/Bioinformatics style compliance, and page-budget trimming.
