# When published data stop at a spreadsheet limit

*A cross-sectional audit of supplementary data in one million PubMed Central articles*

**Hraness · Working paper v0.3.0 · 2 December 2026**

## Abstract

**Background.** A 2016 erratum reported that a supplementary dataset ended at row 65,536. We investigated how often public research tables stop at a worksheet limit and whether the missing records affect published results.

**Methods.** We sampled 1,000,000 articles without replacement from a dated PubMed Central inventory of 9,389,374. We measured supplementary tables, verified their populated boundaries and examined apparent losses for evidence of a continuation or an intentional endpoint. We traced file-screen positives to public analysis inputs, companion tables, figures and correction notices.

**Results.** Three external corrections documented boundary-related losses. Of 51,669 articles with measurable tables, 89 met the file criteria for probable loss (0.172%, one per 581). The projected count was 836 in the inventory (95% sampling interval 680–1,017). Excluding one workbook whose headers accounted for every reported isomer gave 88 cases. In one ovarian-cancer analysis, the shortened input reproduced all 500 published heatmap profiles. Restoring the missing genes replaced 56 profiles and moved two supplementary pathway results above the authors’ significance threshold in all compatible reconstructions. In 15 other studies a named result included observations or outputs absent from the shared table. In a cattle study, these included 31 of 36 markers associated with milk fat. For 71 studies, the public record left the timing of the loss unresolved.

**Conclusions.** Worksheet limits can alter a published feature selection or leave readers without the data needed to reproduce an otherwise supported result. Seventy-two of the 89 file-screen positives matched legacy dimensions and 17 matched current dimensions. Direct export from the analysis and comparison of record counts before and after deposit address both risks.

## Introduction

