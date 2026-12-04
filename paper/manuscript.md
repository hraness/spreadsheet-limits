# When published data stop at a spreadsheet limit

*A cross-sectional audit of supplementary data in one million PubMed Central articles*

**Benjamin Guo** · Hraness · [hraness.com](https://hraness.com) · Correspondence to [hraness@pm.me](mailto:hraness@pm.me)

Working paper · Audit release v0.3.0

## Abstract

**Background.** A spreadsheet can lose whole rows or columns when a table exceeds the worksheet’s capacity. A gene name can also change within a cell. For example, Excel can display the gene symbol SEPT2 as the date 2-Sep. We asked how often supplementary tables showed signs of missing records and whether the loss affected published results. Separately, we looked for signs that gene symbols had been converted to dates.

**Methods.** We randomly sampled one million articles from the 9,389,374 in the PubMed Central inventory on 30 November 2026. When a readable table ended at a worksheet limit, we checked for missing records and compared the table with other available data and published results. For the gene-name analysis, we searched Excel columns containing recognized gene symbols for cells containing dates or text resembling dates.

**Results.** Among 51,669 articles with readable supplementary tables, 89 (0.172%, about 1 in 581) showed probable loss of rows or columns. This corresponds to an estimated 836 articles in the inventory (95% sampling interval 680–1,017). One flagged table accounted for every compound the authors reported. Excluding it reduced the count to 88. A separate search found three published corrections documenting data loss at a worksheet limit.

In an ovarian cancer study, ranking genes in the shortened table reproduced the 500 profiles in the published heatmap. When we ranked all genes in the archived data, 56 genes missing from the table entered the top 500. Two supplementary pathway tests then fell short of the authors’ significance cutoff in every reconstruction that reproduced the published tests. In 15 other studies, a published result included data absent from the shared table. In 71 studies, the available files and article text left the timing of the loss unresolved.

In the separate gene-name analysis, 779 of 2,910 articles with detected gene lists in 2015–2020 (26.8%) contained a date-like entry. These entries signal possible changes to gene names. The screen did not establish the original name in each cell.

**Conclusions.** Missing records can change a published result. Before sharing a spreadsheet, authors can compare its row and column counts with the original data. Checking gene symbols against the original list can also reveal names that the software changed.

## Introduction

In 2016, Leung and colleagues issued an erratum for a skin microbiome spreadsheet that stopped at row 65,536, the row limit of older versions of Excel. The journal’s replacement contained 85,332 more numerical entries in total than the shortened file we retrieved from PubMed Central (PMC). In a melanoma study, a correction identified a mutation table that stopped at the same row and replaced it with a table of 122,339 rows. These corrections establish that the shared files were incomplete. Evidence about the files used for a published result can establish whether the missing data also affected that result. [Leung et al., erratum](https://doi.org/10.1038/srep21355) · [Farshidfar et al., correction](https://doi.org/10.1038/s41467-022-30446-w) · [Versioned file comparisons](../analysis/exhibits/README.md)

Worksheet limits depend on the Excel format. Worksheets in Excel 5 and 95 held up to 16,384 rows. Excel 97–2003 worksheets hold up to 65,536 rows and 256 columns. The current Excel format holds up to 1,048,576 rows and 16,384 columns per worksheet. Column headings occupy part of that space.

A newer file can carry the effects of an earlier limit. If a table lost rows when saved in an older format, copying the shortened table into a larger worksheet carries over only the rows that survived. This problem has also affected public health reporting. In England in 2020, a limit of the older Excel format delayed contact tracing for 15,841 people with positive COVID-19 tests. [Historical specification](https://ftp.zx.net.nz/pub/archive/ftp.microsoft.com/MISC/KB/en-us/179/824.HTM) · [Microsoft compatibility guidance](https://support.microsoft.com/en-us/excel/worksheet-compatibility-issues) · [Fetzer and Graeber](https://doi.org/10.1073/pnas.2100814118)

Earlier studies documented a second spreadsheet error. Excel can interpret a gene symbol such as SEPT2 as a date and display it as 2-Sep. We included a separate screen for date-like entries in gene columns. The main audit examined missing rows or columns. [Ziemann et al.](https://doi.org/10.1186/s13059-016-1044-7) · [Abeysooriya et al.](https://doi.org/10.1371/journal.pcbi.1008984)

For the missing-record analysis, we counted each article once and checked whether a shortened table could explain a particular figure or calculation. For the gene-name analysis, we counted articles with a date-like entry in a column of gene symbols. A flagged entry tells a reader where to check the original gene list.

## Methods

### Sampling frame and eligible files

The public PMC inventory dated 30 November 2026 contained 9,389,374 distinct article identifiers, including open-access publications and author manuscripts. We retained the highest available version of each identifier, sorted the identifiers and drew one million at random without replacement with a fixed seed (20261201). The draw covered all years and correction statuses in the inventory. The published digest permits exact reconstruction from 11 inventory partitions. We screened unarchived XLS, XLSX, CSV, TSV and TXT files up to 300 MB, and counted each article with at least one readable eligible table once in the denominator. [Dated inventory](../data/provenance/inventory.json) · [Frozen identifiers and versions](../data/provenance/sample.tsv.gz) · [Screening totals](../data/screen/sheet-limit-denominators.tsv)

| Study population | Count |
|---|---:|
| Distinct articles in the PMC inventory | 9,389,374 |
| Articles sampled | 1,000,000 |
| Articles with retrievable metadata | 999,994 |
| Articles listing an eligible attachment | 51,948 |
| Articles with at least one measurable table | 51,669 |
| Worksheets and text tables measured | 493,421 |
| Distinct articles retained for file review | 244 |

The 493,421 measurements comprised 35,526 XLS worksheets, 445,264 XLSX worksheets and 12,631 text files. Six sampled articles lacked retrievable metadata. Thirty-one attachments exceeded the size ceiling and 1,114 Excel files could not be read. Some articles had both readable and unreadable files. The screen excluded tables embedded in PDFs and compressed archives, and files hosted solely outside PMC.

### File review and estimation

We used the recorded worksheet dimensions and text-file line counts to find candidate files. We then checked the populated cells and looked for data continuing elsewhere, including on hidden sheets. We recorded probable loss when the table stopped partway through a sequence or repeated group, or when a count in the file exceeded the number of records present. We also recorded complete tables, continuations and cases with insufficient evidence. For example, a file with one row per reading from an instrument that takes 65,536 readings can be complete. A heading can move its last reading to row 65,537. [Reader rules](../review/protocol.md) · [Worksheet judgments](../data/judgments.tsv)

Two sessions using the Claude model family assessed the file evidence. The first reviewed all 244 candidate articles. The second reviewed 190, including all 92 articles the first flagged as probable losses. For current Excel limits, it saw all 17 articles the first had flagged and 17 of the other 71 candidates. Material available to the second reader included seven cases at the older 256-column limit. A Codex session also assessed all 19 articles at the 16,384-row limit, with the previous judgment withheld in 17 cases. [Independent-reader packets and results](../review/independent-read.tsv) · [Masking conditions](../review/independent-method.txt)

We read the stored cells in all 122 matching attachments from the 92 initially flagged articles and in 315 comparison tables near 65,536 rows. For XLSX, this included any cell records outside the declared worksheet dimensions. For XLS, we inspected the stored values and their types. For text files, we counted both physical lines and populated records. After these checks, we counted each article once at any tested limit. To estimate the total for the archive, we multiplied the number of eligible cases in the random draw by 9,389,374/1,000,000. We obtained 95% sampling intervals by inverting two-sided hypergeometric tails. The intervals cover uncertainty from the random draw. Classification and archive coverage introduce additional uncertainty. [Source receipts](../data/provenance/files.tsv) · [Measurements](../data/provenance/remeasurements.tsv) · [Estimation code](../scripts/analyze.py)

### Checking gene lists for dates

In a separate analysis of XLS and XLSX files up to 60 MB, we identified columns with at least 20 recognized gene symbols filling at least half the populated cells. We used current and previous human gene symbols and current mouse gene symbols. An article was flagged if one of those columns contained a date or date-like text. These entries indicate possible gene-name conversion. Identifying the original value of a flagged cell would require a comparison with the source. [Screening code](../scripts/original/gene_date_screen.py) · [Counts by publication year](../data/screen/gene-date-by-year.tsv)

### Tracing inputs, outputs and corrections

For each article classified as a probable loss after remeasurement, we retrieved the archived article and its public table attachments and checked them against recorded digests. We searched the text for references to the affected file, figures or tables cited nearby, data accessions and code repositories. Where we could trace a result to its data, we compared identifiers, counts, probabilities, groups shown in figures and selection rules. We recorded a result based on a shortened input when that input reproduced the published result and restoring records changed it. We recorded broader coverage for a result when it included verified identifiers absent from the short table. An accession showed that another source existed. A comparison was needed to establish its role in the analysis. [Cohort and outcome definitions](../analysis/result-impact/README.md) · [Article-level assessments](../analysis/result-impact/follow-up.tsv)

Separate from the random draw, we searched Europe PMC, PubMed, PMC and Crossref for correction notices through 2 December 2026. We included a correction when the notice or a direct comparison of file versions linked missing records to a worksheet limit. We recorded the search queries, sources, retrieval failures, relevant passages and reasons for including each notice. [Search strategy and decisions](../analysis/corrections/README.md)

We examined later use of data from four selected studies, the three affected articles with the most OpenAlex citations on 2 December 2026 and the ovarian cancer study with a recoverable input. We combined OpenAlex and Europe PMC records using persistent identifiers, searched the available full text for references to the article or file, and compared any identified sources with the citing studies’ results. This design describes reuse in the four selected cases. [Citation search and selection criteria](../analysis/citation-trace/README.md)

## Results

### Frequency of probable loss

Of the 51,669 articles with a readable table, 89 showed evidence of probable loss at a verified worksheet limit (0.172%, about 1 in 581). Both readers identified 79 articles at the same verified limit (0.153%). Among the 244 articles selected for review because a table appeared to end at a limit, 89 qualified after checking (36.5%). Some articles reached more than one limit, yielding 248 judgments before remeasurement. The first reader classified 93 as probable losses, 84 as indeterminate, 60 as complete fills and 11 as continuations. One article had two probable losses.

We counted 113 tables whose last populated row was 65,536, about 174 times the average of 0.65 tables per row length across the 200 neighboring lengths. Of those 113 tables, 84 were XLS and 29 were XLSX. Remeasurement found four sheets in three initially flagged articles that stored a total of 254,099 populated rows past their declared ends. We also found a CSV with 65,536 physical lines and just 98 populated records. We excluded the three articles with misleading endpoints from the 89. [Reconciliation of declared and stored cells](../analysis/reader-errors/README.md)

**Figure 1. Distribution of final populated rows around the Excel 97–2003 limit.** Each bar counts tables ending at that row. The detail panel shows the boundary and the peaks one and two rows later, where fixed-length measurements can follow one or two header rows. [Source counts](../analysis/pileup.tsv)

![Distribution of populated table endings around 65,536 rows.](figures/boundary.svg)

**Table 1. How often tables ended at a spreadsheet limit or a nearby size.** For each limit, the table compares the number of tables at the limit with the average number at one neighboring size. The recorded size of an older XLS file can include cells with formatting alone. Text-file counts are based on physical lines. [Legacy measurements](../data/screen/column-limit-summary.txt) · [Current-format measurements](../data/screen/modern-limit-summary.txt)

| Size and measurement | At boundary | Mean nearby | Comparison sizes |
|---|---:|---:|---|
| Row 65,536, across measured formats | 113 | 0.65 | 100 below and 100 above |
| Column 256, XLS recorded extent | 117 | 1.50 | 100 below |
| Row 16,384, XLS recorded extent | 26 | 0.04 | 200 below |
| Row 16,384, XLSX | 6 | 0.92 | 200 below |
| Row 1,048,576, XLSX or physical text lines | 82 | 0.19 | 100 below |
| Column 16,384, XLSX | 64 | 0.46 | 100 below |

**Table 2. Articles meeting file criteria and projected counts in the inventory of 9,389,374.** The draw comprised one million articles. An article can contribute to more than one individual limit. The final row counts distinct articles. Parentheses give 95% sampling intervals. [Estimates](../analysis/estimates.tsv)

| Format limit | Reviewed | First reader | Projected articles | Both readers | Projected articles |
|---|---:|---:|---:|---:|---:|
| 65,536 rows, legacy | 68 | 34 | 319 (226–439) | 28 | 263 (180–373) |
| 256 columns, legacy | 73 | 28 | 263 (180–373) | 27 | 254 (172–362) |
| 16,384 rows, earlier legacy format | 19 | 11 | 103 (54–180) | 10 | 94 (48–168) |
| 1,048,576 rows or 16,384 columns, current format | 88 | 17 | 160 (97–250) | 15 | 141 (82–227) |
| **Any tested limit** | **244** | **89** | **836 (680–1,017)** | **79** | **742 (596–914)** |

**Figure 2. Estimated number of PMC articles with signs of missing data at a worksheet limit.** Circles are estimates based on the first reader’s judgments. Squares require both readers to agree. Bars show 95% sampling intervals for the 30 November 2026 inventory. [Figure data](../analysis/estimates.tsv)

![Archive projections under both reading rules and their sampling intervals.](figures/projection.svg)

The affected files included 35 core datasets, 45 tables supporting a particular result, eight reference resources and one ancillary file. Eighteen of the 89 articles had at least 100 OpenAlex citations. Their individual citation counts summed to 6,913, with a citing work counted more than once if it cited several of the 89 articles. [Case roles](../data/role-review.tsv) · [Papers in citation order](https://hraness.github.io/spreadsheet-limits/most-cited.html)

### Which published results depended on missing data?

We checked all 548 eligible table attachments from the 89 studies against archive digests. These included 119 files ending at a limit. For the 79 studies where we had yet to determine whether the loss preceded or followed the analysis, we traced 464 files. In 41 of those studies, the article linked the supplement to a named figure or table. Subsequent comparisons showed that seven more studies had reported results based on broader data and identified one catalogue that appeared complete. Across all 89 studies, one shortened file reproduced a published result that changed when we restored records. In 15 studies, a published result included data absent from the short table. One study provided a larger source dataset, and one short-looking table accounted for its full catalogue. In the other 71, the stage at which the records went missing remained unresolved. [Full follow-up ledger](../analysis/result-impact/follow-up.tsv) · [Source comparisons](../analysis/result-impact/README.md)

**A shorter gene list changed the ovarian cancer heatmap.** James et al. identified Table S5 as the source of the gene expression values for a heatmap comparing five cell lines with high WFDC2 expression and five with low expression. Table S5 contains the first 16,383 of the 19,177 genes in the archived DepMap expression matrix. All 393,192 shared gene-by-cell-line values agreed within 5 × 10⁻⁹. Transforming the values with log₂(x + 1) and ranking the genes by variance across the ten cell lines recovered all 500 published profiles from Table S5. The published cluster centers reproduced the group assignments. With all 19,177 genes, 56 of the 500 selected profiles (11.2%) came from genes missing from the spreadsheet. Requiring positive expression in at least five or six cell lines still displaced 54 published profiles in the full-matrix reconstruction. [James et al.](https://doi.org/10.1007/s12032-022-01665-4) · [Versioned DepMap release](https://doi.org/10.6084/m9.figshare.16924132.v1) · [Heatmap reconstruction](../analysis/figure-traces/README.md)

We found 65 versions of the high-WFDC2 gene list that fit the published identifiers and reproduced all 32 raw and adjusted P values in Table S8. Across those versions and three expression filters, using the complete dataset increased the adjusted P value for *response to estrogen* from 0.00539 to 0.01966–0.02115. The adjusted P value for *negative regulation of hydrolase activity* increased from 0.00539 to 0.01167–0.01258. Both pathway tests crossed the authors’ cutoff of 0.01 and lost statistical significance. All 15 categories plotted in Figure 6F remained below 0.00190. In the low-WFDC2 analysis, 29 of the 120 named supporting genes appeared in neither published cluster. All 29 were present in the short input below its top 500. How they entered the result remains unclear. These comparisons covered the cell-line heatmap and pathway tests. [Historical annotations, alternative mappings and numerical controls](../analysis/citation-trace/ovarian/README.md)

**Figure 3. Adjusted probabilities for two supplementary pathways before and after full-matrix selection.** Points mark the published values. Bars span the compatible inputs and expression filters. The dashed line marks the authors’ 0.01 cutoff. [All terms and sensitivity results](../analysis/citation-trace/ovarian/annotation-results.json)

![Pathway probabilities in the published and reconstructed gene selections.](figures/pathway-sensitivity.svg)

**Shortened marker lists in a cattle genetics study.** Two supplementary tables of genetic markers stopped at 65,536 rows on chromosomes 12 and 5, respectively. They contained only 5 of the 36 markers that the study associated with milk fat. All 20 reported chromosome 14 markers were missing from those tables. A companion table in the same deposit contained all 36 markers. It matched their chromosome numbers, positions and identifiers and reproduced all 58 pairs of raw and adjusted probabilities at the precision reported in the article. The companion table supported the published result. [Ibeagha-Awemu et al., Table 2](https://doi.org/10.1038/srep31109) · [Source comparison](../analysis/result-impact/README.md)

In cotton, Li et al. reported 125 plants with measured traits and a particular homozygous genotype. The 256-column sheet included 75 of them. All 253 genotype calls in that sheet matched a companion file. Combining that file with the traits for 355 accessions recovered the reported count of 125. In a pear study, companion data reproduced the reported directions and counts of gene expression changes in three comparisons (1,978, 1,024 and 3,468). Each included identifiers missing from the annotation sheet. In an insect DNA barcode study, the public alignment reproduced all 678,810 distances in the spreadsheet to three decimal places. It also gave positive within-species distances for 29 named species with no pair of their specimens in the spreadsheet. Two other comparisons found a highlighted song-sparrow contig and five plotted RNA-labeling conditions absent from the corresponding source sheets. [Cotton study](https://doi.org/10.1111/pbi.13446) · [Pear study](https://doi.org/10.1186/1471-2164-13-700) · [Midge study](https://doi.org/10.1371/journal.pone.0138993) · [Eight comparisons and their limits](../analysis/result-impact/README.md)

In an enzyme-modeling study, a companion table accounts for all 139,505 candidate variables. The two shortened rankings contain the same 65,535 scores. Their lowest score was 0.33, and every variable scoring below 0.30 was absent. All three cutoffs in the Results section were higher than 0.33. Applying the inclusive cutoffs reproduced the reported counts of 1,875, 6,198 and 19,764. The Discussion reported 6,188 for a strict cutoff above 0.45. That strict rule selected 4,890 of the deposited scores. The shortened lists were sufficient for the three Results counts. This comparison covered the selections from the published rankings. [Kumar and Kulkarni](https://doi.org/10.1038/s41598-017-06625-x) · [Descriptor comparison](../analysis/result-impact/README.md)

**A sensitivity check on the estimated frequency.** Both readers flagged a 256-column insect chemistry table because its last chemical class occupied a single column. The column headings accounted for all 237 reported structural isomers, which are compounds with the same molecular formula but different arrangements of atoms. The counts agreed in each of the six classes. The last class occurred in three species and the authors described excluding that class from their isomer analysis. Omitting this case gave 88 of 51,669 articles (0.170%) and a projected 826 articles (95% sampling interval 672–1,007). Requiring both readers to agree and omitting this case gave 78 and a projected 732 (587–904). [Kather and Martin](https://doi.org/10.1007/s10886-015-0631-5) · [All four estimates](../analysis/result-impact/sensitivity.tsv)

**Recalculating on a partial file inflates the number of findings.** In a childhood insulin resistance study, the authors adjusted for 7,284,429 tests. The public CSV contains 1,048,575 records. Using the adjusted P values stored in the file gave 162 significant associations before excluding controls and reproduced the reported 120 sites afterward. Applying the same adjustment to the raw P values in just the shared rows would give 107,516 significant associations before excluding controls. That larger count describes what a reader would obtain from reanalyzing the shorter file. The authors used the broader adjustment. [Anguita-Ruiz et al.](https://doi.org/10.1186/s12933-026-03101-7) · [Calculation and assumptions](../analysis/exhibits/README.md)

**Table 3. Other file comparisons in the units used by the source studies.** Each row identifies what the public attachment supplies and how far the comparison resolves its role in the analysis.

| Article and table | What survives | Comparison and interpretation |
|---|---|---|
| [Apple linkage maps, File S3](https://pmc.ncbi.nlm.nih.gov/articles/PMC5120355/) | On each of 17 map sheets, 254 maternal offspring columns from six families follow the identifier columns. | The file legend describes 1,586 offspring from 21 families. Companion File S2 reproduces 19 of 21 published family marker totals, including 13 for families absent from S3. The evidence reaches Table 2b. |
| [School survey, student workbook](https://pmc.ncbi.nlm.nih.gov/articles/PMC12574892/) | 16,383 student records from three country/economy codes, after one heading. | The article reports 22,501 Spanish students. Spain has no record in this file. The paper’s descriptive population extends beyond it. The mediation model’s execution input remains unknown. |
| [Clinical expression assay, Figure 2a](https://pmc.ncbi.nlm.nih.gov/articles/PMC12170858/) | 16,381 distinct genes on a sheet ending at column 16,384. | Four companion sheets list 20,060 distinct genes. The 3,679 additional names sort after the last one in the affected sheet. Their paired Figure 2a measurements cannot be recovered from names alone. |
| [Genome-wide guide screen, Dataset 2](https://pmc.ncbi.nlm.nih.gov/articles/PMC12209463/) | 65,535 guide-level records after the header. The list stops after the last guide for TMEM143. | The paper describes 75,942 guides, a difference of 10,407 if both lists cover the same library. The second reader left this case undetermined. The paper’s library count does not identify the input to its statistical test. |

### Reuse in citing publications

The citation search returned 2,754 distinct records and 2,755 links to the four source studies. Of the 1,341 full texts we could read, 24 passages referred to a relevant file, data accession or table. Those passages left use of the shortened spreadsheet unconfirmed. In three later analyses, we could check the data the authors used against a larger source. [Citation coverage and dispositions](../analysis/citation-trace/README.md)

In SPARK-X, 57,584 of 103,602 locations carried one of 25 cell-type labels missing from the published reference spreadsheet. The later study’s archived assignments included those labels. For plasmaCHORD, all 1,418 variant-origin labels matched unique records in a separate workbook. These included 1,190 labels from chromosomes missing from the shorter file. In a dental plaque study, an earlier count matrix reproduced the mean abundances of the five leading genera. Substituting the short spreadsheet changed all five means while preserving their order. We found 12 indexed records citing the ovarian study. Use of its affected 500-gene set was unconfirmed in all 12. [Spatial analysis](../analysis/citation-trace/spatial/README.md) · [Plasma study](../analysis/citation-trace/plasma/README.md) · [Plaque study](../analysis/citation-trace/oral/README.md) · [Ovarian citing contexts](../analysis/citation-trace/ovarian/citing-studies.tsv)

### Distribution by worksheet capacity and publication period

Seventy-two articles matched an older worksheet limit and 17 matched a current one. At the older limits, 34 reached 65,536 rows, 28 reached 256 columns and 11 reached 16,384 rows. One article reached two older limits. At current limits, 14 reached 1,048,576 rows and four reached 16,384 columns, with one article reaching both. Five of the 34 cases at the 65,536-row limit and eight of the 28 at the 256-column limit were deposited as XLSX. File extensions identify the format of the shared copy. The program and version used for the original export remained unknown. [Counts by worksheet limit and file format](../analysis/result-impact/formats.tsv)

**Figure 4. File-screen positives per thousand articles with a measurable table, by publication period.** Rates per 1,000 were 4.99 in 2009–2014 (16/3,205), 2.39 in 2015–2018 (18/7,540), 1.10 in 2019–2022 (17/15,525) and 1.36 in 2023–2026 (33/24,186). The comparison omits 380 measured articles dated 2000–2008 and 833 without a parsable publication year, including five positive cases. The last period ends on 30 November 2026. [Year and denominator data](../analysis/periods.tsv)

![Probable losses per thousand articles with a measurable table, by period.](figures/periods.svg)

The proportion of articles with signs of missing data fell from 4.99 per thousand articles with a readable table in 2009–2014 to 1.10 per thousand in 2019–2022. It was 1.36 per thousand in 2023–2026, when 20 affected articles reached an older limit and 13 reached a current one.

### Possible changes to gene names

Our automated search flagged 62 of 315 articles with detected gene lists in 2015 (19.7%) and 779 of 2,910 in 2015–2020 (26.8%). A flag means that a cell in a gene column contained a date or text resembling one. We could not determine the intended gene symbol from that cell alone. Earlier studies found gene-name conversion in 19.6% of papers with Excel gene lists from selected journals (Ziemann et al.) and 30.9% in a broader 2014–2020 genomics sample with manual verification (Abeysooriya et al.). The studies used different samples, screening rules and periods. [Ziemann et al.](https://doi.org/10.1186/s13059-016-1044-7) · [Abeysooriya et al.](https://doi.org/10.1371/journal.pcbi.1008984) · [Year-specific counts](../data/screen/gene-date-by-year.tsv)

## Discussion

Missing data can change a scientific result and can also make an accurate result hard to reproduce. In the ovarian cancer study, adding the missing genes changed the heatmap and two supplementary pathway tests. In the cattle and cotton studies, additional files supported the published results and supplied records missing from the shortened tables. In the insulin resistance study, the original reported counts could be recovered, while recalculation from the partial file gave many more significant associations. Tracing a specific result to the file used to obtain it helps determine whether to replace a supplement, recalculate a result, or warn readers about reusing a partial table.

The correction search identified 2,222 distinct records. We obtained searchable notice text for 731, including 652 PMC texts, 58 from publishers and 21 indexed abstracts. The relevant notice text was unavailable for 161 records. Two notices placed the loss at row 65,536. The Genographic Project notice described an incomplete dataset, and comparing the two versions located the missing records. Its original workbook had 16,407 rows and the replacement 21,168. The first 16,384 rows and the final 23 rows matched. The replacement added 4,761 distinct records between them. A check of the last row alone would miss this gap. Other notices described missing data from causes such as clipping during publication or file transfer, without identifying a worksheet limit. The three corrections establish a minimum for the sources searched. The estimate of 836 applies to articles with detectable patterns in the dated PMC inventory. Determining how many scientific conclusions changed would require following a representative sample of affected results back to their inputs. [Genographic Project correction](https://doi.org/10.1371/journal.pgen.0030169) · [Correction search and paired files](../analysis/corrections/README.md)

### Limitations

An edited file can end at an ordinary size after records have been lost. The screen could detect losses only in the eligible files we could read. Conversely, a complete table can end at the limit if it contains a fixed set of instrument readings or a deliberately sized group. In the 65,536-row group, the verified-endpoint review retained 21 of 32 cases used to develop the rules and 13 of 36 held back to test them. For the 256-column limit, using only rules specified in advance roughly halved the estimate. At the 16,384-row limit the additional model reader agreed with the first in 12 of 19 articles, including 10 of 17 with the previous judgment withheld. Among the records judged indeterminate at a given limit, nine reported larger counts and one yielded a larger count by calculation. Those discrepancies could reflect differences in what was counted. Independent human review of the full case ledger remains outstanding. [Alternative readings](../review/independent-read.tsv) · [Article scope comparisons](../data/article-counts.tsv) · [Human review worksheet](../review/human-worksheet.tsv)

Detailed comparisons were possible for a subset of papers, especially when the original inputs, informative captions, or code remained available. Some reconstructed the reported output with the data we could recover. The citation search covers indexed citations and public material, leaving uncited or private use unobserved. For 1,336 citation links we had no recorded PMC identifier, and 78 PMC records yielded no full XML through the Open Archives route. Each conclusion applies to the particular result and source version we tested.

### Implications for deposit and reuse

Older Excel formats allow 65,536 rows and 256 columns per worksheet. Newer formats raise both limits, yet 17 articles showed signs of missing data at a current limit. For large tables, authors can export directly from their analysis to CSV, TSV or a format such as Parquet that records column types. Reopening the deposited copy and comparing its dimensions, record identifiers and group counts against the original analysis can reveal missing rows or columns. A manifest can give the expected number of records, the unit of observation and a checksum. When a file ends at a worksheet limit, journals and repositories can compare it with that manifest. After a correction, they can check that they both distribute the corrected file. [Microsoft worksheet limits](https://support.microsoft.com/en-us/excel/excel-specifications-and-limits) · [Correction exhibits](../analysis/exhibits/README.md)

## Availability and contributions

Hraness publishes this working paper, its audit tables and its reproduction code in one public repository. Benjamin Guo conducted the study and is the author. He used Claude and Codex to assist with file classification, verification of worksheet extents, source and citation tracing, analysis code, numerical comparisons and manuscript drafting and revision. Independent human adjudication of the case ledger and journal peer review remain outstanding. Hraness releases its code under MIT and its paper, figures and audit tables under CC BY 4.0. Source articles and third-party files retain their own terms. [Source repository](https://github.com/hraness/spreadsheet-limits) · [Reproduction instructions](../README.md) · [Versioned working paper](https://github.com/hraness/spreadsheet-limits/releases/tag/v0.3.0)

## References

Abeysooriya et al. (2021). Gene name errors: Lessons not learned. *PLOS Computational Biology*. [DOI](https://doi.org/10.1371/journal.pcbi.1008984)

Anguita-Ruiz et al. (2026). Novel epigenetic marks of insulin resistance trajectories in a longitudinal study of childhood obesity. *Cardiovascular Diabetology*. [DOI](https://doi.org/10.1186/s12933-026-03101-7)

Behar et al. (2007). Correction: The Genographic Project Public Participation Mitochondrial DNA Database. *PLOS Genetics*. [DOI](https://doi.org/10.1371/journal.pgen.0030169)

Canzoniero et al. (2026). plasmaCHORD: A machine learning approach to distinguish clonal hematopoiesis–derived variants in liquid biopsies from patients with solid tumors. *Clinical Cancer Research*. [DOI](https://doi.org/10.1158/1078-0432.CCR-25-0976)

Carbeck et al. (2023). Candidate genes under selection in song sparrows co-vary with climate and body mass in support of Bergmann’s Rule. *Nature Communications*. [DOI](https://doi.org/10.1038/s41467-023-42786-2)

Di Pierro et al. (2016). A high-density, multi-parental SNP genetic map on apple validates a new mapping approach for outcrossing species. *Horticulture Research*. [DOI](https://doi.org/10.1038/hortres.2016.57)

Djekourmane et al. (2025). Family cultural capital predicts student cognitive performance: The mediating role of student academic engagement and academic self-efficacy in a comparative cross-national context. *PLOS One*. [DOI](https://doi.org/10.1371/journal.pone.0329770)

Eren et al. (2015). Minimum entropy decomposition: Unsupervised oligotyping for sensitive partitioning of high-throughput marker gene sequences. *The ISME Journal*. [DOI](https://doi.org/10.1038/ismej.2014.195)

Farshidfar et al. (2022). Author Correction: Integrative molecular and clinical profiling of acral melanoma links focal amplification of 22q11.21 to metastasis. *Nature Communications*. [DOI](https://doi.org/10.1038/s41467-022-30446-w)

Fetzer and Graeber (2021). Measuring the scientific effectiveness of contact tracing: Evidence from a natural experiment. *Proceedings of the National Academy of Sciences*. [DOI](https://doi.org/10.1073/pnas.2100814118)

Hadj-Hammou et al. (2024). Global patterns and drivers of fish reproductive potential on coral reefs. *Nature Communications*. [DOI](https://doi.org/10.1038/s41467-024-50367-0)

Ibeagha-Awemu et al. (2016). High density genome wide genotyping-by-sequencing and association identifies common and low frequency SNPs, and novel candidate genes influencing cow milk traits. *Scientific Reports*. [DOI](https://doi.org/10.1038/srep31109)

James et al. (2022). A bioinformatic analysis of WFDC2 (HE4) expression in high grade serous ovarian cancer reveals tumor-specific changes in metabolic and extracellular matrix gene expression. *Medical Oncology (Northwood, London, England)*. [DOI](https://doi.org/10.1007/s12032-022-01665-4)

Kather and Martin (2015). Evolution of Cuticular Hydrocarbons in the Hymenoptera: a Meta-Analysis. *Journal of Chemical Ecology*. [DOI](https://doi.org/10.1007/s10886-015-0631-5)

Kumar and Kulkarni (2017). A receptor dependent-4D QSAR approach to predict the activity of mutated enzymes. *Scientific Reports*. [DOI](https://doi.org/10.1038/s41598-017-06625-x)

Leung et al. (2016). Erratum: Insights into the pan-microbiome: skin microbial communities of Chinese individuals differ from other racial groups. *Scientific Reports*. [DOI](https://doi.org/10.1038/srep21355)

Li et al. (2020). Genomic analyses reveal the genetic basis of early maturity and identification of loci and candidate genes in upland cotton (Gossypium hirsutum L.). *Plant Biotechnology Journal*. [DOI](https://doi.org/10.1111/pbi.13446)

Lin et al. (2015). Exploring Genetic Divergence in a Species-Rich Insect Genus Using 2790 DNA Barcodes. *PLoS ONE*. [DOI](https://doi.org/10.1371/journal.pone.0138993)

Liu et al. (2012). Transcriptomic analysis of ‘Suli’ pear (Pyrus pyrifolia white pear group) buds during the dormancy by RNA-Seq. *BMC Genomics*. [DOI](https://doi.org/10.1186/1471-2164-13-700)

Malong et al. (2025). A CRISPR/Cas9 screen reveals proteins at the endosome-Golgi interface that modulate cellular anti-sense oligonucleotide activity. *Nature Communications*. [DOI](https://doi.org/10.1038/s41467-025-61039-y)

Mun et al. (2025). Skin microbiome-biophysical association: a first integrative approach to classifying Korean skin types and aging groups. *Frontiers in Cellular and Infection Microbiology*. [DOI](https://doi.org/10.3389/fcimb.2025.1561590)

Razavi et al. (2019). High-intensity sequencing reveals the sources of plasma circulating cell-free DNA variants. *Nature medicine*. [DOI](https://doi.org/10.1038/s41591-019-0652-7)

Rücklé et al. (2023). RNA stability controlled by m6A methylation contributes to X-to-autosome dosage compensation in mammals. *Nature Structural & Molecular Biology*. [DOI](https://doi.org/10.1038/s41594-023-00997-7)

Tandon et al. (2019). A prospective randomized, double-blind, placebo-controlled, dose-response relationship study to investigate efficacy of fructo-oligosaccharides (FOS) on human gut microflora. *Scientific Reports*. [DOI](https://doi.org/10.1038/s41598-019-41837-3)

Utter, Mark Welch and Borisy (2016). Individuality, stability, and variability of the plaque microbiome. *Frontiers in Microbiology*. [DOI](https://doi.org/10.3389/fmicb.2016.00564)

Vickovic et al. (2019). High-definition spatial transcriptomics for in situ tissue profiling. *Nature methods*. [DOI](https://doi.org/10.1038/s41592-019-0548-y)

Yudina et al. (2025). Clinical and analytical validation of a combined RNA and DNA exome assay across a large tumor cohort. *Communications Medicine*. [DOI](https://doi.org/10.1038/s43856-025-00934-3)

Zhu, Sun and Zhou (2021). SPARK-X: non-parametric modeling enables scalable and robust detection of spatial expression patterns for large spatial transcriptomic studies. *Genome Biology*. [DOI](https://doi.org/10.1186/s13059-021-02404-0)

Ziemann et al. (2016). Gene name errors are widespread in the scientific literature. *Genome Biology*. [DOI](https://doi.org/10.1186/s13059-016-1044-7)
