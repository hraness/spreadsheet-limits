# When published data stop at a spreadsheet limit

*Missing records, reproducibility and data reuse in one million PubMed Central articles*

**Hraness · Working paper v0.2.0 · 2 December 2026**

## Abstract

The genes in a published ovarian-cancer heatmap were selected from a matrix that stopped at a spreadsheet boundary. Restoring the full candidate matrix replaced 56 of 500 profiles. In controlled reconstructions, two biological processes reported as significant in the supplement, including response to estrogen, crossed above the 0.01 threshold in the authors’ public enrichment code. All 15 categories displayed in the corresponding figure remained below it. We asked how often biomedical supplements end with evidence of missing records at a spreadsheet limit, which scientific results depend on those records, and which data reach later investigators. We drew one million articles at random from a dated PubMed Central inventory of 9,389,374. Among 51,669 articles with measurable tables, 89 showed probable loss at a verified boundary (0.172%, approximately one in 581). Two file readers agreed in 79. We then followed the three most-cited affected studies into later research. In one spatial-transcriptomics analysis, 57,584 of 103,602 locations carried cell-type labels absent from the published reference spreadsheet. In another study, all 1,418 plasma variant labels could be reconstructed from a separate source. A worksheet limit can alter a reported feature set and the statistical support for individual biological interpretations. A separate deposit can preserve the evidence a later study uses. Distinguishing these outcomes requires tracing a file into a named result.

## Introduction

Supplementary data carry much of the evidence for a scientific claim. A paper may report the number of genes tested, while its supplement supplies the individual probabilities needed for a meta-analysis. A reference atlas may describe dozens of cell types, while a spreadsheet supplies the profiles needed to recognize them in another tissue section. In both settings a file can open normally, contain hundreds of thousands of plausible values and end before its final observation.

