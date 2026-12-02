# Which later studies used the data?

A citation supplies a lead. An archived input can show which observations reached a later calculation. We followed the three most-cited source studies with verified spreadsheet boundaries and the study whose published heatmap reproduced from the shortened input. The source papers’ citation counts come from the 2 December 2026 OpenAlex snapshot. The index counts below use reference edges returned by dated queries and can differ from a paper’s displayed citation count.

| Source study | Documentary and numerical evidence in later work | Consequence |
|---|---|---|
| Vickovic et al., HDST | Zhu et al.’s SPARK-X archive preserves labeled spots, model scores and permutation scores. | Of 103,602 analyzed locations, 57,584 carry one of the 25 identities missing from the deposited reference. The adjusted and unadjusted calls reproduce. [Spatial evidence](spatial/README.md) |
| Razavi et al., cell-free DNA | Canzoniero et al. describe reuse of the cohort and supplemental origin labels. Their validation table can be matched to the separate Figure 4 source, record by record. | All 1,418 reference labels agree. Of them, 1,190 occur on chromosomes absent from the short Figure 3 file. The exact intermediate that supplied the labels is unknown. [Plasma evidence](plasma/README.md) |
| Eren et al., oral microbiome | Utter et al. identify the earlier observation matrix for a plaque comparison. Averaging within-sample percentages reproduces the five leading genus means. | Replacing that matrix with the 255-feature deposit changes all five percentages while preserving their order. The downstream means have a verifiable broader source. [Oral microbiome evidence](oral/README.md) |
| James et al., ovarian-cancer expression | Reproducing the source paper’s two clusters identifies missing features and lets us check two enrichment panels. All 12 indexed citing records were read in full. | The full matrix replaces 56 of the 500 reported profiles and moves two supplementary pathway decisions above the reported cutoff under every compatible reconstruction. Among 11 distinct citing works, none identified that selection or a conclusion unique to the affected panels. [Ovarian evidence](ovarian/README.md) |

## Search coverage

We retrieved every enumerated OpenAlex outgoing-to-seed match (`cites`) and Europe PMC incoming citation match (`CITES:PMID_med`). We united those edges using DOI, PMID, PMC identifier, OpenAlex ID and source-qualified Europe PMC identifier. A record found by both services contributes one edge per source study. Preprints and published articles remain separate indexed records when their persistent identifiers differ. One indexed record cited two source studies. Across the four searches there are 2,755 edges to 2,754 distinct indexed records.

| Source | Indexed records | With PMC ID | Full XML read | Source reference resolved in body | File, accession or nearby table candidates |
|---|---:|---:|---:|---:|---:|
| Vickovic | 1,280 | 656 | 629 | 583 | 13 |
| Razavi | 819 | 473 | 448 | 433 | 5 |
| Eren | 644 | 281 | 255 | 244 | 6 |
| James | 12 | 9 | 9 | 9 | 0 |

We looked up available PMC versions using the same dated archive inventory as the sample. We retrieved 1,340 full texts from the dated PMC inventory. Of the remaining 79 PMC records, one yielded full XML through NCBI’s Open Archives interface and the other 78 returned an explicit unsupported-format response. In total, 1,341 full texts were available for machine screening. The 1,336 edges without an identified PMC record and the 78 unavailable texts are outside this full-text screen. Separate direct retrievals supplied all three otherwise missing James texts. [Open Archives responses](oai-attempts.tsv) Exact identifiers, record availability and full-text digests are recorded for each attempt. Bibliography matches required a source DOI, PMID or the full normalized title. We resolved body references and checked reference ranges where both printed endpoints could be matched. A public search for filenames and accessions included visible text and linked URLs in body paragraphs and non-bibliographic back matter, including data-availability statements. Mentions of the relevant table or panel were also checked near the source citation. Of the 24 flagged source–citer pairs, 17 identified a different source of data and seven referred to the citing article’s own table. One of the 17 also mentioned its own table. None established direct use of the deficient file. Manual decisions, locators and the more detailed comparison of all 12 James records are public. [Index-page receipts](index-pages.tsv) · [All citation edges](citation-edges.tsv.gz) · [XML screen and receipts](fulltext-screen.tsv.gz) · [Candidate decisions](context-review.tsv) · [James citation contexts](ovarian/citing-studies.tsv)

## Interpretation

The examined publications include genuine uses of source data, a later code reuse, protected results that require broader records and recalculations sensitive to an incomplete file. Only a source-specific match or a documented import supports an assertion about which file was used. The absence of a named filename in accessible text leaves unrecorded transfers, inaccessible supplements and indirect reuse unresolved. Citation counts cannot turn those unknowns into a count of erroneous papers.

## Reproduce the search

The release includes every identified edge, one XML outcome for each PMC identifier and seed, the retrieval URLs and hashes, and the resulting per-seed counts. The scripts use Python 3.11+ and the standard library. From this directory:

```sh
python summarize.py . > /tmp/citation-summary.json
diff summary.json /tmp/citation-summary.json
python census.py /tmp/pmc-citing-cache /tmp/pmc-citing-results --versions versions.tsv --jobs 5
```

After the first full-text run, `python oai_fallback.py /tmp/pmc-citing-cache /tmp/pmc-citing-results` checks missing XML at the NCBI Open Archives endpoint. Repeat the census with the same cache to incorporate those receipts. A new census queries live indexes. Their membership, counts and records can change. `versions.tsv` pins all PMC versions present in the frozen inventory. New identifiers outside that version table use Europe PMC. For a new snapshot, reconstruct version assignments with `python versions.py /tmp/pmc-citing-results/citation-edges.tsv.gz INVENTORY_DIRECTORY /tmp/new-versions.tsv`, then supply the new version file to the citation search. Download the inventory partitions with the [sampling program](../../scripts/freeze_sample.py). Raw article text is retrieved into a local cache. The published screening table contains bibliographic metadata and evidence locators. The four case guides above give independent source downloads and commands for each numerical replay.
