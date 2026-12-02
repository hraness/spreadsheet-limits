# When published data stop at a spreadsheet limit

**Hraness Research · Working paper v0.1.0 · 2 December 2026**

We audited the supplementary tables of a random sample of one million PubMed Central articles. Of 51,669 articles with measurable tables, 244 had files retained for review. The first reader flagged 92 articles. Four worksheets in three of those articles contained scientific records beyond the dimension declared in the file. After independent boundary verification, **89 articles** had a probable loss and both original readers agreed in **79**. Each case has a public source, a dated version, and an explanation of the decision. [Read the paper](https://hraness.github.io/spreadsheet-limits/paper.html) · [Download the PDF](https://hraness.github.io/spreadsheet-limits/paper.pdf) · [Explore the inventory](https://hraness.github.io/spreadsheet-limits/cases.html)

A short public file can tell different stories about the research behind it. One ovarian-cancer heatmap reproduces all 500 published feature profiles when selection starts from a 16,383-gene prefix. Extending the same procedure to the full 19,177-gene release replaces 56. In a childhood insulin-resistance study, the shared CSV contains 1,048,575 records, yet the public code and stored adjusted probabilities support a calculation over 7,284,429 tests. The stored results reproduce the paper’s reported count of 120 sites. [Heatmap replay](analysis/figure-traces/README.md) · [Multiple-testing replay](analysis/exhibits/README.md)

## Find a paper or check a claim

| To examine | Start here |
|---|---|
| A specific paper, the evidence for loss and alternative readings | [Search all 244 articles](https://hraness.github.io/spreadsheet-limits/cases.html) · [Download TSV](data/inventory.tsv) |
| How an affected table was used and why a case ranks where it does | [Role judgments](data/role-review.tsv) · [Analysis-stage evidence](data/stage-review.tsv) · [Field definitions](data/README.md) |
| What the two archive projections mean | [Sampling and classification protocol](review/protocol.md) · [Estimates and intervals](analysis/estimates.tsv) |
| Cases with reusable calculation or figure checks | [Five sampled studies and two published corrections](analysis/exhibits/README.md) · [Three most-cited first-reader cases](analysis/top-cases/top-case-notes.md) · [Three figure replays](analysis/figure-traces/README.md) · [Three false positives in the original audit](analysis/reader-errors/README.md) |
| The file bytes, an alternative judgment or a correction | [Versioned file manifest](data/provenance/files.tsv) · [Reader evidence](data/judgments.tsv) · [Blank human rereading worksheet](review/human-worksheet.tsv) · [Article anchors](data/provenance/article-traces.tsv) · [Correction lookups](data/provenance/crossref.tsv) |
| The paper, design precedents and revisions | [Manuscript source](paper/manuscript.md) · [Four publication models](review/models/release-models.md) · [Editorial response](review/editorial-changes.md) |

The inventory also retains deliberate fills, file continuations, unresolved cases and disagreements. The history retains all 106 papers flagged by at least one reader, including overturned cases. All 106 have an individual rationale for the role of the table. Follow-up priority uses evidence that an analysis used restricted input, the table’s role and dated OpenAlex citations. The website also sorts by citations alone. The paper reports the study’s coverage and uncertainty. Its findings concern this archive snapshot and the file types the screen could measure.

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

The first command after installation reconstructs the frozen draw from 11 dated inventory partitions and checks its uncompressed digest. The next two retrieve and measure the matched files of all 92 original first-reader cases. Source downloads total approximately 2.36 GB for those 122 files alone. The retrieval command compares the retrieved XML and attachment hashes with the release and writes its own receipts to the dated directory under `source-cache/receipts`. To remeasure the 122 primary files directly from the frozen manifest, use `python scripts/measure.py source-cache --download`. The manifest separately identifies boundary files for the comparison articles. To replay a single selected analysis, start with its case guide in the table above. Their scripts work from versioned files and publish aggregate output.

To rerun the original million-article screening step, use the same sampled identifier file and the archived screen. This makes many requests and writes the article, file and worksheet ledgers into the output directory. To run a small slice set `--first 0 --last 100` on the screening command.

```sh
mkdir -p source-cache/inventory
gzip -dc data/provenance/sample.tsv.gz > source-cache/inventory/sample-1000000-20261201.tsv
python scripts/original/sheet_screen.py source-cache/inventory source-cache/screen --threads 4
```

The separate gene-name date comparison can be recalculated from its frozen file-level counts. These commands reproduce both published gene-date summary tables, including the seeded bootstrap intervals.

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

Matplotlib generates the three standalone SVG figures. The PDF is printed from the same paper as the HTML edition. Its checksum record ties the published PDF to the rendered page, fonts and figures. Browser-generated PDFs contain creation metadata and can have a different binary digest on a fresh build. The desktop and mobile reader journey is documented in [AGENTS.md](AGENTS.md).

## Citation, corrections and reuse

Cite Hraness (2026), *When published data stop at a spreadsheet limit*, working paper v0.1.0. For a case-level correction, identify the PMC identifier, worksheet, article or file version, and the evidence that changes the judgment. Versioned releases preserve the original result for comparison. [Cite this release](CITATION.cff) · [Release history](https://github.com/hraness/spreadsheet-limits/releases) · [Open an issue](https://github.com/hraness/spreadsheet-limits/issues)

Hraness’s code uses the [MIT license](LICENSE). Hraness’s manuscript, figures and audit tables use [CC BY 4.0](paper/LICENSE-CC-BY-4.0.txt). Third-party research files remain available from their original sources under their own terms. The bundled fonts carry their own Open Font Licenses in [docs/fonts](docs/fonts).