A worksheet has a last address whether or not an experiment has a last record there. Excel 5 and 95 allowed 16,384 rows. Excel 97–2003 allowed 65,536 rows and 256 columns. The format introduced with Excel 2007 allows 1,048,576 rows and 16,384 columns. A header consumes one of those rows. A larger table passed through a worksheet can lose its tail, and saving the result as CSV can carry that loss into a format with no worksheet limit. The shape of a file can identify a place to investigate. An interrupted group, a count in a companion file or a matched calculation can identify what is missing. [Historical specification](https://ftp.zx.net.nz/pub/archive/ftp.microsoft.com/MISC/KB/en-us/179/824.HTM) · [Legacy compatibility](https://support.microsoft.com/en-us/excel/worksheet-compatibility-issues) · [Current specification](https://support.microsoft.com/en-us/excel/excel-specifications-and-limits)

The consequences of a constrained transfer are well documented in particular incidents. In England in 2020, 15,841 positive COVID-19 case records reached contact tracing late after an XLS transfer exceeded its 65,536-row capacity. In scientific publishing, Farshidfar et al. and Leung et al. issued corrections to shortened supplementary files. Searches in PMC and Europe PMC identified these individual corrections and retrieved no prior archive-wide prevalence survey under the recorded queries. We examined file endings, published results and citing calculations within the same study. Each answers a different question about scientific reliability. [England study](https://doi.org/10.1073/pnas.2100814118) · [Melanoma correction](https://doi.org/10.1038/s41467-022-30446-w) · [Microbiome erratum](https://doi.org/10.1038/srep21355) · [Search record](../data/provenance/literature-search.tsv)

## Methods

### Sampling and file measurement

We sampled one million distinct articles without replacement from the 30 November 2026 public PMC inventory. The inventory includes open-access papers and author manuscripts. We retained the highest available version of each PMC identifier, sorted the identifiers and applied a fixed random seed (20261201). Reconstruction from the 11 inventory partitions reproduces the digest of the complete draw. We read unarchived supplementary XLS, XLSX, CSV, TSV and TXT files up to 300 MB. Six articles lacked retrievable metadata. Of 51,948 articles listing an eligible attachment, 51,669 yielded at least one measurable table. [Dated inventory](../data/provenance/inventory.json) · [Sampled identifiers and versions](../data/provenance/sample.tsv.gz) · [Screening totals](../data/screen/sheet-limit-denominators.tsv)

| Study population | Count |
|---|---:|
| Distinct articles in the PMC inventory | 9,389,374 |
| Articles sampled | 1,000,000 |
| Articles with retrievable metadata | 999,994 |
| Articles listing an eligible attachment | 51,948 |
| Articles with at least one measurable table | 51,669 |
| Worksheets and text tables measured | 493,421 |
| Distinct articles retained for file review | 244 |

The measured tables comprised 35,526 XLS worksheets, 445,264 XLSX worksheets and 12,631 text files. Thirty-one attachments exceeded the download ceiling, and 1,114 Excel files could not be read. Tables inside compressed archives or PDFs and files available only from external repositories were outside the sampling procedure. An article with a readable attachment could also have an unreadable one.

We located candidate boundaries using stored worksheet dimensions and text-file line counts. We then examined populated cells, including neighboring and hidden sheets. A sparse-edge filter removed 34 modern-limit candidates, and two apparent row endings disappeared on remeasurement. For verification at 65,536 rows, we independently parsed all 315 comparison worksheets in the selected window. For all 92 articles flagged by the primary file reader, we hashed the 122 matched source files and remeasured 207 worksheet or text-file boundaries. For XLSX we traversed stored cells beyond the declared rectangle. For XLS we inspected typed cell values. The distinction matters when a file declares a smaller rectangle than it actually stores. [Measurements](../data/provenance/remeasurements.tsv) · [Window controls](../data/provenance/legacy-window.tsv) · [File receipts](../data/provenance/files.tsv)

### Classification and estimation

A probable loss required affirmative evidence inside the files, such as an interrupted series, a missing group in a repeated design or a shorter list than an internal count required. An identifiable continuation on another sheet or in another file counted as a continuation. A formula or repeated label deliberately extended to the edge counted as a fill. A file compatible with multiple explanations remained undetermined. A complete instrument spectrum, for example, can contain exactly 65,536 measurements. Readers recorded the strongest class for each article and limit. A paper could qualify at several limits and entered the aggregate numerator once. Article text supplied a separate scope check. [Reader decisions](../data/judgments.tsv) · [Protocol and decision rules](../review/protocol.md)

Two separate Claude sessions read the file evidence. The primary reader reviewed all 244 articles. The second reviewed 190, including all 92 primary positives. At the modern limits, the second reader saw all 17 positives and 17 of the other 71 articles. Seven legacy-column cases were described in material accessible to that reader. An additional Codex reading covered all 19 cases in the 16,384-row stratum. Two of its packets exposed an automated label. The remaining 17 masked it. These are model-assisted judgments, and correlated errors remain possible. Numerical source checks provide an independent test for specific cases. [Cross-model readings](../review/independent-read.tsv) · [Masking conditions](../review/independent-method.txt)

For the 65,536-row test, decision rules were developed on 32 articles and held fixed for another 36. Four rules for legacy columns were added during inspection. The old 16,384-row signature arose during exploration. For each verified article count we calculated prevalence among measurable articles and projected to the dated inventory using the sampling fraction, 1,000,000 / 9,389,374. We inverted the two-sided hypergeometric tails for a 95% sampling interval. Classification, archive coverage and inaccessible files are separate sources of uncertainty. [Estimation code](../scripts/analyze.py) · [Numerical estimates](../analysis/estimates.tsv)

### Tracing a result across publications

We examined the role of a table in its paper, then looked for a named calculation with an independently accessible input or output. Appropriate evidence included a dated expression matrix, ordered identifiers, an executed notebook, adjusted probabilities, figure coordinates or a correction naming the affected file. A larger dataset somewhere in the same project was sufficient to establish broader availability. Establishing which data entered a particular calculation required an additional numerical or documentary link.

We selected the three supported cases with the highest dated OpenAlex counts and the ovarian-cancer case with a reproducible restricted input. We enumerated incoming citations from OpenAlex and Europe PMC, joined records by persistent identifiers, and searched accessible JATS text for references to the source study, its files, panels and accessions. We read flagged passages in context, inspected the later authors’ methods and located archived inputs or results where available. The two indexes returned 2,754 distinct indexed records and 2,755 source-to-citer links. We screened 1,341 full-text XML articles, flagged 24 source–citer pairs by a filename, accession or nearby table or panel mention, and traced additional uses through methods and code. There were 1,336 edges without a recorded PMC identifier. Seventy-eight PMC records did not provide full XML in the Open Archives format. An online supplement, a cited result and a file used as a model input were tracked separately. For selected calculations we required an intact control or a published number that the reconstruction could recover. The four cases were chosen for reach or informative evidence. They cannot estimate the frequency of downstream errors in the other 85 studies. [Citation search, coverage and replays](../analysis/citation-trace/README.md)

## Results

### A concentration at the last permitted row

At row 65,536, 113 measured tables ended with a populated record. The 100 lengths on either side accounted for 130 tables in total, a mean of 0.65 per length. Thus the legacy limit occurred about 174 times as often as an average neighboring length. At 65,537 and 65,538 there were 46 and 41 tables, respectively. Headers over fixed-length instrument recordings provide one reason for those nearby peaks. Of the 113 tables at the limit, 84 were XLS and 29 XLSX. The newer format has room for another 983,040 rows.

**Figure 1. Table endings near the legacy row limit.** The detail panel expands the region around 65,536. Bars count tables with a last populated row at the indicated position. [Figure data](../analysis/pileup.tsv)

![Distribution of populated table endings around 65,536 rows.](figures/boundary.svg)

**Table 1. Frequency of table dimensions at spreadsheet limits.** The comparator is the mean number of tables per neighboring size. The two legacy XLS extent measurements can include formatting-only cells. Other worksheet rows use populated extents. The modern text-file measure counts physical lines. [Legacy measurements](../data/screen/column-limit-summary.txt) · [Modern measurements](../data/screen/modern-limit-summary.txt)

| Size and measurement | At boundary | Mean nearby | Comparison sizes |
|---|---:|---:|---|
| Row 65,536, across measured formats | 113 | 0.65 | 100 below and 100 above |
| Column 256, XLS recorded extent | 117 | 1.50 | 100 below |
| Row 16,384, XLS recorded extent | 26 | 0.04 | 200 below |
| Row 16,384, XLSX | 6 | 0.92 | 200 below |
| Row 1,048,576, XLSX or physical text lines | 82 | 0.19 | 100 below |
| Column 16,384, XLSX | 64 | 0.46 | 100 below |

The modern row result includes 77 XLSX sheets and five CSV files. All 64 modern column-limit cases are XLSX sheets. Remeasurement also found a CSV with 65,536 physical lines and just 98 populated records. In three primary-positive papers, full XML traversal recovered 254,099 substantive rows beyond the declared endpoint on four worksheets. Two of those sheets held paired maize measurements. Reading past the declared edge recovered pairs for all 39,634 genes. We excluded the three papers from the loss estimates. [Source-cell checks](../analysis/reader-errors/README.md)

### Prevalence, role and reach

The file review produced 248 article–limit judgments for 244 distinct papers. The primary reader recorded 93 probable losses, 84 undetermined cases, 60 deliberate fills and 11 continuations. One paper appeared among the probable losses at two limits. Independent boundary checks left **89 affected articles among 51,669 with measurable tables** (0.172%, about one in 581). Both file readers identified probable loss at the same verified limit in 79 articles (0.153%, about one in 654). Among the 244 papers selected for review, 89 qualified (36.5%).

**Table 2. Verified-boundary cases and projection to the dated inventory of 9,389,374 articles.** Counts across individual limits overlap. Parentheses give 95% sampling intervals. Disagreement between readers changes the definition of the numerator. [Underlying estimates](../analysis/estimates.tsv)

| Format limit | Reviewed | First reader | Projected articles | Both readers | Projected articles |
|---|---:|---:|---:|---:|---:|
| 65,536 rows, legacy | 68 | 34 | 319 (226–439) | 28 | 263 (180–373) |
| 256 columns, legacy | 73 | 28 | 263 (180–373) | 27 | 254 (172–362) |
| 16,384 rows, earlier legacy format | 19 | 11 | 103 (54–180) | 10 | 94 (48–168) |
| 1,048,576 rows or 16,384 columns, current format | 88 | 17 | 160 (97–250) | 15 | 141 (82–227) |
| **Any tested limit** | **244** | **89** | **836 (680–1,017)** | **79** | **742 (596–914)** |

**Figure 2. Projected article counts by format limit.** Circles use the primary reading and squares use agreement between the two file readers. Both require independent verification of the file endpoint. [Figure data](../analysis/estimates.tsv)

![Archive projections under both reading rules and their sampling intervals.](figures/projection.svg)

Of the 89 supported cases, 35 involved core data, 45 the evidence for a particular result, eight a reference resource and one ancillary material. Eighteen source papers had at least 100 citations. Across all 89, the sum of the OpenAlex counts was 6,913 on 2 December 2026. A later work can contribute to more than one count. The inventory ranks cases by evidence that the restriction reached a calculation, then by the table’s role and the source paper’s citation count. Citation rank alone puts Vickovic et al. (1,263), Razavi et al. (893) and Eren et al. (670) first. [Role judgments](../data/role-review.tsv) · [Dated citation counts](../data/provenance/citations.tsv) · [Ranked papers](https://hraness.github.io/spreadsheet-limits/most-cited.html)

### A heatmap that changes when the missing genes return

James et al. compared expression profiles across five high-WFDC2 and five low-WFDC2 ovarian-cancer cell lines. Their supplement identifies Table S5 as the expression input and Table S6 as the clustering output. S5 contains the first 16,383 genes, in order, from a DepMap release of 19,177. Its 393,192 values across 24 cell lines agree with the corresponding upstream values. Selecting the 500 most variable profiles within this prefix recovers every published heatmap profile. Refitting the two clusters from their published centroids recovers all 500 memberships. Applying the same feature-selection rule across the full release replaces **56 of 500 profiles (11.2%)**. Requiring positive expression in five or six lines still leaves 54 published profiles outside the full-matrix selection. The difference concerns the genes chosen for the panel. [James et al.](https://doi.org/10.1007/s12032-022-01665-4) · [DepMap 21Q4](https://doi.org/10.6084/m9.figshare.16924132.v1) · [Selection replay](../analysis/figure-traces/README.md)

The paper uses those clusters to interpret extracellular-matrix and epidermal biology. The supporting gene lists expose a second break in the chain. Using the authors’ stated historical annotation release to map the stable Ensembl identifiers in Table S6, we found all 116 named supporting genes from the high-WFDC2 pathway table in its reported cluster. In the low-WFDC2 table, only 91 of 120 appeared in the reported cluster. The other 29 appeared in neither cluster. Sixty-four of 84 low-WFDC2 terms included at least one such gene, including two of the 13 listed for tissue remodeling. All 16 listed for extracellular matrix organization were accounted for. The printed counts reproduce all 116 unadjusted enrichment probabilities across the two tables. All 29 untraced genes are present in the deposited expression input, below its top 500 by variance. The worksheet cutoff cannot account for their absence from the published cluster list. The exact input used for the low-WFDC2 enrichment remains unresolved. This prevents a faithful reconstruction of that panel from the identified cluster, while leaving the separate patient-tumor analyses outside the scope of this finding. [Pathway comparison, mapping and controls](../analysis/citation-trace/ovarian/README.md)

A historical annotation comparison exposed another difference between the tumor and cell-line analyses. The Bioconductor release named in Methods (org.Hs.eg.db 3.11.4) reproduces all 169 background fractions in the tumor tables. Release 3.14.0 reproduces all 116 background fractions in the cell-line tables, including the universe of 18,723 annotated genes. For the high-WFDC2 cluster, a first-token symbol mapping yielded 258 annotated genes, while S8 reports 257. We enumerated all 142 one-gene omissions compatible with its named hits. Sixty-five reproduced all 32 printed raw and Benjamini–Hochberg adjusted probabilities across 3,269 eligible terms. The published numbers cannot distinguish these 65 inputs. [Historical annotations, exact controls and output](../analysis/citation-trace/ovarian/annotation-results.json)

Restoring the full expression matrix changes a decision about two of those 32 processes. **Response to estrogen** loses one supporting gene (seven to six). Its adjusted P rises from 0.00539 to 0.01966–0.02115. **Negative regulation of hydrolase activity** also loses one (16 to 15). Its adjusted P rises from 0.00539 to 0.01167–0.01258. Both exceed the 0.01 threshold specified in the authors’ public enrichment script in every compatible reconstruction under all three expression filters. We held the symbol rule and centroid initialization fixed and carried each compatible omission forward when the gene remained present. All 15 categories displayed in Figure 6F stayed below 0.00190, including epidermis development. The changed decisions concern the supplementary S8 results. They do not overturn the figure’s principal enrichment pattern.

**Figure 3. Two published pathway decisions change under full-matrix feature selection.** Dots give the study’s adjusted probabilities. Bars span the 65 compatible one-gene omissions and three expression-filter settings on the larger matrix. These are sensitivity ranges. The dashed line marks the reported 0.01 cutoff. [Figure data and full set of terms](../analysis/citation-trace/ovarian/annotation-results.json)

![Published and full-matrix adjusted probabilities for response to estrogen and negative regulation of hydrolase activity relative to the 0.01 threshold.](figures/pathway-sensitivity.svg)

### Where the data went next

Among the 24 filename, archive or table candidates, 17 pointed to a different source of data and seven to the citing article’s own table. None established that the citing calculation imported the deficient spreadsheet. Three numerical replays show which data actually account for the reported results. [Adjudicated passage locators](../analysis/citation-trace/context-review.tsv)

**Spatial transcriptomics.** Vickovic et al.’s HDST Supplementary Table 4 lacks every reference row for 25 of 63 cell types. Its companion assignment table nevertheless assigns 16,632 observations to these 25 types. Zhu, Sun and Zhou later used the original cell-type assignments as covariates in SPARK-X. We joined the labels in their archived analysis to the cells’ expression counts and reproduced the published dimensions of 17,121 genes and 103,602 locations. Of these locations, **57,584 (55.6%) belonged to the 25 types absent from the published reference**. Recomputing false discovery estimates from the archived model and permutation scores recovered 36 adjusted and 66 unadjusted discoveries, with 35 shared. This is observed downstream dependence on information that the reference spreadsheet cannot supply. The assignments themselves survived in a broader source. [Vickovic et al.](https://doi.org/10.1038/s41592-019-0548-y) · [SPARK-X](https://doi.org/10.1186/s13059-021-02404-0) · [Source files and replay](../analysis/citation-trace/spatial/README.md)

**Plasma variant origins.** Razavi et al.’s Extended Data Figure 3c/d workbook ends within the coordinates for four chromosomes. A later plasmaCHORD validation reported calls from the Razavi cohort. All **1,418 of 1,418** downstream calls matched unique records in the separate Figure 4e source under normalized variant representation. Every blood or tumor origin label agreed (911 blood, 507 tumor). Of these calls, 1,190 lie on chromosomes absent from the short Figure 3c/d sheet. The downstream code names the Figure 4 workbook for participant metadata. Its processed variant input does not record the earlier extraction step. A broader source therefore reconstructs the validation labels, and the truncated Figure 3 file cannot by itself supply them. [Razavi et al.](https://doi.org/10.1038/s41591-019-0652-7) · [plasmaCHORD validation](https://pmc.ncbi.nlm.nih.gov/articles/PMC13133610/) · [Concordance replay](../analysis/citation-trace/plasma/README.md)

**Oral microbiome composition.** One of Eren et al.’s matrices retains 255 of 385 oligotype columns. The earlier integer observation matrix recovers all 1,332 oral sample profiles on their shared columns and all 385 feature totals, including 95,961 reads in the 130 missing columns. Utter et al. explicitly identify the earlier dataset as their source for a plaque comparison. Averaging within-sample percentages across 148 plaque samples recovers their five leading genus means to numerical precision. Pooling reads first fails this control. Substitution of the short table changes all five means, with a maximum difference of 0.358 percentage points. Their order survives. In a separate richness analysis at matched read depth, the cap costs 10.65 observed oligotypes per sample on average and changes which oral site ranks second. This last comparison measures sensitivity to the available file. The later article’s reported abundance estimates can be reconstructed from the broader source. [Eren et al.](https://doi.org/10.1038/ismej.2014.195) · [Utter et al.](https://doi.org/10.3389/fmicb.2016.00564) · [Integer-matrix replay](../analysis/citation-trace/oral/README.md)

### A statistical decision that depends on the file

Anguita-Ruiz et al. tested 809,381 methylation sites in nine contrasts. The authors’ R script pools 7,284,429 tests for false discovery rate adjustment. The public CSV stops after 1,048,575 records, nearly all ordered by raw probability. The stored adjusted values corroborate the larger test family. Applying the paper’s control exclusion to those values recovers its reported 120 distinct sites. Before that exclusion, 162 associations pass the stored 0.05 threshold. A reuser who recalculates Benjamini–Hochberg adjustment on the 1,048,568 surviving valid probabilities obtains **107,516**. Both numbers refer to associations before control exclusion. Selecting the small probabilities and losing their comparison set changes the statistical question. We verified the published count and the consequence of the hypothetical reanalysis. [Study](https://doi.org/10.1186/s12933-026-03101-7) · [Authors’ code](https://github.com/AlvaroTorresMartos/EWAS_IR/blob/b307df086f3c2bae7f9854a2661b9efa234ab60f/scripts/1_DNA_methylation_analysis_IR/7_global_FDR.R#L126-L135) · [Calculation and source hashes](../analysis/exhibits/README.md)

### What a reader can recover

Across the 89 supported cases, a restricted input was supported for one named analysis. Eight papers supplied evidence that a particular analysis or plotted output extended beyond the public table. In one more, a broader source was available and the analysis input remained unclear. In 79, the available evidence left the stage of loss unresolved. These categories apply to the source paper. The downstream replays above concern separate publications. All 12 indexed records citing James et al. were read in full, including two versions of one work. None named the affected 500-gene set, its tables or a result unique to those panels. Two cited extracellular-matrix biology broadly enough to leave the source panel uncertain. [Passage-by-passage adjudication](../analysis/citation-trace/ovarian/citing-studies.tsv)

**Table 3. Four comparisons in the units of the source paper.** An article’s stated count can establish a difference in scope. Identifying what went into a model requires a link to that result.

| Article and table | What survives | Comparison and interpretation |
|---|---|---|
| [Apple linkage maps, File S3](https://pmc.ncbi.nlm.nih.gov/articles/PMC5120355/) | On each of 17 map sheets, 254 maternal offspring columns from six families follow the identifier columns. | The file legend describes 1,586 offspring from 21 families. Companion File S2 reproduces 19 of 21 published family marker totals, including 13 for families absent from S3. The evidence reaches Table 2b. |
| [School survey, student workbook](https://pmc.ncbi.nlm.nih.gov/articles/PMC12574892/) | 16,383 student records from three country/economy codes, after one heading. | The article reports 22,501 Spanish students. Spain has no record in this file. The paper’s descriptive population extends beyond it. The mediation model’s execution input remains unknown. |
| [Clinical expression assay, Figure 2a](https://pmc.ncbi.nlm.nih.gov/articles/PMC12170858/) | 16,381 distinct genes on a sheet ending at column 16,384. | Four companion sheets list 20,060 distinct genes. The 3,679 additional names sort after the last one in the affected sheet. Their paired Figure 2a measurements cannot be recovered from names alone. |
| [Genome-wide guide screen, Dataset 2](https://pmc.ncbi.nlm.nih.gov/articles/PMC12209463/) | 65,535 guide-level records after the header. The list stops after the last guide for TMEM143. | The paper describes 75,942 guides, a difference of 10,407 if both lists cover the same library. The second reader left this case undetermined. The paper’s library count does not identify the input to its statistical test. |

Additional comparisons locate the restriction in a displayed output. A skin-microbiome heatmap shows 300 positions in its older group, 47 more than the appendix supplies. A saved reef-fish figure object holds 6,532,000 prediction rows. The coordinates and draw indices for all 1,048,575 deposited rows agree with it. In a diet trial, an independent archive covers nine visits for 65 of the 69 participants represented in the short workbook. Evidence about the fitted trial model remains unavailable. Two external correction controls identify the distribution stage directly. In one, the journal’s corrected supplement contains a net 85,332 more coefficients than the dated PMC copy. In the other, the corrected melanoma workbook reproduces the stated 122,339 occupied rows. Neither correction enters the sample numerator. [Figure replays](../analysis/figure-traces/README.md) · [Correction and trial exhibits](../analysis/exhibits/README.md)

### Publication period and comparison with gene-name conversion

**Figure 4. Probable losses per thousand measured articles.** The four periods contain 16/3,205, 18/7,540, 17/15,525 and 33/24,186 cases. These comparisons omit 380 measured articles dated 2000–2008 and 833 without a parsable publication year, including five positive cases. The last period ends on 30 November 2026. [Year and denominator data](../analysis/periods.tsv)

![Probable losses per thousand articles with a measured table, by period.](figures/periods.svg)

The rate was 4.99 per thousand in 2009–2014, 1.10 in 2019–2022 and 1.36 in 2023–2026. In the last period, 20 cases occurred at a legacy size and 13 at a current size. The sample establishes persistence into recent publications. Counts by period provide limited precision about a change in trend.

Another spreadsheet failure converts gene symbols into dates, changing a value while preserving its row. Ziemann et al. found it in 19.6% of papers with Excel gene lists in selected journals. Abeysooriya et al., using a broader genomics search and manual verification, reported 30.9% for 2014–2020. Our independent gene-column measure gave 19.7% in 2015 and 779/2,910 (26.8%) across 2015–2020. Within our own eligibility rules the fraction fell from 389/1,603 in 2015–2018 to 952/4,597 in 2024–2026 (24.3% to 20.7%). The relative decline of 14.7% fell below the prespecified 25% criterion. The eligible papers, periods and measurement methods differ across studies. [Ziemann et al.](https://doi.org/10.1186/s13059-016-1044-7) · [Abeysooriya et al.](https://doi.org/10.1371/journal.pcbi.1008984) · [Yearly counts](../data/screen/gene-date-by-year.tsv)

## Discussion

The public record can be incomplete at two different points in the life of a result. In the ovarian-cancer study, the boundary follows the data into feature selection. An investigator with the versioned expression matrix can recover the heatmap from the shorter list and can show which selections change when the full list is restored. Under the reconstructed input rules, two entries in the supplementary pathway table cross above the code’s 0.01 cutoff. The processes displayed in the main figure remain below it in every reconstruction. In the methylation study, the restriction follows the calculation. The stored decisions retain evidence of the larger family of tests, but the public list invites a recalculation with radically different results. Both files display an ordinary rectangle of values. Only their relationship to a calculation tells a reader which problem they face.

The three most-cited studies show how scientific claims travel when a public attachment is incomplete. More than half the analyzed locations in a later spatial study carry categories invisible in the deposited reference. Every one of 1,418 variant labels in a later plasma study agrees with a separate source. The oral study’s later genus estimates identify an earlier count matrix precise enough to reproduce them. These are documented routes by which missing information mattered and, in each case, broader data survived. A bibliography alone would give all three routes the same appearance. For other readers, the incomplete public attachment may be the easiest file to find.

The 89 cases provide a defensible estimate of losses detectable by this procedure. Their consequences vary from a missing paired measurement to a changed set of selected genes. We cannot estimate a count of false papers from them. For 79 of the 89, the public evidence does not resolve whether the restriction occurred before or after analysis. A dated execution input, a figure object or a richer alternate deposit could change an individual judgment. Preserving those records would make the uncertainty answerable.

### Limitations

The chosen signatures miss files later edited to other dimensions, would miss losses imposed by other software, and cannot capture data outside the eligible public attachments. We verified the selected 315 controls around the legacy row limit. A misleading declared dimension could also have kept a file outside that window. Deliberate subsets and exact instrument lengths can resemble truncation. The primary reader called 22/32 development and 15/36 held cases probable near the legacy row limit. Verified endpoints retain 21/32 and 13/36. Restricting the legacy-column calculation to the rules specified in advance approximately halves its projection. An additional model reading agreed with the primary reader on 12/19 classifications, including 10/17 fully masked cases. No human has independently adjudicated the complete ledger. Readers can inspect all 244 decisions, including the 106 distinct articles flagged by any reader and three overturned primary positives. Nine undetermined article–limit records had a larger count stated in the text, and one had a larger derived count. We retained their uncertain file judgments. [Alternative readings](../review/independent-read.tsv) · [Article scope comparisons](../data/article-counts.tsv)

The citation search is bounded by index coverage, accessible text, identifiable references and public analysis artifacts. It can miss reuse via uncited downloads, intervening resources or private files. Several reconstructions recover an output from the archived scores or a compatible source and leave the precise transfer between teams undocumented. Selecting highly cited cases for deeper inspection favors retrievable results. No author or publisher supplied private execution records or verified the classifications.

For a submission with a table at a worksheet limit, an editor can request the expected number of observations, its unit and an export directly from the calculation. After correction, the journal and repository can check that they distribute the same replacement. A file hash identifies the version received. An expected row count and a reproducible link to the figure establish what that version contains.

## Availability and contributions

Hraness publishes the study as a public working paper. Claude research sessions performed file screening and primary classification. Codex sessions verified worksheet extents, read the 16,384-row stratum, traced citing studies and reproduced the selected calculations. The archive draw, reader evidence, inclusion decisions, citation edges, aggregate comparisons and build scripts are versioned with the manuscript. The paper and audit tables use CC BY 4.0 and the code uses MIT. Source studies and original attachments retain their own terms. Independent human adjudication and journal peer review remain outstanding. [Code and data](https://github.com/hraness/spreadsheet-limits) · [Reproduction guide](../README.md) · [Versioned release](https://github.com/hraness/spreadsheet-limits/releases/tag/v0.2.0)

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

Canzoniero et al. (2026). plasmaCHORD: A machine learning approach to distinguish clonal hematopoiesis–derived variants in liquid biopsies from patients with solid tumors. *Clinical Cancer Research*. [DOI](https://doi.org/10.1158/1078-0432.CCR-25-0976)

Utter, Mark Welch and Borisy (2016). Individuality, stability, and variability of the plaque microbiome. *Frontiers in Microbiology*. [DOI](https://doi.org/10.3389/fmicb.2016.00564)

Zhu, Sun and Zhou (2021). SPARK-X: non-parametric modeling enables scalable and robust detection of spatial expression patterns for large spatial transcriptomic studies. *Genome Biology*. [DOI](https://doi.org/10.1186/s13059-021-02404-0)
