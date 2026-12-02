# Following Vicković et al.’s HDST data into later analyses

**SPARK-X reused the original cell assignments. In its published conditional analysis, 57,584 of 103,602 locations (55.6%) have a label entirely absent from the shortened reference workbook.** All 25 absent labels occur. Their presence establishes that the published workbook alone could not generate the assignments supplied to this later analysis under the documented classifier. It leaves open which file carried the assignments from the original study to the citing team. [Original study](https://doi.org/10.1038/s41592-019-0548-y) · [SPARK-X methods and Figure S11](https://pmc.ncbi.nlm.nih.gov/articles/PMC8218388/) · [Citing team’s archived inputs, code and results](https://doi.org/10.5281/zenodo.4903349)

| Later analysis | Independent check |
| --- | --- |
| Zhu, Sun & Zhou, SPARK-X (2021) | The Zenodo file `CN24_D1_celltype_HDST_final_clean.rds` contains 104,114 locations with 63 labels. Its sparse expression vectors agree at every location with the corresponding columns in the separate expression release. Filtering recovers 17,121 genes and 103,602 locations. The archived code uses one indicator per cell type. Recalculating the published false discovery estimate from the model scores and ten sets of permutation scores reproduces all final estimates and 36 adjusted versus 66 unadjusted calls, with 35 shared. |
| Zhuang & Ji, PreTSA (2026) | These authors identify SPARK-X’s count matrix as their source. Retaining features detected at ten or more locations and removing empty locations independently reproduces the 10,729 genes and 181,135 locations reported for Figure 7. The fitted model takes expression and coordinates. |
| Li & Yang, DeepLinc (2022) | The 1,981 released mouse nuclei fall inside the reported section rectangle. Computing three nearest neighbors and applying the distance cutoff of 100 marked in Figure S1B recovers every one of the 3,591 undirected edges in the published input graph. Cell-type labels enter later enrichment displays. Their exact source file remains unresolved. |
| Hu et al., DualCellChat (2026) | The authors attribute the labels for their HDST comparisons to the original study. At the pinned commit their public repository has no HDST label matrix. The inspected evidence supports reported annotation reuse. The precise file and label coverage remain unresolved. |

The public GEO file for the same CN24_D1 mouse section contains 17,297 feature names at 158,065 locations. The SPARK-X expression release contains 19,950 at 181,367 before filtering. The distinction matters because PreTSA names the SPARK-X matrix in Methods and the GEO accession in Data Availability. The analysis-specific path reproduces its published dimensions. [PreTSA methods](https://pmc.ncbi.nlm.nih.gov/articles/PMC12998178/) · [SPARK-X expression release](https://github.com/xzhoulab/SPARK-X-Analysis/tree/25898fab462a6aa05bfa52035841ce714a7ed38b/processed_data) · [GEO deposit](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSM4067524)

We selected citing studies with named mouse sections, assignment reuse, or a traceable alternative source. The four studies form a targeted follow-up. Direct use of shortened Table 4 or Table 6 remains unverified in these routes. The SPARK-X replay checks filtering, class coverage and the final calculation from archived statistics. A fresh fit of the spatial model and a counterfactual fit after removing classes lie outside this check. DeepLinc’s replay covers the input graph. [DeepLinc methods and supplement](https://pmc.ncbi.nlm.nih.gov/articles/PMC9164488/) · [DualCellChat methods](https://pmc.ncbi.nlm.nih.gov/articles/PMC13189858/)

## Reproduce

From this directory, supply an input directory outside the repository for the public source downloads. The manifest pins source bytes, archive members, repository commits and file digests. The replay emits aggregate quantities.

```sh
python -m pip install numpy lxml rdata==1.1.0
python fetch.py /tmp/hdst-inputs
python replay.py /tmp/hdst-inputs > /tmp/hdst-measurements.json
diff measurements.json /tmp/hdst-measurements.json
```

The analysis-specific source paths are in [evidence.tsv](evidence.tsv). Input SHA-256 digests are in [sources.json](sources.json) and the verified results are in [measurements.json](measurements.json).
