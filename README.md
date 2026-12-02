# When published data stop at a spreadsheet limit

**Hraness Research · Working paper v0.3.0 · 2 December 2026**

A published erratum identifies a skin-microbiome supplement that stopped at row 65,536. The journal replacement contains 85,332 more coefficients than the dated PMC copy. A second comparison shows how an endpoint screen can miss a real loss: the Genographic Project workbook has 23 intact rows after a gap of 4,761 records. [Correction notices and paired files](https://hraness.github.io/spreadsheet-limits/corrections.html)

We measured 493,421 tables in a random sample of one million PubMed Central articles. **89 of 51,669 articles with measurable tables met the file criteria for probable loss** (one per 581). Excluding an insect chemistry workbook that accounts for all 237 reported isomers gives 88. We traced all 89 studies through public source files. One shortened input changed a published feature selection, and 15 other studies used or displayed information beyond the shared table for a named result. [Read the working paper](https://hraness.github.io/spreadsheet-limits/paper.html) · [Download the PDF](https://hraness.github.io/spreadsheet-limits/paper.pdf) · [Article-level evidence](https://hraness.github.io/spreadsheet-limits/result-impact.html)

## Which highly cited papers have incomplete supplementary spreadsheets?

| Source study | OpenAlex citations, 2 Dec 2026 | What an independent reader can verify |
|---|---:|---|
| [Vickovic et al. · High-definition spatial transcriptomics for in situ tissue profiling](https://hraness.github.io/spreadsheet-limits/case-pmc6765407.html) · DOI 10.1038/s41592-019-0548-y | 1,263 | SPARK-X analyzed 103,602 locations. Of these, 57,584 had a label absent from the deposited reference. [Spatial replay](analysis/citation-trace/spatial/README.md) |
| [Razavi et al. · High-intensity sequencing reveals the sources of plasma circulating cell-free DNA variants](https://hraness.github.io/spreadsheet-limits/case-pmc7061455.html) · DOI 10.1038/s41591-019-0652-7 | 893 | All 1,418 plasmaCHORD reference labels match a separate Figure 4 source. Of these, 1,190 are on chromosomes absent from the short Figure 3 sheet. [Plasma replay](analysis/citation-trace/plasma/README.md) |
| [Eren et al. · Minimum entropy decomposition: Unsupervised oligotyping for sensitive partitioning of high-throughput marker gene sequences](https://hraness.github.io/spreadsheet-limits/case-pmc4817710.html) · DOI 10.1038/ismej.2014.195 | 670 | A predecessor count matrix reproduces all five leading genus means in a later plaque study. Substituting the 255-feature sheet changes all five. [Microbiome replay](analysis/citation-trace/oral/README.md) |

The ranking covers all 89 file-screen positives, including the isomer catalogue accounted for on follow-up. Each has a permanent HTML record with its source title, authorship, DOI, dated citation count, file measurements and assessment of the table’s role. The full review frame also includes deliberate fills, continuations, uncertainty and rejected boundaries. [All 89 in citation order](https://hraness.github.io/spreadsheet-limits/most-cited.html) · [Download all 244 reviewed papers](data/inventory.tsv) · [Sitemap](https://hraness.github.io/spreadsheet-limits/sitemap.xml)

## Which findings change?

In the cattle study, the deposited marker catalogues omit 31 of the 36 published milk-fat markers. A companion table reproduces all 58 pairs of raw and adjusted probabilities. In cotton, the short genotype table supplies 75 of the 125 phenotyped plants with a reported genotype. Two companion tables reproduce the full count. In the ovarian-cancer study, restoring missing genes changes which features enter the analysis. [Eight source comparisons](analysis/result-impact/README.md)

The ovarian-cancer example reaches a primary figure. The shorter input reproduces the published clusters. We recovered all 32 published adjusted probabilities for the high-WFDC2 pathway table under 65 compatible inputs. On the full gene matrix, response to estrogen rises from 0.00539 to 0.01966–0.02115. Negative regulation of hydrolase activity also crosses the 0.01 cutoff. All 15 categories actually plotted in Figure 6F retain significance. An insulin-resistance study illustrates a different hazard. The authors’ stored multiple-testing adjustment gives 162 significant associations before control exclusion. Repeating the adjustment on just the surviving probabilities gives 107,516. The published count of 120 sites after control exclusion reproduces from the authors’ results. [Ovarian heatmap and pathways](https://hraness.github.io/spreadsheet-limits/ovarian-trace.html) · [Multiple-testing calculation](analysis/exhibits/README.md)

Alongside the restricted ovarian input and the 15 broader published results, one study supplied a broader upstream resource and one workbook accounted for its entire reported catalogue. For the remaining 71 studies, public evidence left the timing unresolved. We traced downstream reuse for four selected studies. [All 89 assessments](analysis/result-impact/follow-up.tsv) · [Citation search and outcome replays](analysis/citation-trace/README.md)

## Find the evidence behind a number

| Question | Evidence |
|---|---|
| How was the sample selected, and what do the intervals cover? | [Study protocol](review/protocol.md) · [Frozen sample](data/provenance/sample.tsv.gz) · [Estimates](analysis/estimates.tsv) |
| Does the file stop where the spreadsheet reader says it does? | [Source file manifest](data/provenance/files.tsv) · [Remeasured rectangles](data/provenance/remeasurements.tsv) · [Four false boundaries](analysis/reader-errors/README.md) |
| How often did corrections document worksheet loss? | [Four-index search and paired-file checks](analysis/corrections/README.md) |
| Which result used the data? | [Full-cohort follow-up](analysis/result-impact/README.md) · [Three most-cited source studies](analysis/top-cases/top-case-notes.md) · [Figure comparisons](analysis/figure-traces/README.md) · [Citing studies and compatible sources](analysis/citation-trace/README.md) |
| Why was a paper included? | [Reader evidence](data/judgments.tsv) · [Table roles](data/role-review.tsv) · [Data dictionary](data/README.md) · [Human rereading worksheet](review/human-worksheet.tsv) |
| Which published releases informed this project? | [Four scholarly release models](review/models/release-models.md) · [Editorial questions and responses](review/editorial-changes.md) · [Manuscript source](paper/manuscript.md) |

## Which spreadsheet limits are involved?

Seventy-two file-screen positives matched a legacy dimension and 17 a current one. Fourteen reached the current row ceiling and four the current column ceiling, with one paper in both groups. After upgrading a legacy workflow, export the scientific table directly to CSV, TSV or Parquet, reopen the distributed copy and compare its records, dimensions and identifiers with the analysis object. [Counts by boundary and file extension](analysis/result-impact/formats.tsv)

## Reproduce the results

From a checkout of the tagged release, use Python 3.11+ and Node 22.18+. The ordinary verification reads only files in this repository once the three pinned Node packages have been installed.

```sh
npm ci --ignore-scripts
npm run check
```

This checks the million sampled identifiers and versions, denominators, reader decisions, article-level projections, file receipts, cross-links, PDF inputs and deterministic site output. To rebuild the tables and site locally:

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

The first command after installation reconstructs the frozen draw from 11 dated inventory partitions and checks its uncompressed digest. The next two retrieve and measure the matched files of all 92 papers flagged by the primary file reader. Source downloads total approximately 2.36 GB for those 122 files alone. The retrieval command compares the retrieved XML and attachment hashes with the release and writes its own receipts to the dated directory under `source-cache/receipts`. To remeasure the 122 primary files directly from the frozen manifest, use `python scripts/measure.py source-cache --download`. The manifest separately identifies boundary files for the comparison articles. To replay the eight cohort comparisons, run `python analysis/result-impact/replay.py source-cache/comparisons --download --check`. The correction comparisons use `python analysis/corrections/replacements.py source-cache/replacement-files --check`. Their scripts work from versioned files and publish aggregate output.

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

A citation count or a correction relation can change after release. To collect a new snapshot use a fresh cache, set the actual retrieval date with `--as-of YYYY-MM-DD` and run `scripts/fetch_evidence.py` separately with `--index citations` and `--index corrections` after its PMC pass. Keep dated versions when comparing snapshots.

### Rebuild the figures and PDF

```sh
python scripts/figures.py
npm run build
node_modules/.bin/playwright-core install chromium
node site/pdf.mjs
npm run check
```

Matplotlib generates four standalone SVG figures. The PDF is printed from the same paper as the HTML edition. Its checksum record ties the published PDF to the rendered page, fonts and figures. Browser-generated PDFs contain creation metadata and can have a different binary digest on a fresh build. The desktop and mobile reader journey is documented in [AGENTS.md](AGENTS.md).

## Citation, corrections and reuse

Cite Hraness (2026), *When published data stop at a spreadsheet limit*, working paper v0.3.0. For a case-level correction, identify the PMC identifier, worksheet, article or file version, and the evidence that changes the judgment. Versioned releases preserve the original result for comparison. [Cite this release](CITATION.cff) · [Release history](https://github.com/hraness/spreadsheet-limits/releases) · [Open an issue](https://github.com/hraness/spreadsheet-limits/issues)

Hraness’s code uses the [MIT license](LICENSE). Hraness’s manuscript, figures and audit tables use [CC BY 4.0](paper/LICENSE-CC-BY-4.0.txt). Third-party research files remain available from their original sources under their own terms. The bundled fonts carry their own Open Font Licenses in [docs/fonts](docs/fonts).
