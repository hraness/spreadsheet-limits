# Which ovarian-cancer pathway results can be traced to the heatmap?

James et al. report a heatmap of the 500 most variable expression profiles in ten ovarian-cancer cell lines. Their supplemental legend identifies Table S5 as the iDEP input and S6 as its downloaded cluster output. The dated DepMap release contains 19,177 genes. S5 ends after the first 16,383. All 393,192 shared measurements across 24 lines agree within numerical tolerance. [Study and supplement legend](https://pmc.ncbi.nlm.nih.gov/articles/PMC9107348/) · [DepMap Public 21Q4](https://doi.org/10.6084/m9.figshare.16924132.v1)

## Feature selection

Selecting the 500 highest-variance profiles from the deposited prefix recovers every published expression profile. Forty-eight displayed symbols differ from the upstream names at their matched profiles. Stable identifiers and numerically unique profiles let us follow the selection independently of those names. Using the two published centroids as starting values for k-means returns cluster A (288) and cluster B (212), with all 500 assignments recovered. On the full matrix, the same variance rule selects 444 published profiles and 56 replacements. Two of the 444 shared profiles change clusters in the fitted comparison; the full cluster sizes happen to remain 288 and 212. Requiring expression in at least five or six lines retains 446 published profiles on the full matrix. Both groups of five cell lines and the ranking rule are held fixed within each comparison. The centroids condition the comparison on the published solution, and the upload and software session are unavailable. [Feature replay](../../figure-traces/README.md) · [Cluster and membership replay](replay_pathways.py) · [Counts by filter and term](results.json)

## The two enrichment tables

The low-WFDC2 output in S7 names 120 distinct genes across 84 Gene Ontology terms. Under the Ensembl-to-symbol mapping named in Methods, 91 are traceable to cluster B in S6. The remaining 29 are absent from both published clusters. Sixty-four of the 84 terms name at least one of those genes. All 16 reported hits for extracellular matrix organization are in S6. Eleven of 13 tissue-remodeling hits are. S8, the high-WFDC2 output, provides a control: all 116 distinct supporting genes across 32 terms can be traced to cluster A. Substituting the broad matrix changes which supporting genes are selected, but matching a gene to a pathway does not reproduce that pathway’s adjusted significance.

All 116 printed raw probabilities can be recalculated from their printed counts using the upper tail of the hypergeometric distribution. Recovering a probability from its counts checks the arithmetic. Reproducing the biological result additionally requires the input genes, annotation release, tested term family and multiple-testing rule. The 29 unexplained hits were present in the short expression input itself, with variance ranks 512–642. They remain absent from the published clusters under historical Ensembl, Entrez and alias controls. The public materials leave the exact low-WFDC2 enrichment input unresolved.

## Two supplementary decisions cross the study’s threshold

The paper’s tumor tables and its cell-line tables point to different annotation releases. All 169 tumor-term backgrounds match org.Hs.eg.db 3.11.4, the release named in Methods. All 116 cell-line term backgrounds match 3.14.0. For the high-WFDC2 list, the first token of each S6 symbol yields one more annotated gene than the paper's denominator of 257. We tested each of the 142 one-gene omissions preserving the named pathway hits. Sixty-five reproduce all 32 published raw and adjusted probabilities. The omitted gene remains unidentified. The full-matrix comparison carries all 65 compatible omissions through three expression filters. The same model initialization and symbol convention are used on both sides. These are alternative input assumptions within one case.

| Reported S8 term | Reported supporting genes → full | Published adjusted P | Full-matrix adjusted P |
|---|---:|---:|---:|
| Response to estrogen (GO:0043627) | 7 → 6 | 0.00539 | 0.01966–0.02115 |
| Negative regulation of hydrolase activity (GO:0051346) | 16 → 15 | 0.00539 | 0.01167–0.01258 |

Both terms cross the stated 0.01 Benjamini–Hochberg threshold throughout these reconstructions. All 15 terms displayed in Figure 6F remain below 0.00190. Neither changed term is plotted. Recalculation covers the tested GO family and its adjusted probabilities. Semantic simplification, Storey q values and the provenance of the exact unpublished list remain unresolved. [Annotation versions and checksums](annotation-sources.tsv) · [Results by term and filter](annotation-results.json) · [Replay](annotation_replay.py)

## What later authors cited

We inspected the full texts of all 12 indexed records that cite James et al. The preprint and journal article of Ariotta et al. describe the same work. None identifies Figure 6D–F, the 500-gene selection or its supplements as a data input or cites a conclusion uniquely attributable to those panels. Two discuss extracellular-matrix biology also present in the tumor analyses. The Ottawa thesis cites James et al. for SLPI and survival and documents a separate DepMap retrieval for its cell-line plots. The table records each reference in context and resolves two printed citation ranges manually. [All 12 citing records, passage locators and full-text digests](citing-studies.tsv)

## Reproduce the comparisons

Install openpyxl 3.1.5, NumPy 2.3.5, SciPy 1.16.3 and xlrd 2.0.1. From this directory, save the three [source files](sources.tsv) named S5.xlsx, S6.csv and CCLE_expression.csv under `inputs/` using the local names shown in the manifest. The helper downloads the remaining supplements and four historical Bioconductor databases, verifies their hashes and extracts the SQLite databases into the same directory. The [annotation source manifest](annotation-sources.tsv) identifies the archive member and the digest of each database.

```sh
python fetch_annotations.py inputs
python replay_pathways.py inputs/S5.xlsx inputs/S6.csv inputs/CCLE_expression.csv inputs/S7.csv inputs/S8.csv inputs/DB3.11.4.sqlite > reproduced.json
python -c 'import json; assert json.load(open("reproduced.json")) == json.load(open("results.json"))'
python annotation_replay.py inputs/S5.xlsx inputs/S6.csv inputs/CCLE_expression.csv inputs/S7.csv inputs/S8.csv inputs/TCGA-S3.xls inputs/TCGA-S4.xls inputs/DB3.11.4.sqlite inputs/DB3.13.0.sqlite inputs/DB3.14.0.sqlite inputs/DB3.15.0.sqlite > annotation-check.json
```

The [archived annotation calculations](annotation-results.json) report all 32 supplementary terms across all three filtering rules and identify the 15 displayed terms. Different BLAS or SciPy builds can differ at floating-point precision. The workflow compares adjusted probabilities within 1e-10. [Hosted calculation](https://github.com/hraness/spreadsheet-limits/actions/runs/46963593461)
