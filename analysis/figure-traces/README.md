# Tracing three published figures

[The case table](code-paths.tsv) records the figure, links to specific lines of the authors’ versioned code, the primary files and the inference each comparison supports. The three programs below were written for this audit. They read the public files, verify their SHA-256 digests and emit aggregate counts. [Recorded replay outputs](trace-results.json)

## Ovarian cell-line study, Figure 6D

The first 16,383 of 19,177 features in the Broad Institute’s named 21Q4 release match the deposited gene labels in the same order. All 393,192 values across 24 cell lines agree within 5 × 10⁻⁹. For the five highest and five lowest marker-expressing lines, applying log₂(x + 1) and ranking genes by variance recovers all 500 published profiles from the deposit. All 500 ten-line profiles match uniquely across the full release. Of the corresponding gene labels, 452 agree exactly with the printed labels. With all 19,177 features, the same selection calculation recovers 444. The other 56 originate beyond the spreadsheet boundary. Requiring positive expression in at least five or six lines retains 498 or 489 of the 500 reported profiles on the deposited data and 446 on the full release for either rule. The methods describe a low-expression filter. Its implementation and the iDEP upload are unavailable. These results support a restricted candidate set for this panel. The published cluster-to-pathway evidence is examined in the [pathway and citation replay](../citation-trace/ovarian/README.md). [Study](https://pmc.ncbi.nlm.nih.gov/articles/PMC9107348/), [original DepMap release](https://doi.org/10.6084/m9.figshare.16924132.v1)

Download [Table S5](https://pmc-oa-opendata.s3.amazonaws.com/PMC9107348.1/12032_2022_1665_MOESM6_ESM.xlsx), [Table S6](https://pmc-oa-opendata.s3.amazonaws.com/PMC9107348.1/12032_2022_1665_MOESM7_ESM.csv) and the [21Q4 expression matrix](https://ndownloader.figshare.com/files/31315882). Run with Python 3.11+ and openpyxl.

```sh
python replay_ovarian.py 12032_2022_1665_MOESM6_ESM.xlsx 12032_2022_1665_MOESM7_ESM.csv CCLE_expression.csv
```

## Skin microbiome study, Figure 9

Ten horizontal traversals of the publisher’s vector heatmap give the same 678 horizontal positions. The three labeled blocks represent 214 young, 164 middle-group and 300 older samples. Appendix S8 supplies 213, 164 and 253 unique column identifiers respectively. The older block alone contains 47 more plotted positions than appendix headers. The figure also labels 60 pathways, including the 59 appendix identifiers and pyruvate metabolism (ko00620). The Results text gives 60 and the caption gives 59. The plotted sample coordinates establish the breadth of the figure. The upstream functional-analysis input and the identity of each omitted column remain unresolved. [Study and Figure 9](https://pmc.ncbi.nlm.nih.gov/articles/PMC12277360/#f9)

Download the [publisher PDF](https://pmc-oa-opendata.s3.amazonaws.com/PMC12277360.1/PMC12277360.1.pdf) and [S8 workbook](https://pmc-oa-opendata.s3.amazonaws.com/PMC12277360.1/DataSheet9.xlsx). Run with Python 3.11+, openpyxl and Poppler’s `pdftocairo` and `pdftotext` commands (tested with Poppler 26.08.0).

```sh
python replay_skin.py PMC12277360.1.pdf DataSheet9.xlsx
```

## Reef-fish study, main Figure 1C

The release contains a saved plot object with 6,532,000 posterior prediction rows. Its two covariates, site index and draw index match every one of the 1,048,575 available spreadsheet rows. The two additional sampler-index fields are missing in both files throughout. The final retained site contains 575 of 4,000 draws. The archived model figure has 5,483,425 further row coordinates. None of the retained stochastic response values agrees pointwise with the archived plot under a 10⁻¹² relative or absolute tolerance. The plotting script requests fresh posterior predictions without an explicit seed. The code explicitly builds the plot before exporting its data to CSV. The later workbook conversion and the precise stochastic realization used in publication remain undocumented. [Study and caption](https://pmc.ncbi.nlm.nih.gov/articles/PMC11271586/), [archived code release](https://doi.org/10.5281/zenodo.11528930)

Download the [pinned Figure 1C plot object](https://media.githubusercontent.com/media/Jeneen/ReproductivePotential/ff02e3c1a17045464e82305455e54a4aef3a23ab/output/power_law_linear_fig.rds) and [published figure workbook](https://pmc-oa-opendata.s3.amazonaws.com/PMC11271586.1/41467_2024_50367_MOESM4_ESM.xlsx). Run with Python 3.11+.

```sh
python replay_reef.py power_law_linear_fig.rds 41467_2024_50367_MOESM4_ESM.xlsx
```
