# When published data stop at a spreadsheet limit

*An audit of supplementary tables in a random sample of one million PubMed Central articles*

**Hraness · Working paper v0.1.0 · 2 December 2026**

## Abstract

**Objective.** Estimate how often a published supplementary table shows evidence of missing records at a spreadsheet boundary, and determine what the public record can establish about the analysis that preceded publication.

**Design.** We sampled 1,000,000 distinct articles from a dated inventory of 9,389,374 PMC records. The original screen measured 493,421 worksheets and text tables from 51,669 articles. Readers inspected candidate files for an interrupted series, a mismatch with an internal count, a continuation or an intentional fill. The unit for prevalence was the article. For this release we regenerated the sample, retrieved the source documents for all 244 adjudicated articles, and compared selected public inputs and outputs with particular results.

**Results.** An independent parser found data beyond row 65,536 in three of 92 originally positive articles. After these exclusions, 89 articles had evidence of probable loss at a verified boundary (0.172% of 51,669 with a measured table). Both original readers called probable loss for the same article and boundary type in 79 (0.153%). The projections are 836 inventory articles (95% sampling interval 680–1,017) and 742 (596–914). In one study the shared CSV contains 1,048,575 data records. Its stored adjusted probabilities and the authors’ code corroborate an adjustment across 7,284,429 tests. We reproduced the reported count of 120 sites. In a different paper, the 500 expression profiles in a published heatmap match the selection from a short table. Using the same selection rule on the larger upstream matrix replaces 56 of them. In another study a dated PMC copy still contains a shorter dataset than the journal’s corrected supplement.

**Interpretation.** The public files establish a loss of information for reuse in particular cases. Determining what entered an original analysis requires evidence about that calculation. We identified examples of broader inputs or outputs and cases where the analysis input remains unknown. The sample does not establish the prevalence of changed scientific conclusions.

## Introduction

A reader downloading a table of 65,536 rows may have received every observation the authors intended to share. Alternatively, the file may end partway through a patient, a chromosome, or a series of statistical tests. Its length alone cannot distinguish those possibilities. The distinction matters to anyone rebuilding a figure or combining results across studies.

