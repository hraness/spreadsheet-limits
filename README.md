# When published data stop at a spreadsheet limit

**Hraness Research · Working paper v0.3.0 · 2 December 2026**

This study asks how often supplementary data appear to lose rows or columns at a spreadsheet limit, and whether the missing data affect a published result. We measured 493,421 supplementary tables from a random sample of one million articles in PubMed Central (PMC). Of the 51,669 articles with a readable table, **89 (0.172%, about 1 in 581)** had a table that ended at a worksheet limit and showed signs that data were missing. The estimated count across the dated archive was 836 articles (95% sampling interval 680–1,017). Excluding a flagged insect chemistry table whose headings accounted for every reported compound gave 88 cases. [Working paper](https://hraness.github.io/spreadsheet-limits/paper.html) · [PDF](https://hraness.github.io/spreadsheet-limits/paper.pdf) · [Article-level evidence](https://hraness.github.io/spreadsheet-limits/result-impact.html)

We also looked for a different spreadsheet error. Excel can display a gene symbol such as SEPT2 as the date 2-Sep. In a separate analysis of articles from 2015–2020, 779 of 2,910 with detected gene lists (26.8%) had a date-like entry in a gene column. These flags identify cells to compare with the original gene list. [Gene-list counts by year](data/screen/gene-date-by-year.tsv)

Published corrections show why a file can look complete when opened. A skin microbiome supplement reached row 65,536, the limit of an older Excel format. The journal's replacement contained 85,332 more numerical entries in total than the PMC copy. A Genographic Project workbook retained 23 later rows despite a gap of 4,761 records. Comparing the two versions revealed the gap. Both examples came from a separate search for published corrections. [Correction notices and paired files](https://hraness.github.io/spreadsheet-limits/corrections.html)

## Inspect the most-cited cases

| Source study | OpenAlex citations, 2 Dec 2026 | What an independent reader can verify |
|---|---:|---|
| [Vickovic et al. · High-definition spatial transcriptomics for in situ tissue profiling](https://hraness.github.io/spreadsheet-limits/case-pmc6765407.html) · DOI 10.1038/s41592-019-0548-y | 1,263 | A later study, SPARK-X, analyzed 103,602 locations. Of these, 57,584 had a label missing from the shared reference table. [Spatial replay](analysis/citation-trace/spatial/README.md) |
| [Razavi et al. · High-intensity sequencing reveals the sources of plasma circulating cell-free DNA variants](https://hraness.github.io/spreadsheet-limits/case-pmc7061455.html) · DOI 10.1038/s41591-019-0652-7 | 893 | All 1,418 labels used by plasmaCHORD match a separate table for Figure 4. That table includes 1,190 labels from chromosomes missing from the short Figure 3 spreadsheet. [Plasma replay](analysis/citation-trace/plasma/README.md) |
| [Eren et al. · Minimum entropy decomposition: Unsupervised oligotyping for sensitive partitioning of high-throughput marker gene sequences](https://hraness.github.io/spreadsheet-limits/case-pmc4817710.html) · DOI 10.1038/ismej.2014.195 | 670 | An earlier count table gives the same five mean abundances as a later study of dental plaque. Using the shared spreadsheet with 255 features changes all five means. [Microbiome replay](analysis/citation-trace/oral/README.md) |

The ranking includes the 89 articles that met the initial criteria, including the insect chemistry case explained on follow-up. Each record links to the paper and lists its citation count at the time of the audit, the spreadsheet measurements, and what we could establish about the role of the affected table. The full inventory also records complete tables, data continued on other sheets, and uncertain cases. [All 89 in citation order](https://hraness.github.io/spreadsheet-limits/most-cited.html) · [Download the inventory of 244 reviewed articles](data/inventory.tsv) · [Sitemap](https://hraness.github.io/spreadsheet-limits/sitemap.xml)

## What happened to published results?

In an ovarian cancer study, ranking genes in the short spreadsheet reproduced the 500 profiles shown in the published heatmap. Applying the same rule to all genes in the archived expression data brought 56 missing genes into the top 500. Two supplementary pathway tests then fell short of the authors' significance cutoff in every reconstruction that reproduced their published tests. All 15 pathway categories shown in Figure 6F still met the cutoff. [Ovarian heatmap and pathways](https://hraness.github.io/spreadsheet-limits/ovarian-trace.html)

In 15 other studies, a published result included information missing from one of its shared tables. Two spreadsheets in a cattle genetics study contained only 5 of the 36 genetic markers associated with milk fat. A companion table contained all 36 markers and confirmed the reported probabilities. In a cotton study, the short genotype table supplied 75 of the 125 plants with a reported genotype. Two companion tables recovered the full count. [Eight source comparisons](analysis/result-impact/README.md)

An insulin resistance study shows what can happen when a reader reruns a calculation on a partial file. The authors' saved results gave 162 significant associations before controls were excluded and 120 sites afterward, matching the published count. Repeating the multiple-testing adjustment using only the available rows would give 107,516 significant associations before excluding controls. [Multiple-testing calculation](analysis/exhibits/README.md)

One other study gave access to a larger source dataset, and one flagged workbook contained the full list of compounds its study reported. For the remaining 71 articles, the available materials left the stage at which the data went missing unresolved. We also examined how later publications used the data from four selected studies. [All 89 assessments](analysis/result-impact/follow-up.tsv) · [Citation search and outcome replays](analysis/citation-trace/README.md)

## Find the evidence behind a number

| Question | Evidence |
|---|---|
| How was the sample selected, and what do the intervals cover? | [Study protocol](review/protocol.md) · [Frozen sample](data/provenance/sample.tsv.gz) · [Estimates](analysis/estimates.tsv) |
| Did the populated rows or columns end at a worksheet limit? | [Source file manifest](data/provenance/files.tsv) · [Independent measurements](data/provenance/remeasurements.tsv) · [Four misleading endpoints](analysis/reader-errors/README.md) |
| Which corrections documented missing spreadsheet data? | [Correction search and comparisons](analysis/corrections/README.md) |
| Which result used the data? | [Full-cohort follow-up](analysis/result-impact/README.md) · [Three most-cited source studies](analysis/top-cases/top-case-notes.md) · [Figure comparisons](analysis/figure-traces/README.md) · [Citing studies and compatible sources](analysis/citation-trace/README.md) |
| Why was a paper included? | [Reader evidence](data/judgments.tsv) · [Table roles](data/role-review.tsv) · [Data dictionary](data/README.md) · [Human rereading worksheet](review/human-worksheet.tsv) |
| Which published releases informed this project? | [Four scholarly release models](review/models/release-models.md) · [Editorial questions and responses](review/editorial-changes.md) · [Manuscript source](paper/manuscript.md) |

## Which spreadsheet limits are involved?

Among the 89 articles, 72 matched a limit of an older Excel format and 17 matched a current limit. Fourteen reached the current row limit of 1,048,576 and four reached the column limit of 16,384, with one article in both groups. To catch missing records before deposit, export the table directly from the analysis, reopen the distributed copy, and compare its row and column counts and identifiers with the source. [Counts by worksheet limit and file format](analysis/result-impact/formats.tsv)

Excel can also read some gene symbols as dates. Our separate automated screen found date-like entries in 779 of the 2,910 articles from 2015–2020 with detected gene lists (26.8%). These entries flag possible conversion and call for a comparison against the original gene symbols. [Gene-list counts by year](data/screen/gene-date-by-year.tsv)

## Reproduce the results

From a checkout of the tagged release, use Python 3.11+ and Node 22.18+. The ordinary verification reads only files in this repository once the three pinned Node packages have been installed.

```sh
npm ci --ignore-scripts
npm run check
```

This verifies the frozen sample, study counts and estimates, file measurements and receipts, and links and inputs for the HTML and PDF editions. These commands rebuild the tables and site and serve it at `http://localhost:8000`:

```sh
python3 scripts/analyze.py
npm run build
python3 -m http.server 8000 --directory docs
```

### Reread the original files

Install the pinned Python packages in a new environment. The binary Excel reader and the C compiler with Expat development headers are required for worksheet remeasurement. Figure-specific programs document any additional dependencies alongside their command.

```sh
python3 -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements.txt
python scripts/freeze_sample.py source-cache/inventory
python scripts/fetch_evidence.py source-cache --index pmc --workbooks --as-of 2026-12-02
python scripts/measure.py source-cache --jobs 2
python scripts/check_extents.py
python scripts/check_legacy_window.py source-cache --jobs 2
python scripts/check_text_window.py source-cache
python scripts/trace_articles.py source-cache
```

The sampling command reconstructs the draw from 11 dated inventory partitions and verifies the digest. The next two commands retrieve and measure 122 files from the 92 articles the primary reader flagged before remeasurement. Those files total approximately 2.36 GB. The retrieval command compares article XML and attachment hashes with the release and saves dated receipts under `source-cache/receipts`.

- Remeasure the 122 primary files directly from the frozen manifest with `python scripts/measure.py source-cache --download`.
- Replay the eight comparisons with `python analysis/result-impact/replay.py source-cache/comparisons --download --check`.
- Compare the corrected and original supplements with `python analysis/corrections/replacements.py source-cache/replacement-files --check`.

To repeat the million-article screen, supply the frozen draw to the screening program. This makes many requests and writes the article, file and worksheet ledgers into the output directory. To run a small slice set `--first 0 --last 100` on the screening command.

```sh
mkdir -p source-cache/inventory
gzip -dc data/provenance/sample.tsv.gz > source-cache/inventory/sample-1000000-20261201.tsv
python scripts/original/sheet_screen.py source-cache/inventory source-cache/screen --threads 4
```

The gene-name date comparison can be recalculated from its frozen file-level counts. These commands reproduce both published gene-date summary tables, including the seeded bootstrap intervals.

```sh
mkdir -p source-cache/gene-date
gzip -dc data/screen/gene-date-articles.tsv.gz > source-cache/gene-date/articles.tsv
gzip -dc data/screen/gene-date-files.tsv.gz > source-cache/gene-date/genes.tsv
python scripts/original/gene_date_analysis.py source-cache/gene-date source-cache/gene-date source-cache/gene-date/genes.tsv
cmp data/screen/gene-date-primary.tsv source-cache/gene-date/gene-date-primary.tsv
cmp data/screen/gene-date-by-year.tsv source-cache/gene-date/gene-date-by-year.tsv
```

A citation count or a link to a correction can change after release. To collect a new snapshot, start with a fresh cache and set `--as-of YYYY-MM-DD` to the date of retrieval. Run `scripts/fetch_evidence.py` with `--index pmc`, then run it separately with `--index citations` and `--index corrections`. Keep the dated snapshots for comparison.

### Rebuild the figures and PDF

```sh
python scripts/figures.py
npm run build
node_modules/.bin/playwright-core install chromium
node site/pdf.mjs
npm run check
```

The PDF build requires Pandoc 3, Tectonic, the pinned headless Chromium, and the Python dependencies in `requirements.txt`. Tectonic downloads missing TeX packages on the first build and reuses its local cache. Matplotlib draws each figure twice from the same frozen tables: SVG for the web and vector PDF with embedded fonts for print. Pandoc and Tectonic typeset the manuscript from the published article in Latin Modern (`docs/paper-typeset.pdf`). The original PDF address (`docs/paper.pdf`) serves a tagged Chromium print edition with the same text and figures. To keep an editable LaTeX copy, pass an output directory to `node site/pdf.mjs`. Run `tectonic paper.tex` inside that directory to rebuild it. The checksum record identifies the inputs and the distributed PDF. A fresh build can have a different binary digest. The desktop and mobile reader journey is documented in [AGENTS.md](AGENTS.md).

## Citation, corrections and reuse

Cite Benjamin Guo (2026), *When published data stop at a spreadsheet limit*, working paper based on audit release v0.3.0. For a correction to an individual case, give the PMC identifier, worksheet, article or file version and the evidence that changes the judgment. The tagged releases preserve the original results for comparison. [Citation details](CITATION.cff) · [Release history](https://github.com/hraness/spreadsheet-limits/releases) · [Open an issue](https://github.com/hraness/spreadsheet-limits/issues)

Hraness’s code uses the [MIT license](LICENSE). Hraness’s manuscript, figures and audit tables use [CC BY 4.0](paper/LICENSE-CC-BY-4.0.txt). Third-party research files remain available from their original sources under their own terms. The bundled fonts carry their own Open Font Licenses in [docs/fonts](docs/fonts).
