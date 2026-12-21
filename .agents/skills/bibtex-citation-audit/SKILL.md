---
name: bibtex-citation-audit
description: >-
  Builds and audits grounded BibTeX bibliographies (references.bib) for LaTeX
  academic papers: checks duplicate keys, missing required fields, unescaped
  LaTeX characters, missing or uncited citation keys, and BibTeX .blg warnings.
  Use when creating references.bib, converting \refnote links to BibTeX, or
  verifying citations before submission.
---

# BibTeX Citation Hygiene & Grounded Verification

Every academic paper must carry a clean, zero-warning, 100%-grounded `references.bib` where every cited key resolves and zero unused entries pollute the bibliography.

## Workflow

1. **Ground every entry (zero fabrication):**
   - Extract DOIs, arXiv IDs, titles, authors, venues, years, and URLs directly from verified technical-report `\refnote{...}` entries, repository metadata, or live web searches.
   - Never guess or invent DOIs, page numbers, or publication years.
2. **Author clean BibTeX entries:**
   - Wrap proper-noun acronyms and chemical terms in braces so BibTeX sentence-casing never lowercases them (`{MS/MS}`, `{LC-MS/MS}`, `{PubChem}`, `{InChIKey}`, `{COCONUT}`, `{GNPS}`, `{ICEBERG}`, `{GLACIER}`, `{LightGBM}`, `{CatBoost}`, `{timsTOF}`, `{SMILES}`).
   - Escape `&` as `\&` and `_` as `\_` in text fields (`author`, `title`, `journal`, `booktitle`, `note`), while leaving `url` and `doi` fields unescaped so `\url{...}` / `\href{...}` work properly.
   - Keep citation keys descriptive and consistent (e.g., `wang2016gnps`, `duhrkop2015csifingerid`, `goldman2024iceberg`).
   - Use `@misc` with `howpublished = {\url{...}}` and `note = {...}` for software, datasets, and upstream competition notebooks. For living web databases or software without a fixed publication year, use `year = {n.d.}` (never invent a year) plus `note = {Accessed YYYY}` so `unsrtnat` emits zero `empty year` warnings.
   - Avoid `author = {Name, et al.}` (which BibTeX parses as surname `et al.`, rendering `"et al. Name."`); use standard `and` lists or double-braced institutional/group strings when individual first names are unavailable.
3. **Compile with BibTeX via `latexmk`:**
   ```bash
   cd /path/to/paper_dir
   latexmk -pdf -bibtex -synctex=1 -interaction=nonstopmode -file-line-error paper.tex
   ```
4. **Run the automated citation auditor:**
   ```bash
   python3 .agents/skills/bibtex-citation-audit/scripts/audit_bibtex.py \
     /path/to/paper_dir --stem paper
   ```
   This verifies:
   - zero duplicate BibTeX keys across referenced `.bib` files,
   - required fields present (`author`, `title`, and `year` or `howpublished` for `@misc`),
   - zero unescaped `&` or `_` outside math/URL/DOI fields,
   - zero `\cite`/`\citep`/`\citet`/`\citeauthor`/`\citeyear`/`\citealt`/`\citealp` keys missing from `.bib`,
   - zero uncited `.bib` entries, and
   - zero BibTeX `.blg` errors or warnings (`Warning--`, `I found no`, `error message`).
5. **Check URL wrapping on rendered PNGs:**
   - In two-column papers, add `\usepackage{url}` and `\def\UrlBreaks{\do\/\do-\do.\do_\do:\do?\do=\do&}` plus `breaklinks=true` in `hyperref`, then inspect the References pages via `latex-visual-qa`.