In 2016, Leung and colleagues corrected a skin-microbiome dataset that ended at row 65,536. The journal’s replacement contains 413,000 numeric coefficients. The version still distributed in the dated PubMed Central (PMC) archive contains 327,668. A researcher can therefore obtain 85,332 fewer coefficients from one source than from the other, a decade after the correction. A second notice, for a melanoma study, documents a 65,536-row sheet that should have contained 122,339 rows. Both cases identify a specific shortened supplement. The notices leave the original analyses largely unexamined. [Leung et al., erratum](https://doi.org/10.1038/srep21355) · [Farshidfar et al., correction](https://doi.org/10.1038/s41467-022-30446-w) · [Versioned file comparisons](../analysis/exhibits/README.md)

The row count has a technical explanation. Excel 97–2003 worksheets hold 65,536 rows by 256 columns. Earlier Excel 5 and 95 worksheets held 16,384 rows. Excel 2007 and subsequent versions expanded the grid to 1,048,576 rows by 16,384 columns. Headers occupy grid space. Saving a partial table in a larger format preserves the records that survived the transfer. The same legacy constraint also affected public-health reporting in England in 2020, when 15,841 positive COVID-19 case records reached contact tracing late. [Historical specification](https://ftp.zx.net.nz/pub/archive/ftp.microsoft.com/MISC/KB/en-us/179/824.HTM) · [Microsoft compatibility guidance](https://support.microsoft.com/en-us/excel/worksheet-compatibility-issues) · [Fetzer and Graeber](https://doi.org/10.1073/pnas.2100814118)

We examined three questions. How often do research supplements end at one of these dimensions with evidence that records are missing? Which published calculations change when those records are restored? Which worksheet limits account for the cases observed today? The article was the unit of prevalence. For scientific impact, the unit was a specified calculation, figure or reported comparison.

## Methods

### Sampling frame and eligible files

We sampled articles without replacement from the public PMC inventory dated 30 November 2026, which included open-access publications and author manuscripts. We retained the highest available version of each PMC identifier, sorted the identifiers and drew one million with a fixed random seed (20261201). The published digest permits exact reconstruction from 11 inventory partitions. Eligible attachments were unarchived XLS, XLSX, CSV, TSV or TXT files up to 300 MB. Each article entered the measurable denominator once if at least one eligible table could be read. [Dated inventory](../data/provenance/inventory.json) · [Frozen identifiers and versions](../data/provenance/sample.tsv.gz) · [Screening totals](../data/screen/sheet-limit-denominators.tsv)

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

We searched stored dimensions and text-file line counts for the specified limits, then examined populated cells and possible continuations, including hidden sheets. A file qualified as a probable loss when a sequence stopped inside an identifiable group, later records were missing from a repeated design, or an internal count exceeded the records present. Deliberate fills, continuations and indeterminate files received separate classifications. For example, an instrument that takes 65,536 readings can produce a complete file of exactly that length. A header can move its last observation to row 65,537. [Reader rules](../review/protocol.md) · [Worksheet judgments](../data/judgments.tsv)

Two model-assisted readers from separate Claude sessions assessed the file evidence. The first reviewed all 244 candidate articles. The second reviewed 190, including all 92 primary positives. At current Excel limits the second saw all 17 positives and 17 of the other 71 candidates. Seven legacy-column cases appeared in material accessible to that reader. A Codex reader also assessed all 19 articles in the 16,384-row stratum. Seventeen of those packets masked the existing label. The two Claude readings share a model family. [Independent-reader packets and results](../review/independent-read.tsv) · [Masking conditions](../review/independent-method.txt)

We independently parsed all 122 matched attachments of the 92 primary-positive articles and all 315 comparison tables selected around 65,536 rows. For XLSX we read cell records beyond the declared rectangle. For XLS we inspected typed cell values. For text files we distinguished physical lines from populated records. After checking endpoints we counted an article once, even when it met multiple criteria. We projected each count to the inventory by the inverse sampling fraction, 9,389,374/1,000,000, and inverted two-sided hypergeometric tails for a 95% sampling interval. These intervals quantify random sampling. They do not capture errors of classification or archive coverage. [Source receipts](../data/provenance/files.tsv) · [Measurements](../data/provenance/remeasurements.tsv) · [Estimation code](../scripts/analyze.py)

### Tracing inputs, outputs and corrections

For every verified file-screen positive, we retrieved the versioned article, indexed public table attachments and checked the bytes against archive digests. We searched the article XML for links to the affected files, figures or tables cited in the same paragraph, data accessions and code repositories. These links identified candidates for numerical comparison. We compared published identifiers, counts, probabilities, plot groups and selection rules where corresponding evidence survived. We assigned a restricted-input finding only when the short input reproduced a specified output and restoring records changed it. A reported result containing verified identifiers absent from the short table established broader coverage for that result. An accession by itself established only the availability of a source. [Cohort and outcome definitions](../analysis/result-impact/README.md) · [Article-level assessments](../analysis/result-impact/follow-up.tsv)

We searched Europe PMC, PubMed, PMC and Crossref for correction notices through 2 December 2026. We recorded the queries, search coverage, retrieval failures, paragraph locators and reasons for including notices. We required a notice or measured source comparison that connected the missing records to a worksheet dimension. The correction search was external to the random sample. [Search strategy and adjudications](../analysis/corrections/README.md)

To investigate reuse we selected the three file-screen positives with the most OpenAlex citations on 2 December 2026 and the ovarian-cancer study with a recoverable restricted input. We enumerated citations in OpenAlex and Europe PMC, joined persistent identifiers, searched accessible full texts for the cited article or file, and compared identified sources with the citing study’s reported results. This purposive design measures what happened in specific cases. [Citation census and selection criteria](../analysis/citation-trace/README.md)

## Results

### Frequency of probable loss

Of 51,669 articles with measurable tables, 89 met the primary file criteria at a verified boundary (0.172%, approximately one per 581). The two readers identified 79 at the same verified boundary (0.153%). Among the 244 articles selected because a file reached a candidate boundary, 89 qualified (36.5%). The latter fraction measures the yield of inspecting a flagged paper. The 244 articles generated 248 article–limit judgments. Before cell verification, the primary reader recorded 93 probable losses, 84 indeterminate cases, 60 deliberate fills and 11 continuations. One paper had two positive judgments.

At row 65,536, 113 tables had a populated final record, compared with 130 tables across the 200 neighboring lengths combined. The boundary frequency was approximately 174 times the neighboring mean of 0.65 per length. Of the 113, 84 were XLS and 29 XLSX. Direct inspection also identified four sheets in three primary-positive papers with 254,099 populated rows beyond the declared limit, and a CSV with 65,536 physical lines but only 98 populated records. The three papers with false endpoints were excluded from the 89. [Reconciliation of declared and stored cells](../analysis/reader-errors/README.md)

**Figure 1. Distribution of final populated rows around the Excel 97–2003 limit.** Each bar counts tables ending at that row. The detail panel shows the boundary and the peaks one and two rows later, where fixed-length measurements can follow one or two header rows. [Source counts](../analysis/pileup.tsv)

![Distribution of populated table endings around 65,536 rows.](figures/boundary.svg)

**Table 1. Frequency of table dimensions at spreadsheet limits.** The comparator is the mean number of tables at one neighboring size, averaged over the range shown. The legacy binary-file extent can include formatted cells. Current text-file dimensions count physical lines. [Legacy measurements](../data/screen/column-limit-summary.txt) · [Current-format measurements](../data/screen/modern-limit-summary.txt)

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

**Figure 2. Estimated numbers of articles with a detectable loss in the dated PMC inventory.** Circles use the primary reading and squares require agreement of both readers. Error bars show the 95% sampling interval for each criterion. [Figure data](../analysis/estimates.tsv)

![Archive projections under both reading rules and their sampling intervals.](figures/projection.svg)

The file-screen positives comprised 35 core datasets, 45 tables supporting a particular result, eight reference resources and one ancillary file. Eighteen papers had at least 100 citations. The sum of the individual OpenAlex counts for all 89 papers was 6,913. A citing work may contribute to more than one count. [Case roles](../data/role-review.tsv) · [Papers in citation order](https://hraness.github.io/spreadsheet-limits/most-cited.html)

### Scientific results recoverable from public data

The 89 articles had 548 eligible table attachments, including 119 matched boundary files. We verified all 548 by checksum. For the 79 cases that initially lacked a stage assessment, the trace covered 464 files. A paragraph linked the supplement to a named figure or table in 41 of those articles. Following the numerical evidence established broader results in seven more studies and identified one plausible intact inventory. Overall, **one study supported restricted analytical input, 15 showed broader coverage for a named result, one had a broader upstream source, and one accounted for its reported catalogue in the boundary file. In the other 71 the timing remained unresolved.** [Full follow-up ledger](../analysis/result-impact/follow-up.tsv) · [Source comparisons](../analysis/result-impact/README.md)

**Changed feature selection in an ovarian-cancer study.** James et al. identified Table S5 as the expression input for a heatmap comparing five high-WFDC2 and five low-WFDC2 cell lines. It contains the first 16,383 of 19,177 genes in the versioned DepMap matrix. All 393,192 values in the shared 24 cell-line columns agree with that prefix. Ranking within the prefix recovers all 500 published profiles, and the published centroids recover their cluster memberships. Applying the same selection rule to the complete matrix replaces 56 profiles (11.2%). Requiring positive expression in five or six lines still displaces 54. [James et al.](https://doi.org/10.1007/s12032-022-01665-4) · [Versioned DepMap release](https://doi.org/10.6084/m9.figshare.16924132.v1) · [Heatmap reconstruction](../analysis/figure-traces/README.md)

For the high-WFDC2 cluster, 65 inputs compatible with the published identifiers reproduced all 32 raw and adjusted probabilities in Table S8. Across these inputs and three expression filters, restoring the matrix raised the adjusted probability for *response to estrogen* from 0.00539 to 0.01966–0.02115 and for *negative regulation of hydrolase activity* from 0.00539 to 0.01167–0.01258. Both exceeded the authors’ 0.01 threshold. All 15 categories displayed in Figure 6F remained below 0.00190. In the companion low-WFDC2 analysis, 29 of 120 named supporting genes appeared in neither published cluster. All 29 were present in the short input and fell below its top 500. Their provenance remains unclear. These reconstructions concern the cell-line analysis and its supplementary pathways. The study’s patient outcomes were outside the comparison. [Historical annotations, alternative mappings and numerical controls](../analysis/citation-trace/ovarian/README.md)

**Figure 3. Adjusted probabilities for two supplementary pathways before and after full-matrix selection.** Points mark the published values. Bars span the compatible inputs and expression filters. The dashed line marks the authors’ 0.01 cutoff. [All terms and sensitivity results](../analysis/citation-trace/ovarian/annotation-results.json)

![Pathway probabilities in the published and reconstructed gene selections.](figures/pathway-sensitivity.svg)

**Published associations absent from the shared lists.** In a cattle genetics study, tables listing the identified markers ended at 65,536 rows on chromosomes 12 and 5, respectively. Together they omitted 31 of the 36 markers in the main milk-fat association table, including all 20 on chromosome 14. A companion table reproduced the chromosome, position and identifier of all 36 markers and all 58 pairs of raw and adjusted probabilities at their printed precision. A reader using the two marker lists could recover only five of the reported markers. The associations have independent documentary support within the same deposit. [Ibeagha-Awemu et al., Table 2](https://doi.org/10.1038/srep31109) · [Source comparison](../analysis/result-impact/README.md)

In cotton, Li et al. reported 125 phenotyped plants with a particular homozygous genotype. The 256-column sheet contains 75. Its 253 surviving calls agree with a companion genotype file. Joining that file with the phenotypes for 355 accessions recovers exactly 125. In a pear study, companion files reproduced the reported direction and number of expression changes in three contrasts (1,978, 1,024 and 3,468). Each contained identifiers past the annotation sheet’s last entry. In an insect barcode study, the public alignment reproduced all 678,810 surviving distances to three decimal places. It also reproduced positive mean distances for 29 named species whose identified specimens had no within-species pair in the spreadsheet. Two further figure checks found a highlighted song-sparrow contig and five plotted RNA-labeling conditions absent from the corresponding source sheets. [Cotton study](https://doi.org/10.1111/pbi.13446) · [Pear study](https://doi.org/10.1186/1471-2164-13-700) · [Midge study](https://doi.org/10.1371/journal.pone.0138993) · [Eight comparisons and their limits](../analysis/result-impact/README.md)

In an enzyme-modeling study, a companion table accounts for all 139,505 candidate descriptors. The two short rankings retain the same 65,535 scores and omit every descriptor below 0.30. All three published selection cutoffs lie above the last retained score of 0.33. Applying them reproduces the Results counts of 1,875, 6,198 and 19,764. The Discussion gives 6,188 with a strict cutoff above 0.45. Applying that strict rule to the deposited scores gives 4,890. The lists preserve these three selections even though they omit over half the candidates. We did not re-estimate the fitted models. [Kumar and Kulkarni](https://doi.org/10.1038/s41598-017-06625-x) · [Descriptor comparison](../analysis/result-impact/README.md)

**A sensitivity check on prevalence.** Both file readers flagged a 256-column table of insect cuticular hydrocarbons because its last chemical class occupied a single column. The table headers account for all 237 reported structural isomers, with exact agreement in each of six classes. The terminal class occurred in three species and the authors described its exclusion from the isomer analysis. Removing this case gives 88/51,669 (0.170%) and a projected 826 articles (95% sampling interval 672–1,007). Requiring reader agreement and removing it gives 78 and a projected 732 (587–904). [Kather and Martin](https://doi.org/10.1007/s10886-015-0631-5) · [All four estimates](../analysis/result-impact/sensitivity.tsv)

**Sensitivity of a recalculation.** In a childhood insulin-resistance study, the authors’ code pooled 7,284,429 tests. The public CSV contains 1,048,575 records. Using the stored adjusted probabilities reproduces 162 significant associations before control exclusion and the reported 120 sites afterward. Applying the same multiple-testing procedure only to the retained raw probabilities would yield 107,516 significant associations before control exclusion. The larger count describes a reconstruction a reader could obtain from the partial file. The authors reported the result of the broader adjustment. [Anguita-Ruiz et al.](https://doi.org/10.1186/s12933-026-03101-7) · [Calculation and assumptions](../analysis/exhibits/README.md)

**Table 3. Other file comparisons in the units used by the source studies.** Each row identifies what the public attachment supplies and how far the comparison resolves its role in the analysis.

| Article and table | What survives | Comparison and interpretation |
|---|---|---|
| [Apple linkage maps, File S3](https://pmc.ncbi.nlm.nih.gov/articles/PMC5120355/) | On each of 17 map sheets, 254 maternal offspring columns from six families follow the identifier columns. | The file legend describes 1,586 offspring from 21 families. Companion File S2 reproduces 19 of 21 published family marker totals, including 13 for families absent from S3. The evidence reaches Table 2b. |
| [School survey, student workbook](https://pmc.ncbi.nlm.nih.gov/articles/PMC12574892/) | 16,383 student records from three country/economy codes, after one heading. | The article reports 22,501 Spanish students. Spain has no record in this file. The paper’s descriptive population extends beyond it. The mediation model’s execution input remains unknown. |
| [Clinical expression assay, Figure 2a](https://pmc.ncbi.nlm.nih.gov/articles/PMC12170858/) | 16,381 distinct genes on a sheet ending at column 16,384. | Four companion sheets list 20,060 distinct genes. The 3,679 additional names sort after the last one in the affected sheet. Their paired Figure 2a measurements cannot be recovered from names alone. |
| [Genome-wide guide screen, Dataset 2](https://pmc.ncbi.nlm.nih.gov/articles/PMC12209463/) | 65,535 guide-level records after the header. The list stops after the last guide for TMEM143. | The paper describes 75,942 guides, a difference of 10,407 if both lists cover the same library. The second reader left this case undetermined. The paper’s library count does not identify the input to its statistical test. |

### Reuse in citing publications

The citation search returned 2,754 distinct indexed records and 2,755 links to four source studies. We screened 1,341 accessible full texts. None of 24 contexts flagged by a file, accession or table reference established that a later calculation imported the shortened spreadsheet. Three identifiable downstream analyses used information a reader could also verify through broader sources. [Citation coverage and dispositions](../analysis/citation-trace/README.md)

In SPARK-X, 57,584 of 103,602 spatial locations carried one of 25 cell-type labels absent from the published reference spreadsheet. The later team’s archived assignments preserved those labels. For plasmaCHORD, all 1,418 variant-origin labels matched unique records in a separate source workbook, including 1,190 on chromosomes absent from the shorter file. In a dental-plaque study, the authors identified an earlier count matrix that reproduced their five leading genus abundances. Substituting the short spreadsheet changed all five estimates while preserving their order. Among all 12 indexed records citing the ovarian study, none identified the affected 500-gene set as an input. [Spatial analysis](../analysis/citation-trace/spatial/README.md) · [Plasma study](../analysis/citation-trace/plasma/README.md) · [Plaque study](../analysis/citation-trace/oral/README.md) · [Ovarian citing contexts](../analysis/citation-trace/ovarian/citing-studies.tsv)

### Distribution by worksheet capacity and publication period

Seventy-two papers met file criteria at a legacy dimension and 17 at a current dimension. Within the legacy group, 34 reached row 65,536, 28 reached column 256 and 11 reached row 16,384. One paper reached two legacy limits. Within the current group, 14 reached row 1,048,576 and four reached column 16,384. One paper reached both current limits. Five of the 34 legacy-row cases were deposited as XLSX, as were eight of the 28 legacy-column cases. Thus the deposited extension and the observed boundary identify different properties. Neither determines the program or software version used for the original export. [Counts by signature and deposited format](../analysis/result-impact/formats.tsv)

**Figure 4. File-screen positives per thousand articles with a measurable table, by publication period.** The four periods contain 16/3,205, 18/7,540, 17/15,525 and 33/24,186 cases. The comparison omits 380 measured articles dated 2000–2008 and 833 without a parsable publication year, including five positive cases. The last period ends on 30 November 2026. [Year and denominator data](../analysis/periods.tsv)

![Probable losses per thousand articles with a measurable table, by period.](figures/periods.svg)

The observed rate fell from 4.99 per thousand in 2009–2014 to 1.10 in 2019–2022. It was 1.36 per thousand in 2023–2026, when 20 papers still reached a legacy boundary and 13 reached a current one. The comparable literature on gene-name conversion addresses a different error, the replacement of gene symbols by dates in surviving cells. Ziemann et al. reported conversion in 19.6% of papers with Excel gene lists in selected journals. Abeysooriya et al. reported 30.9% for 2014–2020 using a broader genomics sample and manual verification. Our gene-column screen found 19.7% for 2015 and 779/2,910 (26.8%) for 2015–2020. The eligibility rules and periods differ. [Ziemann et al.](https://doi.org/10.1186/s13059-016-1044-7) · [Abeysooriya et al.](https://doi.org/10.1371/journal.pcbi.1008984) · [Year-specific comparisons](../data/screen/gene-date-by-year.tsv)

## Discussion

A worksheet limit can affect the result itself and the evidence available to the next investigator. For the ovarian-cancer heatmap, restoring the omitted genes changed 11.2% of the selected profiles and the threshold decisions for two supplementary pathways. For the cattle associations and the cotton genotype count, a second file corroborated the published result and exposed the material missing from the named source table. In the methylation study, a fresh adjustment on the deposited probabilities would greatly inflate the discovery count. A correction to the supplement, a reanalysis of a figure and a warning about reuse address different failures. The choice depends on tracing a specified result to its data.

The correction search identified 2,222 distinct records. We obtained searchable notice text for 731 records, including 652 PMC texts, 58 publisher bodies and 21 indexed abstracts. For 161 records we could not recover the relevant notice text. Two notices explicitly located missing data at row 65,536. A third, the Genographic Project correction, named an incomplete dataset without stating its dimensions. Its 16,407-row workbook and the 21,168-row replacement have identical first 16,384 rows and identical final 23 rows. The replacement inserts 4,761 distinct records between these blocks. An endpoint screen would miss this documented loss. Other notices described shortened supplementary files, a table clipped in publication or loss during file transfer without identifying a worksheet limit. The three corrections give a documented minimum in the searches performed. The sampling estimate of 836 applies to detectable file patterns in the dated PMC inventory. The consequences of these patterns cannot be projected to a count of erroneous conclusions. [Genographic Project correction](https://doi.org/10.1371/journal.pgen.0030169) · [Correction search and paired files](../analysis/corrections/README.md)

### Limitations

Several processes affect ascertainment. A table edited after truncation may end at an ordinary size. Losses outside eligible formats and inaccessible files escape detection. In the other direction, exact instrument lengths and intentionally short groups can resemble data loss. For the legacy-row stratum, verified endpoints retained 21/32 development cases and 13/36 held cases. Restricting the legacy-column analysis to rules specified in advance approximately halves its projection. The additional model reader agreed with the primary reading in 12/19 cases, including 10/17 fully masked cases. Nine indeterminate article–limit records had a larger count stated in the article, and one had a larger derived count. These discrepancies alone could not identify a missing record. No human has independently adjudicated the full ledger. [Alternative readings](../review/independent-read.tsv) · [Article scope comparisons](../data/article-counts.tsv) · [Human review worksheet](../review/human-worksheet.tsv)

The result-level search favors papers with archived inputs, informative captions or surviving code. We could inspect public article text and file structure for the full cohort. Detailed numerical replays were possible for a subset, and some reproduced an output without recovering the authors’ execution environment. The citation search also misses uncited use and private transfers. For 1,336 citation links we had no recorded PMC identifier, and 78 PMC records yielded no full XML through the Open Archives route. A conclusion about any individual article extends only to the outcome and source version tested.

### Implications for deposit and reuse

Researchers using Excel 97–2003 can remove its 65,536-row and 256-column constraints by upgrading the workflow and saving in a current format. Current Excel still enforces a finite grid, and 17 papers in this sample reached one of its dimensions. For scientific tables, export directly from the analysis to CSV, TSV or a typed columnar format such as Parquet. Read back the distributed file and compare its dimensions, observation identifiers and group counts with the object used for the result. A deposited manifest can state the expected number of records, the unit and a checksum. Journals and repositories can use a boundary hit to request those counts, then verify that both services distribute the same bytes after a correction. [Microsoft worksheet limits](https://support.microsoft.com/en-us/excel/excel-specifications-and-limits) · [Correction exhibits](../analysis/exhibits/README.md)

## Availability and contributions

Hraness publishes this working paper, its audit tables and its reproduction code in one public repository. Claude sessions performed the initial file classifications. Codex sessions verified extents, assessed the 16,384-row stratum, traced source and citing articles, and performed the numerical comparisons. Independent human adjudication and journal peer review remain outstanding. Hraness releases its code under MIT and its paper, figures and audit tables under CC BY 4.0. Source articles and third-party files retain their own terms. [Source repository](https://github.com/hraness/spreadsheet-limits) · [Reproduction instructions](../README.md) · [Versioned working paper](https://github.com/hraness/spreadsheet-limits/releases/tag/v0.3.0)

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
