# Published corrections to shortened research tables

Three correction notices can be linked to a worksheet boundary. Two name row 65,536. The third reports truncation and supplies a replacement that permits the boundary to be determined independently. All three were found outside the prevalence numerator.

| Corrected study | What the published record establishes |
|---|---|
| [Leung et al., skin microbiome](https://doi.org/10.1038/srep21355) | The erratum identifies truncation at row 65,536 of Dataset 6. The dated PMC file contains 327,668 numeric coefficients and the journal replacement 413,000. |
| [Farshidfar et al., melanoma](https://doi.org/10.1038/s41467-022-30446-w) | The correction specifies 65,536 rows in the original mutation sheet. We measured 122,339 occupied rows in the replacement, the number given in the notice. |
| [Behar et al., Genographic Project](https://doi.org/10.1371/journal.pgen.0030169) | Dataset S1 grew from 16,407 to 21,168 rows, both 49 columns wide. The first 16,384 rows match cell for cell, as do the final 23 rows. The replacement inserts 4,761 distinct records, all absent from the original, between those blocks. Counting the original workbook’s last row alone would miss this loss. |

The first two pairs are documented in the correction exhibits. The third comparison checks all cells in every original row and counts distinct added keys without releasing participant data. The correction identifies the loss. The matched 16,384-row prefix locates it. The software that made the cut and the historical analyses remain unknown. [Earlier paired-file comparisons](../exhibits/README.md) · [Additional source hashes and measurements](replacement-measurements.json)

A fourth notice provides a control for the definition of a worksheet boundary. Both versions of the PPanGGOLiN list have 440 rows and four columns. Joining by species identifier shows that nine of 439 lists gained previously absent assembly identifiers. All nine shorter fields contain 32,759 characters. The replacement’s longest contains 330,495. This is loss within fields. It does not enter the row- or column-limit count. [Correction](https://doi.org/10.1371/journal.pcbi.1009687) · [Paired measurements](replacement-measurements.json)

## Search coverage

Seventeen dated queries searched Europe PMC, PubMed, PMC and Crossref through 2 December 2026. They combined correction, retraction and addendum terms with sheet names, numeric limits, truncation language, omitted rows or columns, and file-transfer language. For Europe PMC, PubMed and PMC we retained all returned records. For each of three Crossref queries we retained the first 30 ranked works. Identifiers were joined transitively using DOI, PMID and PMCID, with normalized title as a fallback. Queries and page hashes document the retrieved snapshot. Repeating a query against a later index can return different records. [Exact queries](queries.json) · [Coverage by query](search-counts.tsv) · [Retrieved page hashes](search-pages.tsv)

Among 2,223 distinct records, 1,131 failed the notice metadata filter, 153 were excluded as research or methods articles after retrieval, and 150 lacked usable text. We screened the remaining 789 using 663 PMC texts, 64 publisher-page extracts and 62 indexed abstracts. Of these, 406 contained a broad cue, including ordinary table omissions. We read the 27 records with capacity or truncation language near a table, or spreadsheet and omission language together with a row, column, line or incomplete-data cue in one paragraph. Two notices explicitly name a worksheet boundary. Comparison of the Genographic Project files established a third. Every priority record has a disposition. Unretrieved texts, changes to later archive versions, unindexed language, paragraph boundaries and the Crossref ranking limit sensitivity. The search establishes a documented minimum. [All records](records.tsv) · [Retrieval and paragraph ledger](screen.tsv) · [27 adjudications](adjudications.tsv)

## Reproduction

The search and screen retain complete texts in the local cache. The versioned release distributes identifiers, evidence locators, counts and decisions.

```sh
python analysis/corrections/search.py source-cache/notices analysis/corrections
python analysis/corrections/screen.py source-cache/notices analysis/corrections
python analysis/corrections/replacements.py source-cache/replacement-files --check
```