Excel 5 and 95 worksheets allowed 16,384 rows. Excel 97–2003 worksheets allowed 65,536 rows and 256 columns. The format introduced with Excel 2007 allows 1,048,576 rows and 16,384 columns. Opening or exporting a larger table through a worksheet can discard values beyond its edge. A later conversion to CSV or a newer workbook can preserve the shortened table. Text formats have no corresponding worksheet limit. [Microsoft KB 179824](https://ftp.zx.net.nz/pub/archive/ftp.microsoft.com/MISC/KB/en-us/179/824.HTM) · [Legacy format compatibility](https://support.microsoft.com/en-us/excel/worksheet-compatibility-issues) · [Current specifications](https://support.microsoft.com/en-us/excel/excel-specifications-and-limits)

In England in 2020, records for 15,841 positive COVID-19 cases reached contact tracing late. Fetzer and Graeber describe an XLS transfer exceeding its **65,536-row** capacity. In scientific publishing, Farshidfar and colleagues and Leung and colleagues issued corrections that explicitly describe short supplementary files. These precedents establish a mechanism and individual instances. Our two searches of PMC retrieved no earlier archive-wide prevalence survey under the specified terms. The search strings, results and independent Europe PMC search are available for inspection. [England study](https://doi.org/10.1073/pnas.2100814118) · [Melanoma correction](https://doi.org/10.1038/s41467-022-30446-w) · [Microbiome erratum](https://doi.org/10.1038/srep21355) · [Search record](../data/provenance/literature-search.tsv)

## Methods

### Sampling and file eligibility

We used the 30 November 2026 metadata inventory of the open PMC bucket on AWS. It includes open-access articles and author manuscripts. For each PMC identifier the screen retained its highest listed version, ordered the distinct identifiers and sampled without replacement using seed 20261201. The source design increased the sample from 150,000 to one million after a timing check and before inspecting row counts. The versioned inventory partitions and regenerated million-record draw match the original checksums. [Inventory](../data/provenance/inventory.json) · [Frozen sample](../data/provenance/sample.tsv.gz)

| Sampling or screening step | Count | Unit |
|---|---:|---|
| Distinct records in the source inventory | 9,389,374 | Articles |
| Selected at random | 1,000,000 | Articles |
| Metadata obtained in the original screen | 999,994 | Articles |
| Listed an eligible XLS, XLSX, CSV, TSV or TXT file | 51,948 | Articles |
| Had at least one measurable table | 51,669 | Articles |
| Measured across those articles | 493,421 | Worksheets and text files |
| Retained for file-based adjudication across the limit checks | 244 | Distinct articles |
| First reader originally classified at least one loss as probable | 92 | Distinct articles |
| Probable losses after independent boundary verification | 89 | Distinct articles |

The original screen measured 35,526 XLS sheets, 445,264 XLSX sheets and 12,631 text files. It skipped 31 files above its 300 MB download limit and could not read 1,114 Excel files. The extension rule excluded tables inside compressed archives, PDFs and repository-only data. These were practical restrictions on downloading and parsing a million-article sample. Six articles lacked metadata and 279 that listed a table yielded no measurable table. Some articles with a measurable table also had an unreadable file. [Screen denominators](../data/screen/sheet-limit-denominators.tsv)

### What counted as a probable loss

The original screen read stored dimensions first. It remeasured candidate worksheets because formatting an empty cell can enlarge the stored rectangle. Text files were screened by physical line count. Readers examined the last populated cells, ordering, matching identifiers and neighboring sheets or files, including hidden sheets where present. At the modern limits a mechanical filter removed 34 sparse-edge table candidates before judgment, and two recorded row boundaries disappeared on remeasurement. Exact boundary counts and the number retained for judgment can therefore differ. [Measurement records](../data/screen/modern-limit-measured.tsv)

A **probable loss** required affirmative file evidence, such as the last observation lying inside a repeated group, a list that runs out inside its sorting order, or an internal total larger than the listed records. A **continuation** required a matching later sheet or file. A **deliberate fill** had a repeated label, formula or value carried to the edge. **Undetermined** meant the file did not distinguish a cut from alternatives. For example, an instrument can be configured to record exactly 65,536 successive measurements. Its complete spectrum under one heading occupies 65,537 rows.

For the main 65,536-row check the rules were developed on 32 articles and frozen before the other 36 were examined. Four additional kinds of evidence were introduced while reading the original 256-column XLS cases. The old 16,384-row lead was noticed during exploration. We retain those histories because a rule discovered in the data can fit those data particularly well. The public ledger preserves individual observations, differing readings and the rule used to take the strongest class per article and limit. [Judgment ledger](../data/judgments.tsv) · [Protocol](../review/protocol.md)

### Independent checks and uncertainty

The original first and second readers were separate Claude sessions. All 92 first-reader cases received a second reading. At the modern limits the second reader examined every one of the 17 first-reader losses and 17 of the other 71 articles. Seven legacy-column articles had been described in material available to that second reader. We use the intersection of the two readings as a sensitivity analysis.

For this release an OpenAI Codex reader evaluated the complete 19-article 16,384-row stratum using the saved table views. Two initial packets exposed an automated verdict. The remaining 17 were read with that field masked. The reader had no article texts or previous final reader judgments. This comparison cannot establish human inter-rater reliability. [Frozen verdicts](../review/independent-read.tsv) · [Review conditions](../review/independent-method.txt)

An archive projection multiplies a unique article count by 9,389,374 / 1,000,000. We inverted the two-sided hypergeometric tails to obtain a 95% interval for sampling without replacement. The interval conditions on the file eligibility rules and on the assigned labels. It omits classification and coverage error. The earlier draft used exact Poisson count intervals and obtained 696–1,059 for 92 articles and 596–935 for 80. For the original 92 and 80 cases the finite-population estimates are 864 (706–1,048) and 751 (604–924). After correcting the three erroneous file boundaries, the estimates use 89 and 79. Each is a different classification rule with its own sampling interval. [Original estimates](../analysis/original-estimates.tsv) [Calculation and analysis code](../scripts/analyze.py) · [Numerical results](../analysis/estimates.tsv)

## Results

### A boundary is a useful place to look

**Figure 1.** Each bar counts tables having their last value at the row printed below it. The detail panel enlarges the rows around 65,536. The independent parse found 113 tables at that row. In the 100 lengths below and 100 above there are 130 tables altogether, or 0.65 per length. The 46 at 65,537 and 41 at 65,538 illustrate why a fixed-length recording with headings can mimic a boundary signal. [Figure data](../analysis/pileup.tsv)

![Full and enlarged distributions of last populated row near 65,536. The boundary has 113 tables.](figures/boundary.svg)

**Table 1. Frequency of particular table dimensions.** The numerator is a count of tables. The comparator is the mean count at one neighboring size. For example, 113 divided by 0.65 gives about 174. For the two legacy XLS rows, the original screen read the stored dimensions, which can include formatting-only cells. The other worksheet rows use remeasured populated extents. For the legacy row window we exclude trailing text lines containing only empty fields. The modern text-file screen counts physical lines.

| Size and measurement | At boundary | Mean nearby | Comparison sizes |
|---|---:|---:|---|
| Row 65,536, across measured formats | 113 | 0.65 | 100 below and 100 above |
| Column 256, XLS recorded extent | 117 | 1.50 | 100 below |
| Row 16,384, XLS recorded extent | 26 | 0.04 | 200 below |
| Row 16,384, XLSX | 6 | 0.92 | 200 below |
| Row 1,048,576, XLSX or physical text lines | 82 | 0.19 | 100 below |
| Column 16,384, XLSX | 64 | 0.46 | 100 below |

The 82 modern row-boundary tables comprise 77 XLSX worksheets and five CSV files. All 64 modern column-boundary tables are XLSX sheets. The original parser counted 118 tables at row 65,536. Reading the full worksheet XML reduced this to 113, of which 84 were XLS and 29 were XLSX. Five sheets extended farther, including one originally judged undetermined. A separate CSV containing 65,536 physical lines had only 98 populated records. The newer workbook can accommodate another 983,040 rows. The repeated legacy boundary is consistent with an earlier constrained step. The final file cannot identify the application or the person responsible. [Independent window measurements](../data/provenance/legacy-window.tsv) · [Text-file checks](../data/provenance/legacy-text.tsv) · [Legacy column measurements](../data/screen/column-limit-summary.txt) · [Modern limit measurements](../data/screen/modern-limit-summary.txt)

### How many papers had a probable loss?

Of 248 article–limit judgments, the first reader called 93 probable loss, 84 undetermined, 60 deliberate fill and 11 continued elsewhere. Four articles were reviewed in two limit groups, leaving 244 distinct articles. One article had probable losses in two groups, leaving 92 distinct first-reader cases. We tested those judgments against parsed source cells. Four worksheets in three papers continued well beyond the declared limit. Excluding those three original positives leaves **89 of 244** reviewed papers (36.5%) and **89 of 51,669** with measurable tables (0.172%, about one in 581). Both original readers agreed on 79 verified-boundary cases (about one in 654). The frozen judgments and their superseding evidence are both visible. [Reader-error exhibits](../analysis/reader-errors/README.md)

**Table 2. Articles with a probable loss in the million-article sample and the projection for the 9,389,374-article inventory.** “Reviewed” counts the original adjudication frame. Both positive columns require that the proposed boundary survives the independent parse. Parentheses give 95% sampling intervals. Single-limit rows overlap. The last line counts each article once.

| Format limit | Reviewed | First reader | Projected articles | Both readers | Projected articles |
|---|---:|---:|---:|---:|---:|
| 65,536 rows, legacy | 68 | 34 | 319 (226–439) | 28 | 263 (180–373) |
| 256 columns, legacy | 73 | 28 | 263 (180–373) | 27 | 254 (172–362) |
| 16,384 rows, earlier legacy format | 19 | 11 | 103 (54–180) | 10 | 94 (48–168) |
| 1,048,576 rows or 16,384 columns, current format | 88 | 17 | 160 (97–250) | 15 | 141 (82–227) |
| **Any tested limit** | **244** | **89** | **836 (680–1,017)** | **79** | **742 (596–914)** |

**Figure 2.** Circles show archive projections using first-reader cases with independently verified boundaries. Squares use only cases both original readers identified at the same limit. The horizontal lines show sampling uncertainty. Both points on the bottom line extrapolate from the same one million articles. [Figure data](../analysis/estimates.tsv)

![Estimated number of archive articles for each limit with two reader rules and 95% intervals.](figures/projection.svg)

The first reader classified 92 of 244 articles as probable losses. The second reader classified 92 of 190 reviewed articles that way; 54 were unread. The readers had 80 cases in common and identified 104 between them. The additional Codex reading called 12 of 19 probable. It agreed with the first reader on 12 of 19 four-class decisions and on 10 of the 17 fully masked decisions. It added two articles to the union of the original readings. The full inventory makes all 106 reader-identified leads findable including the subsequently overturned cases. The default site view uses the corrected classification. Nine undetermined article–check records in the article-text follow-up had a larger stated count and one a larger derived count. A difference in scope merits investigation. We did not promote these on the strength of the text alone. [Inventory](../data/inventory.tsv) · [Article-count follow-up](../data/article-counts.tsv)

### What became unavailable to a reader?

The record unit matters more than the worksheet coordinate. A heading is a row. An annotation column can precede hundreds of sample columns. The comparison must count the same type of record in both sources.

**Table 3. Four examples with commensurate units.** In each row the middle column describes what a reader can retrieve. The final column names the evidence for comparison and the inference it permits. The article identifier links to the primary record.

| Article and table | What survives | Comparison and interpretation |
|---|---|---|
| [Apple linkage maps, File S3](https://pmc.ncbi.nlm.nih.gov/articles/PMC5120355/) | On each of 17 map sheets, 254 maternal offspring columns from six families follow the identifier columns. | The file legend describes 1,586 offspring from 21 families. Companion File S2 reproduces 19 of 21 published family marker totals, including 13 for families absent from S3. The evidence reaches Table 2b. |
| [School survey, student workbook](https://pmc.ncbi.nlm.nih.gov/articles/PMC12574892/) | 16,383 student records from three country/economy codes, after one heading. | The article reports 22,501 Spanish students. Spain has no record in this file. The paper’s descriptive population extends beyond it. The mediation model’s execution input remains unknown. |
| [Clinical expression assay, Figure 2a](https://pmc.ncbi.nlm.nih.gov/articles/PMC12170858/) | 16,381 distinct genes on a sheet ending at column 16,384. | Four companion sheets list 20,060 distinct genes. The 3,679 additional names sort after the last one in the affected sheet. Their paired Figure 2a measurements cannot be recovered from names alone. |
| [Genome-wide guide screen, Dataset 2](https://pmc.ncbi.nlm.nih.gov/articles/PMC12209463/) | 65,535 guide-level records after the header. The list stops after the last guide for TMEM143. | The paper describes 75,942 guides, a difference of 10,407 if both lists cover the same library. The second reader left this case undetermined. The paper’s library count does not identify the input to its statistical test. |

The evidence for loss varies across those examples. The apple workbook supplies a family count internally. The guide case depends more strongly on an interpretation of the reported library scope. We have included the individual file-only decisions so that a reader can disagree with a case without changing another by implication.

### Did the analysis use more data than the archived file contains?

For every first-reader case we retrieved the dated article XML, looked for links to the boundary file, and recorded the table’s role and any reported larger total. At four checks with article-text follow-up, 35 of 79 supported **article–check records** had a larger reported count (37 of 82 before endpoint verification). Some comparisons remain ambiguous. For example, the number of sites assayed cannot be compared directly to the number of regions listed. We assessed centrality from the paper and table description and investigated execution paths in selected cases. Among the 89 supported cases, one had evidence that a named analysis used restricted input, eight had evidence for a broader named analysis or plotted output, and one had a broader upstream source alone. The original analysis input remained unresolved in 79. The intensive follow-ups favored traceable claims and the three most-cited first-reader cases. It cannot supply a rate of analysis-stage loss. [Article locators](../data/provenance/article-traces.tsv) · [Role judgments](../data/role-review.tsv)

**Reproducing a reported result.** In a childhood insulin-resistance study, 809,381 sites were tested in nine contrasts. The public R script pools the results and applies the Benjamini–Hochberg procedure before writing them. The archived CSV has a header and 1,048,575 retained records, almost all ordered by raw probability. At raw-probability ranks 10 and 100, the stored adjusted values imply a test-family lower bound of about 7,284,429, consistent with 809,381 × 9. Applying the authors’ control exclusion to the stored results recovers the published **120 distinct sites**. Reapplying the adjustment to the 1,048,568 valid retained probabilities would instead put 107,516 associations below 0.05, compared with 162 under the stored adjustment. The units in this comparison are associations before the control exclusion. This calculation demonstrates a danger for a hypothetical reuser. It also shows that the authors used a broader family of tests for the published adjustment. [Study](https://doi.org/10.1186/s12933-026-03101-7) · [Pinned code](https://github.com/AlvaroTorresMartos/EWAS_IR/blob/b307df086f3c2bae7f9854a2661b9efa234ab60f/scripts/1_DNA_methylation_analysis_IR/7_global_FDR.R#L126-L135) · [Replay and source hashes](../analysis/exhibits/README.md)

**Evidence for a restricted analysis.** In an ovarian-cancer study, Table S5 contains the first 16,383 genes, in order, from the authors’ specified DepMap 21Q4 release of 19,177 genes. The heatmap in Figure 6D uses the 500 genes with greatest variance across ten cell lines. Ranking by variance without an additional expression filter selects all 500 published profiles within the prefix. Applying the same rule to the full release selects 444 of those 500 and 56 genes beyond the boundary. Applying two plausible low-expression filters instead recovers 498 or 489 of the reported 500 from the prefix and 446 from the full matrix, with 54 selections beyond the prefix. The original filtering implementation is unavailable. All 500 published ten-line profiles are unique in the full release. The printed gene names agree exactly in 452 cases; we used the profiles for matching. These comparisons support a restriction at or before feature selection for **this figure**. We could not establish what software imposed it or an effect on the paper’s clinical conclusions. The original second reader and the additional cross-model reader both left the file-only case undetermined. The upstream matrix supplies evidence neither had. [Study and Figure 6D](https://pmc.ncbi.nlm.nih.gov/articles/PMC9107348/) · [DepMap release](https://doi.org/10.6084/m9.figshare.16924132.v1) · [Reproduction and code paths](../analysis/figure-traces/README.md)

**The three most-cited first-reader cases.** In a spatial transcriptomics study (1,263 OpenAlex citations), a published notebook uses a 63-cell-type reference. The archived reference sheet lacks 25 types entirely, yet the published assignment table assigns 16,632 observations to those types. In a cell-free DNA study (893 citations), the caption calls the displayed sites representative. The plotting code, however, exports the same object used for panels 3c–d. Five of 12 group means recomputed from the deposited sheet differ from the figure by more than the ten-pixel tolerance used for the digitization check. The evidence identifies a shorter public table for that diagnostic panel. In an oral microbiome study (670 citations), an earlier public deposit reconstructs site-grouped profiles for a matrix missing 130 of 385 feature columns. All 1,332 retained sample profiles and all 385 feature totals reconcile at the aggregate level, including the 95,961 reads in the omitted columns. Without the original uncapped workbook, the missing sample-by-feature cells cannot be individually verified. A separate attempt to reproduce the paper’s Figure 5 failed on an intact control, so the input to that figure remains unresolved. [Three case reports, figure comparison and source files](../analysis/top-cases/top-case-notes.md)

**Comparing a displayed result with its source-data file.** A skin-microbiome heatmap includes 300 sample positions in its older group, 47 more than the corresponding appendix. The figure labels 60 pathways, one more than the appendix and caption. In a reef-fish study, the authors' saved Figure 1C object has 6,532,000 prediction rows. All 1,048,575 available workbook rows match that object's scenario coordinates and draw indices. The simulated values differ, consistent with the script generating fresh draws. The code creates the plot before exporting its data. These checks identify broader plotted outputs while leaving the exact workbook conversion unresolved. [Skin Figure 9](https://pmc.ncbi.nlm.nih.gov/articles/PMC12277360/#f9) · [Reef-fish Figure 1](https://pmc.ncbi.nlm.nih.gov/articles/PMC11271586/) · [Figure replays](../analysis/figure-traces/README.md)

**A larger source can still leave the analyzed sample unknown.** A diet trial’s abundance table contains 255 sample columns from four of nine visits. An independent archive contains all nine visit labels for 65 of the 69 participants represented in the workbook. We matched 253 of the 255 visible participant–visit labels. This establishes that more specimens were available. It leaves open which specimens contributed to any particular model and whether the two unmatched labels reflect different identifiers. [Trial](https://pmc.ncbi.nlm.nih.gov/articles/PMC6445088/) · [Aggregate checks](../analysis/exhibits/exhibit-results.json)

**Publication history supplies a different kind of evidence.** A 2016 erratum reports that the journal replaced Supplementary Dataset 6. The frozen PMC XLS contains 327,668 numeric coefficients. The publisher’s replacement XLSX contains 413,000. Four sheets grew and one shrank. The net increase is 85,332. The original paper describes more than 400,000 relationships. A reader can therefore encounter a short copy even after correction. For a second published correction, our count in the replacement melanoma workbook reproduced the stated 122,339 occupied rows including its heading. We treat both as external controls. Neither enters the sample numerator. [Microbiome erratum](https://doi.org/10.1038/srep21355) · [Melanoma correction](https://doi.org/10.1038/s41467-022-30446-w) · [Versioned source files](../analysis/exhibits/exhibit-sources.json)

### Publication period and the gene-name comparison

**Figure 3.** The denominator is articles with a measured table and a publication year in the archive citation. The four periods contain 16/3,205, 18/7,540, 17/15,525 and 33/24,186 probable losses. The plotted denominators omit 380 measured articles dated 2000–2008 and 833 with no parsed year. Five probable-loss author manuscripts had no year in their original citation and were excluded symmetrically from this comparison. For all 89 supported cases, separate DOI metadata places 34 in 2023–2026. The 2026 inventory ends on 30 November. [Figure data](../analysis/periods.tsv)

![Probable losses per thousand articles with measured tables, by publication period.](figures/periods.svg)

The rate was highest in 2009–2014 at 4.99 per thousand, compared with 1.10 in 2019–2022 and 1.36 in 2023–2026. In the last period 20 cases involved a legacy size and 13 a current size. These modest counts establish persistence. They give limited precision for a change in trend.

Gene-name conversion is a separate spreadsheet error. It changes a value such as a gene symbol into a date while leaving the row in place. Ziemann and colleagues reported 19.6% of papers with Excel gene lists in selected journals in 2005–2015. Abeysooriya and colleagues used a larger genomics-literature search, improved detection and manual verification and reported 30.9% for 2014–2020. Our random PMC sample and gene-column detector differ from both. Our corresponding descriptive results were 19.7% in 2015 and 779/2,910 (26.8%) across 2015–2020. Within our own sample the share fell from 389/1,603 (24.3%) in 2015–2018 to 952/4,597 (20.7%) in 2024–2026. The relative decrease was 14.7%, below the original protocol’s 25% criterion. These comparisons neither measure truncation nor isolate the effect of a software setting. [Ziemann et al.](https://doi.org/10.1186/s13059-016-1044-7) · [Abeysooriya et al.](https://doi.org/10.1371/journal.pcbi.1008984) · [Yearly counts](../data/screen/gene-date-by-year.tsv)

## Discussion

An editor receiving a table can compare the last populated row and column with known format limits, then ask how many observations the submitted file should contain and whether the table continues elsewhere. The 89 supported cases arose among 244 adjudicated articles after file eligibility, boundary and evidence checks. The 36.5% review yield cannot predict that fraction among all submissions. A matching checksum identifies a particular file. A row count, record-unit definition and comparison with the analysis output test whether the file contains the intended observations.

The independent parse also exposed a failure in our measurement. A reader that trusts the worksheet’s declared rectangle can produce the same apparent cutoff as a truncated export, even when the stored cells continue. The four affected sheets contain 254,099 substantive rows after row 65,536. In the two maize sheets, reading those cells restores paired measurements for all 39,634 genes. Counting only the declared rectangle makes 11,222 genes appear unpaired and hides another 1,255 entirely. These are errors in the original audit. The files themselves contain the records. [Reader-error replays](../analysis/reader-errors/README.md)

A causal claim about an original analysis needs a dated input, an execution record, numerical evidence incompatible with the shorter input, or a correction that identifies the analysis affected. Even when the full analysis is supported, a truncated public output can prevent a faithful reuse. The version comparison also gives journals and repositories a practical check after a correction: verify that each distribution endpoint serves the intended replacement.

**Limitations.** The sample represents one archive snapshot. We rechecked the 315 originally selected controls around 65,536. A file whose declared dimensions kept it outside the original candidate window could still conceal a true boundary. Cases outside that archive, inside excluded containers, beyond the file-size threshold, or shortened again after first reaching a limit could escape detection. Searches were restricted to Excel-compatible dimensions. Other software or exporters may impose different caps. Complete instrument arrays and deliberately selected subsets can create false positives. Among the 65,536-row cases, the original reader identified 22 of 32 development articles and 15 of 36 held-back articles. Endpoint verification retains 21 of 32 and 13 of 36 respectively. At 256 columns, restricting the original XLS calculation to its advance rules approximately halves its projection. These observations are more informative about possible classification bias than the width of a sampling interval. No human has independently adjudicated the full ledger. No contact with an author or publisher was used as evidence for the 92 cases.

Citation counts measure attention to an article. They cannot tell us whether any citer downloaded a particular supplement. The inventory gives first priority to evidence that a restricted input changed a named result. It then orders cases by the table’s role and the paper’s dated OpenAlex citation count. All 106 papers flagged by any reader have individual centrality judgments. The inventory preserves contrary readings, direct links and open questions. We identified no verified case here in which a shortened input changed the paper’s primary conclusion. The share of original analyses that used incomplete input remains unestimated.

## Availability and contributions

The versioned repository contains the sampling frame receipt, the million sampled identifier/version pairs, all adjudicated cases and comparison classes, searchable file evidence, reconstruction code, and the figures and PDF. Downloadable records give the original study, article version, public source, and available checksums. Source workbooks retain their original terms. Our working paper and audit tables are released under CC BY 4.0 and our code under MIT. [Repository and release](https://github.com/hraness/spreadsheet-limits) · [Reproduction guide](../README.md) · [Release-model study](../review/models/release-models.md)

Hraness directed the study and publishes this working paper as a project. Claude research sessions performed the original screen and classifications. Codex sessions rebuilt and checked the release, reviewed the 16,384-row stratum, investigated source versions and calculations, and revised the manuscript in response to editorial feedback. This is a working paper published on GitHub. Formal peer review and independent human case adjudication are outstanding.

## References

Abeysooriya et al. (2021). Gene name errors: Lessons not learned. *PLOS Computational Biology*. [DOI](https://doi.org/10.1371/journal.pcbi.1008984)

Anguita-Ruiz et al. (2026). Novel epigenetic marks of insulin resistance trajectories in a longitudinal study of childhood obesity. *Cardiovascular Diabetology*. [DOI](https://doi.org/10.1186/s12933-026-03101-7)

Di Pierro et al. (2016). A high-density, multi-parental SNP genetic map on apple validates a new mapping approach for outcrossing species. *Horticulture Research*. [DOI](https://doi.org/10.1038/hortres.2016.57)

Djekourmane et al. (2025). Family cultural capital predicts student cognitive performance: The mediating role of student academic engagement and academic self-efficacy in a comparative cross-national context. *PLOS One*. [DOI](https://doi.org/10.1371/journal.pone.0329770)

Eren et al. (2015). Minimum entropy decomposition: Unsupervised oligotyping for sensitive partitioning of high-throughput marker gene sequences. *The ISME Journal*. [DOI](https://doi.org/10.1038/ismej.2014.195)

Farshidfar et al. (2022). Author Correction: Integrative molecular and clinical profiling of acral melanoma links focal amplification of 22q11.21 to metastasis. *Nature Communications*. [DOI](https://doi.org/10.1038/s41467-022-30446-w)

Fetzer and Graeber (2021). Measuring the scientific effectiveness of contact tracing: Evidence from a natural experiment. *Proceedings of the National Academy of Sciences*. [DOI](https://doi.org/10.1073/pnas.2100814118)

Hadj-Hammou et al. (2024). Global patterns and drivers of fish reproductive potential on coral reefs. *Nature Communications*. [DOI](https://doi.org/10.1038/s41467-024-50367-0)

James et al. (2022). A bioinformatic analysis of WFDC2 (HE4) expression in high grade serous ovarian cancer reveals tumor-specific changes in metabolic and extracellular matrix gene expression. *Medical Oncology (Northwood, London, England)*. [DOI](https://doi.org/10.1007/s12032-022-01665-4)

Leung et al. (2016). Erratum: Insights into the pan-microbiome: skin microbial communities of Chinese individuals differ from other racial groups. *Scientific Reports*. [DOI](https://doi.org/10.1038/srep21355)

Malong et al. (2025). A CRISPR/Cas9 screen reveals proteins at the endosome-Golgi interface that modulate cellular anti-sense oligonucleotide activity. *Nature Communications*. [DOI](https://doi.org/10.1038/s41467-025-61039-y)

Mun et al. (2025). Skin microbiome-biophysical association: a first integrative approach to classifying Korean skin types and aging groups. *Frontiers in Cellular and Infection Microbiology*. [DOI](https://doi.org/10.3389/fcimb.2025.1561590)

Razavi et al. (2019). High-intensity sequencing reveals the sources of plasma circulating cell-free DNA variants. *Nature medicine*. [DOI](https://doi.org/10.1038/s41591-019-0652-7)

Tandon et al. (2019). A prospective randomized, double-blind, placebo-controlled, dose-response relationship study to investigate efficacy of fructo-oligosaccharides (FOS) on human gut microflora. *Scientific Reports*. [DOI](https://doi.org/10.1038/s41598-019-41837-3)

Vickovic et al. (2019). High-definition spatial transcriptomics for in situ tissue profiling. *Nature methods*. [DOI](https://doi.org/10.1038/s41592-019-0548-y)

Yudina et al. (2025). Clinical and analytical validation of a combined RNA and DNA exome assay across a large tumor cohort. *Communications Medicine*. [DOI](https://doi.org/10.1038/s43856-025-00934-3)

Ziemann et al. (2016). Gene name errors are widespread in the scientific literature. *Genome Biology*. [DOI](https://doi.org/10.1186/s13059-016-1044-7)
