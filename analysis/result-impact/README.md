# Which published results extend beyond the deposited table?

Every one of the 89 articles meeting the file-screen criteria has a versioned XML source and a row in the follow-up ledger. Of 548 eligible table attachments, 119 were matched boundary files and 429 were other tables. We verified all 548 against archive digests. Of the 79 articles initially lacking result-level evidence, 49 referred to a matched supplement in a linked paragraph, 41 also cited a figure or table there, 35 mentioned a candidate public accession and 20 mentioned a code repository. A mention can refer to an unrelated dataset or a software package. The ledger records these leads separately from tested findings. [Article-level ledger](follow-up.tsv) · [Article and section locators](cohort.tsv) · [548 file receipts](attachments.tsv)

## Seven source comparisons

| Study and target | Comparison with a published result | Remaining uncertainty |
|---|---|---|
| [Ibeagha-Awemu et al., milk-fat associations](https://doi.org/10.1038/srep31109) | Two marker catalogues end after 65,536 rows, on chromosomes 12 and 5. Table S4a reproduces all 36 marker identifiers, chromosomes and positions in Table 2, and all 58 pairs of raw and adjusted probabilities at their printed precision. The catalogues omit 31 markers, including all 20 on chromosome 14. | These checks trace published associations. They do not refit the genome-wide models. |
| [Li et al., cotton genotypes](https://doi.org/10.1111/pbi.13446) | At rsA05_16453277, all 253 calls in S14 match S15. Joining S15 to the 355 accessions with phenotypes in S20 gives 125 T/T plants, exactly the reported count. Using S14 gives 75. Counting all 436 genotyped accessions gives 156, illustrating why the phenotype cohort matters. | The count identifies coverage of the reported genotype group. The mixed model and height comparison were not re-estimated. |
| [Lin et al., within-species distances](https://doi.org/10.1371/journal.pone.0138993) | For 2,790 specimens there are 3,890,655 unordered pairs. Table S1 contains 678,810 distances. Pairwise deletion of ambiguous positions and the published Kimura two-parameter formula reproduce every retained value to three decimals. Of 56 positive means testable using explicit binomial specimen names, 37 match to within 10⁻¹². For 29, the short table contains no within-group pair among the named specimens. | Other specimens were assigned to groups by the authors. Our literal-name rule could not recover every assignment or every species mean. |
| [Liu et al., pear bud dormancy](https://doi.org/10.1186/1471-2164-13-700) | For three Figure 5 contrasts, the companion tables reproduce the totals (1,978, 1,024 and 3,468) and all six counts by direction. The result lists contain 45, 18 and 85 distinct Unigene identifiers, respectively, sorting after the last identifier in the short annotation sheet. | Counts across contrasts can overlap. We restricted the identifier comparison to the shared Unigene naming system. |
| [Carbeck et al., song sparrow Figure 2](https://doi.org/10.1038/s41467-023-42786-2) | The final plot index in the source sheet is 65,535, within plotted chromosome group 4. Of three contigs highlighted in the caption, contigs 3361 and 1534 have 54 and 3,929 rows, while the chromosome 17 contig 391 has none. The published figure extends through Z. | The figure establishes broader plotted coverage. The total number of missing points remains unknown. |
| [Rücklé et al., Extended Data Figure 2c](https://doi.org/10.1038/s41594-023-00997-7) | The published panel shows two treatments at baseline and at T0–T7. The worksheet has 1,048,575 records in 13 of 18 groups. It ends during the T5 control. The T5 treatment and both groups at T6 and T7 are absent. | The group labels were read from the hashed figure. No individual values or box quantiles were inferred from pixels. |
| [Kather and Martin, isomer catalogue](https://doi.org/10.1007/s10886-015-0631-5) | Both readers flagged the terminal class at column 256. Header counts for the six reported isomer classes are 14, 29, 20, 116, 53 and 5. Their sum of 237 and each component match the paper. The terminal class occurs in three species. | Agreement accounts for the named catalogue. Other missing information cannot be established. Excluding this file-screen positive gives 88 cases. |

Fourteen source papers now have evidence of broader inputs or outputs for a specified result. The ovarian-cancer study supports a restricted input. One study provides a broader upstream source, one accounts for the reported inventory within the short-looking file, and 72 lack evidence to resolve timing. The tests were selected for recoverable evidence. Their yield cannot estimate the prevalence of changed findings. [Machine-readable comparisons](replays.json) · [File-screen sensitivity estimates](sensitivity.tsv) · [Worksheet capacities and file extensions](formats.tsv)

## Reproduction

From the repository root, install the pinned Python packages. The first command below downloads and verifies the public sources for the seven comparisons. The second rebuilds the complete article and attachment inventory, with up to 300 MB per table. On a fresh cache it retrieves about 3.6 GB of tables. The third rebuilds the release ledger from its frozen receipts; it needs no network access.

```sh
python analysis/result-impact/replay.py source-cache/comparisons --download --check
python analysis/result-impact/cohort.py source-cache/cohort --download
python analysis/result-impact/summarize.py
```

All file names, source versions, digests and the seven measurements are available here. The public results contain aggregate comparisons. [Replay source manifest](replay-sources.tsv) · [Comparison code](replay.py) · [Full-cohort code](cohort.py)
