# Which oral microbiome table did the citing paper use?

Utter, Mark Welch and Borisy (2016) cite the minimum entropy decomposition study for a method they applied to Jiang et al.’s plaque samples. For the Human Microbiome Project comparison in Figures 1–2, their Methods name Datasets S1/S2 from Eren et al.’s **earlier PNAS paper**. Its Dataset S2 contains integer counts for 481 oligotypes across 1,475 samples. In the 1,332 oral samples, these counts match every available 255-feature profile in the later ISME Table S3 and every one of its 385 feature totals, including 95,961 reads in the 130 omitted features. [Citing study](https://pmc.ncbi.nlm.nih.gov/articles/PMC4840391/), [PNAS source](https://pmc.ncbi.nlm.nih.gov/articles/PMC4104879/), [audited ISME study](https://pmc.ncbi.nlm.nih.gov/articles/PMC4817710/)

## Downstream result

We converted counts to percentages within each of the 148 supragingival plaque samples, summed features by the first listed HOMD genus and weighted samples equally. The predecessor workbook reproduces **all five leading genus means** in the citing paper’s Figure 1B comparison. The largest error was under 0.000001 percentage points. The same calculation reproduces 11 of the top 15 and 49 of 74 listed estimates at that tolerance. Pooling reads across samples reproduces none of the top 15.

Substituting the 255-column matrix and recalculating each sample denominator would move the largest of the five differences, *Corynebacterium*, from 13.31765% to 13.67546% (+0.35782 percentage points). The top five retain their order. Substituting the restored 385-feature inventory instead produces a maximum difference of 0.00124 points because the original PNAS source contains 96 additional features. The published comparison used that broader source.

The citing supplement’s marked rows also reproduce the three published exclusions for nonshared genera, rounded to 0.9%, 3.2% and 2.2%. Its three columns have 37 genus names in exact common spelling. The reported 40-genus ordination input, name harmonization and downstream ordination remain unverified. [Citing Data Sheet 3](https://pmc-oa-opendata.s3.amazonaws.com/PMC4840391.1/DataSheet3.XLSX)

## Separate hypothetical diversity analysis

Across all 1,332 oral samples, the full 385-feature table gives 99.26 observed oligotypes per sample on average. The 255-column table gives 88.17. As a depth control, we calculated the expected richness after drawing exactly the retained number of reads without replacement from each full sample. This gives 98.82, or **10.65 more detected features per sample at matched depth**. A total of 1,330 samples lose at least one observed feature. The second-richest site changes from subgingival plaque (108.26 observed features) to palatine tonsils (94.36 in the short table). The complete data retain subgingival plaque in second place after depth matching. These are descriptive sensitivity results for the scoped 385-feature inventory.

## Replay

Retrieve the three files listed in the [source and hash manifest](sources.tsv) into one directory. The [replay](replay_oral_followup.py) requires Python 3.11+, openpyxl and xlrd. It emits [aggregate results](results.json). The sample-profile comparison uses unordered counts and body-site categories.

```sh
python replay_oral_followup.py \
  inputs/1409644111_pnas.1409644111.sd02.xlsx \
  inputs/ismej2014195x6.xls \
  inputs/DataSheet3.XLSX
```
