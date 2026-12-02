"""Verify aggregate input and output provenance for independent mouse HDST reuse.

Usage: python replay.py INPUT_DIRECTORY
Dependencies: numpy, lxml, rdata==1.1.0.
"""
import argparse
from collections import Counter
import csv
import gzip
from hashlib import sha256
import json
from pathlib import Path
import warnings
from zipfile import ZipFile

from lxml import etree
import numpy as np
import rdata


NS = "{http://schemas.openxmlformats.org/spreadsheetml/2006/main}"


def reference_labels(path):
    """Read occupied column B cells in the deposited reference, excluding both headers."""
    classes = Counter()
    with ZipFile(path) as book:
        shared = etree.fromstring(book.read("xl/sharedStrings.xml"))
        strings = ["".join(entry.itertext()) for entry in shared.iter(NS + "si")]
        with book.open("xl/worksheets/sheet1.xml") as sheet:
            for _, row in etree.iterparse(sheet, events=("end",), tag=NS + "row"):
                number = row.get("r")
                if int(number) > 2:
                    cell = next(c for c in row if c.get("r") == "B" + number)
                    classes[strings[int(cell.findtext(NS + "v"))]] += 1
                row.clear()
                while row.getprevious() is not None:
                    del row.getparent()[0]
    return classes


def read_r(path):
    # R's dgCMatrix is returned as a namespace of its original compressed-column slots.
    with warnings.catch_warnings():
        warnings.filterwarnings("ignore", message="Missing constructor for R class.*")
        return rdata.read_rda(path)


def expression_filter(matrix, minimum_spots, omit_mitochondrial):
    names = np.asarray(matrix.Dimnames[0]).astype(str)
    row_indices = np.asarray(matrix.i)
    column_indices = np.repeat(np.arange(matrix.Dim[1]), np.diff(matrix.p))
    positive = matrix.x > 0
    counts = np.bincount(row_indices[positive], minlength=matrix.Dim[0])
    keep_features = counts >= minimum_spots
    if omit_mitochondrial:
        keep_features &= ~np.char.startswith(names, "mt-")
    surviving = positive & keep_features[row_indices]
    keep_spots = np.bincount(column_indices[surviving], minlength=matrix.Dim[1]) > 0
    return keep_features, keep_spots


def same_count_vectors(complete, subset):
    if not np.array_equal(complete.Dimnames[0], subset.Dimnames[0]):
        raise ValueError("Feature orders differ")
    column_for_name = {name: i for i, name in enumerate(complete.Dimnames[1])}
    identical = 0
    for j, coordinate in enumerate(subset.Dimnames[1]):
        i = column_for_name[coordinate]
        start, stop = complete.p[i:i+2]
        sub_start, sub_stop = subset.p[j:j+2]
        identical += (
            np.array_equal(complete.i[start:stop], subset.i[sub_start:sub_stop])
            and np.array_equal(complete.x[start:stop], subset.x[sub_start:sub_stop])
        )
    return int(identical)


def reproduce_fdr(model, permutations, deposited):
    """Implement the published rank- and permutation-specific estimator in utilies.R."""
    results = model["res_mtest"]
    pvalues = np.asarray(results["combinedPval"])
    order = np.argsort(pvalues, kind="stable")
    names = np.asarray(results.index, dtype=str)[order]
    ordered = pvalues[order]
    ranks = np.arange(1, len(ordered) + 1)
    numerators = np.zeros(len(ranks), dtype=np.int64)
    for null_values in permutations.T:
        # The R function retains the first i entries of each sorted permutation.
        below = np.searchsorted(np.sort(null_values), ordered, side="right")
        numerators += np.minimum(below, ranks)
    rates = numerators / (permutations.shape[1] * ranks)
    published = dict(zip(deposited["rn"], deposited["fdr"]))
    residual = max(abs(rate - published[name]) for rate, name in zip(rates, names))
    if residual > 1e-12:
        raise ValueError("Recalculated permutation estimates differ from archived results")
    calls = set(names[rates <= 0.01])
    return calls, {"tested_features": len(names), "permutations": permutations.shape[1],
                   "maximum_absolute_fdr_difference": residual, "calls_at_0.01": len(calls)}


