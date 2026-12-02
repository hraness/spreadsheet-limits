# Four worksheets carry records beyond their declared final row

All four worksheets declare a range ending at row 65,536. The underlying XLSX cells contain **254,099 substantive rows past that boundary**, summed over four sheets. Two of those sheets describe the same maize gene labels. A reader that trusts the declared range can hide records present in the published workbook.

| Article and worksheet | Declared range | Final populated row | Populated rows beyond 65,536 | Evidence in those rows |
| --- | --- | ---: | ---: | --- |
| [PMC10187272](https://pmc.ncbi.nlm.nih.gov/articles/PMC10187272/), `neuronal` | A1:L65536 | 246,980 | 181,444 | 181,444 distinct intervals with ordered endpoints, a numeric effect and raw and adjusted P values in [0, 1]. |
| [PMC4807923](https://pmc.ncbi.nlm.nih.gov/articles/PMC4807923/), `Sheet3` | A1:P65536 | 79,268 | 13,732 | Every row has a gene/cell-type label and 15 numeric measurements. 11,245 rows have at least one nonzero measurement. |
| [PMC4807923](https://pmc.ncbi.nlm.nih.gov/articles/PMC4807923/), `Sheet4` | A1:P65536 | 79,268 | 13,732 | The same row counts and label checks hold. |
| [PMC6327427](https://pmc.ncbi.nlm.nih.gov/articles/PMC6327427/), `0vs5_dmCpGs` | A1:R65536 | 110,727 | 45,191 | 45,191 distinct labeled probe results, each with a chromosome, numeric position and effect, and valid raw and adjusted P values. 45,183 labels begin with `cg` followed by eight digits and eight use the `ch.` prefix. |

Each maize sheet contains exactly one `bs` and one `ms` record for **every one of 39,634 gene labels**. Both sheets use the same labels in the same order. Stopping at row 65,536 shows both records for 27,157 genes, a single record for 11,222 and no records for the remaining 1,255. The complete workbook resolves all 12,477 apparent deficiencies.

These four declared ranges give false evidence of physical truncation at 65,536. The original analysis inputs and completeness against external reference sets remain unresolved.

## Checking the comparison window

The full comparison checked 315 worksheet or text entries in 211 versioned files from 177 articles. An additional workbook, originally judged undetermined by both readers, ended at row 70,179 despite advertising 65,536. One CSV had 65,536 physical lines with 38 fields per line. Only its first 98 rows contained a nonempty field. The other 65,438 lines consist entirely of separators. Neither control adds a probable-loss case. Among the original comparison tables, 113 have their last populated row at 65,536, comprising 84 XLS and 29 XLSX worksheets. [Window measurements](../../data/provenance/legacy-window.tsv) · [CSV checks](../../data/provenance/legacy-text.tsv) · [Longer comparison workbook](https://pmc-oa-opendata.s3.amazonaws.com/PMC7603341.1/41522_2020_155_MOESM7_ESM.xlsx) · [CSV with trailing empty records](https://pmc-oa-opendata.s3.amazonaws.com/PMC10629643.1/pone.0293533.s001.csv)

## Replay

Place the three original workbooks in matching `<PMCID>/<filename>` subdirectories. [Input hashes](workbooks.sha256) · [Full numerical results](results.json)

```sh
python replay_reader_extents.py /path/to/files
```

The [standard-library decoder](replay_reader_extents.py) verifies each source SHA-256, resolves each named worksheet through the workbook relationship file and reads all physical row tags without applying the reported dimension. It resolves shared and inline strings, discards empty values and tests numerical fields. Separately, openpyxl 3.1.5 in read-only mode reported 65,536 for the maximum row in every sheet. The terminal XML rows contain 12, 16, 16 and 14 cells with stored values, respectively.