def spark_and_pretsa(directory, reference):
    general = read_r(directory / "spark-data.rds")["sp_count"]
    conditional = read_r(directory / "spark-cell.rds")
    counts = conditional["sp_count_cell"]
    labels = np.asarray(conditional["location_cell"]["cell_type"]).astype(str)
    if not np.array_equal(np.asarray(conditional["location_cell"].index), counts.Dimnames[1]):
        raise ValueError("Cell assignments are not aligned with the count columns")
    genes, locations = expression_filter(counts, 1, True)
    omitted = ~np.isin(labels, list(reference))
    output = read_r(directory / "spark-z-out.rds")
    perms = read_r(directory / "spark-z-perm.rds")
    final = read_r(directory / "spark-result.rds")
    adjusted, adj = reproduce_fdr(output["HDST_layer_sparkx"], perms["all_perm_layer_pvals"],
                                  final["HDST_fdr_res_layer"])
    unadjusted, unadj = reproduce_fdr(output["HDST_sparkx"], perms["all_perm_pvals"],
                                      final["HDST_fdr_res_nolayer"])
    if genes.sum() != adj["tested_features"] or genes.sum() != unadj["tested_features"]:
        raise ValueError("Filtered input does not reproduce the output feature count")
    general_features, general_spots = expression_filter(general, 1, True)
    pre_features, pre_spots = expression_filter(general, 10, False)
    counts_covered = same_count_vectors(general, counts)
    return {
        "SPARK-X": {
            "general_input_shape_features_by_spots": general.Dim.tolist(),
            "general_input_total_counts": int(general.x.sum()),
            "general_filtered_features": int(general_features.sum()),
            "general_filtered_spots": int(general_spots.sum()),
            "conditional_input_shape_features_by_spots": counts.Dim.tolist(),
            "conditional_count_vectors_equal_to_general": counts_covered,
            "conditional_source_labels": len(set(labels)),
            "conditional_labels_wholly_absent_in_table_4": len(set(labels[omitted])),
            "conditional_source_spots_with_absent_label": int(omitted.sum()),
            "conditional_filtered_features": int(genes.sum()),
            "conditional_filtered_spots": int(locations.sum()),
            "conditional_filtered_spots_with_absent_label": int((omitted & locations).sum()),
            "conditional_filtered_number_of_absent_labels": len(set(labels[omitted & locations])),
            "conditional_filtered_OBINH2_spots": int((labels[locations] == "OBINH2_Neurons_117").sum()),
            "adjusted": adj, "unadjusted": unadj, "shared_calls": len(adjusted & unadjusted),
        },
        "PreTSA": {"minimum_spots_per_feature": 10, "filtered_features": int(pre_features.sum()),
                   "filtered_nonempty_spots": int(pre_spots.sum())},
    }


def deep_graph(directory):
    coordinates = np.loadtxt(directory / "deep-coord.csv", delimiter=",", skiprows=1)
    published = np.loadtxt(directory / "deep-adj.csv", delimiter=",", skiprows=1, dtype=np.uint8)
    if not np.array_equal(published, published.T) or np.any(np.diag(published)):
        raise ValueError("Expected an undirected published graph without loops")
    in_field = ((coordinates[:, 0] >= 8447) & (coordinates[:, 0] <= 11447)
                & (coordinates[:, 1] >= 5447.5) & (coordinates[:, 1] <= 6447.5))
    distance = np.sqrt((coordinates[:, None, 0] - coordinates[None, :, 0]) ** 2
                       + (coordinates[:, None, 1] - coordinates[None, :, 1]) ** 2)
    # The self distance occupies index zero. Ties at neighbor three are retained.
    neighbors = distance <= np.partition(distance, 3, axis=1)[:, [3]]
    np.fill_diagonal(neighbors, False)
    estimated = (neighbors | neighbors.T) & (distance < 100)
    return {"field_nuclei": len(coordinates), "within_published_rectangle": int(in_field.sum()),
            "neighbors": 3, "distance_cutoff_from_supplementary_figure_S1B": 100,
            "observed_edges": int(np.triu(published, 1).sum()),
            "reconstructed_edges": int(np.triu(estimated, 1).sum()),
            "different_undirected_edges": int(np.triu(estimated != published, 1).sum())}


def geo_alternative(directory):
    genes, spots = set(), set()
    records, total = 0, 0
    with gzip.open(directory / "geo-D1.tsv.gz", "rt") as source:
        for row in csv.DictReader(source, delimiter="\t"):
            genes.add(row["gene"])
            spots.add(row["bc"])
            total += int(row["count"])
            records += 1
    return {"records": records, "distinct_features": len(genes),
            "distinct_spots": len(spots), "total_counts": total}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path)
    args = parser.parse_args()
    manifest = json.loads(Path(__file__).with_name("sources.json").read_text())
    for item in manifest["artifacts"]:
        actual = sha256((args.directory / item["name"]).read_bytes()).hexdigest()
        if actual != item["sha256"]:
            raise ValueError(f"Unexpected input bytes in {item['name']}")
    reference = reference_labels(args.directory / "vickovic-table-4.xlsx")
    results = {"Vickovic_table_4": {"reference_classes": len(reference),
                                    "data_records": sum(reference.values())}}
    results.update(spark_and_pretsa(args.directory, reference))
    results["DeepLinc"] = deep_graph(args.directory)
    results["GEO_GSM4067524_alternative_file"] = geo_alternative(args.directory)
    print(json.dumps(results, indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
