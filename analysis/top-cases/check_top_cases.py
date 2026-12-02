"""Compare published workbooks with sibling outputs. Print aggregate data only.

Usage: python check_top_cases.py {spatial,plasma,oral} DIRECTORY [DIRECTORY ...]
The input workbooks may sit directly inside a directory or a PMC-number subfolder.
Dependencies: lxml, xlrd, numpy.
"""
import argparse
from collections import Counter, defaultdict
from hashlib import sha256
from itertools import groupby
import json
from pathlib import Path
import posixpath
from zipfile import ZipFile

from lxml import etree


NAMESPACE = "{http://schemas.openxmlformats.org/spreadsheetml/2006/main}"
REL = "{http://schemas.openxmlformats.org/officeDocument/2006/relationships}id"


def read_rows(path, name, columns):
    """Read only the requested occupied values in document order."""
    with ZipFile(path) as book:
        workbook = etree.fromstring(book.read("xl/workbook.xml"))
        sheet = next(s for s in workbook.iter(NAMESPACE + "sheet") if s.get("name") == name)
        rels = etree.fromstring(book.read("xl/_rels/workbook.xml.rels"))
        target = next(r.get("Target") for r in rels if r.get("Id") == sheet.get(REL))
        member = target.lstrip("/") if target.startswith("/") else posixpath.normpath("xl/" + target)
        strings = []
        if "xl/sharedStrings.xml" in book.namelist():
            tree = etree.fromstring(book.read("xl/sharedStrings.xml"))
            strings = ["".join(si.itertext()) for si in tree.iter(NAMESPACE + "si")]
        with book.open(member) as source:
            for _, row in etree.iterparse(source, events=("end",), tag=NAMESPACE+"row"):
                values = {}
                for cell in row:
                    address = cell.get("r", "")
                    col = address.rstrip("0123456789")
                    if col in columns:
                        val = cell.findtext(NAMESPACE + "v")
                        if cell.get("t") == "s" and val is not None:
                            val = strings[int(val)]
                        elif cell.get("t") == "inlineStr":
                            val = "".join(cell.itertext())
                        values[col] = val
                yield int(row.get("r")), tuple(values.get(col) for col in columns)
                row.clear()
                parent = row.getparent()
                while row.getprevious() is not None:
                    del parent[0]


def spatial(paths):
    ref, primary, posterior = paths
    ref_counts = Counter(values[0] for row, values in read_rows(ref, "Sheet1", "B") if row > 2)
    primary_counts = Counter(values[0] for row, values in read_rows(primary, "SupTab5_may", "E") if row > 2)
    spot_rows = (values for row, values in read_rows(posterior, "Suptable11", "ABCD") if row > 1)
    reference_order = None
    sizes = Counter()
    matching = 0
    for _, rows in groupby(spot_rows, key=lambda v: (v[0], v[1], v[3])):
        labels = tuple(v[2] for v in rows)
        if reference_order is None:
            reference_order = labels
        sizes[len(labels)] += 1
        matching += labels == reference_order
    classes = set(reference_order)
    absent = classes - ref_counts.keys()
    observed = sum(ref_counts.values())
    modal = ref_counts.most_common(1)[0][1]
    expected = len(classes) * modal
    return {
        "reference_classes_observed": len(ref_counts),
        "reference_classes_complete": sum(n == modal for n in ref_counts.values()),
        "last_reference_class_rows": list(ref_counts.values())[-1],
        "rows_per_complete_class": modal,
        "reference_data_rows": observed,
        "reference_expected_rows": expected,
        "reference_missing_rows": expected - observed,
        "posterior_spot_block_sizes": sizes,
        "spot_blocks_with_exact_same_order_as_first": matching,
        "types_in_first_posterior_block": len(classes),
        "types_missing_entirely_from_reference": len(absent),
        "missing_reference_types_in_primary_output": len(absent & primary_counts.keys()),
        "primary_assignments_to_those_types": sum(primary_counts[c] for c in absent),
        "primary_assignment_rows": sum(primary_counts.values()),
    }


def plasma(paths):
    path, = paths
    panel_e = {v for r,v in read_rows(path, "Extended_Data_Fig_3e", "ABCD") if r > 1}
    absent = panel_e.copy()
    groups = defaultdict(list)
    chroms = Counter()
    for row, v in read_rows(path, "Extended_Data_Fig_3c-d", "ABCDG"):
        if row > 1:
            chroms[v[0]] += 1
            groups[(v[2], v[3])].append(float(v[4]))
            absent.discard(v[:4])
    # Independent mean from the shared cells, following the Figure 3 R script.
    # Same order as the printed panel. No patient-level measurements are emitted.
    order = ("AC","AG","AT","TA","TC","TG","GA","GC","GT","CA","CG","CT")
    means = [sum(groups[tuple(k)]) / len(groups[tuple(k)]) * 1e5 for k in order]
    return {
        "c_d_rows_by_chromosome": chroms,
        "panel_e_unique_site_substitution_keys": len(panel_e),
        "panel_e_chromosomes": sorted({k[0] for k in panel_e}),
        "panel_e_keys_missing_from_c_d": len(absent),
        "c_d_panel_means_left_to_right": means,
    }


def direct_horn_permanova(counts, groups):
    """Return one-factor pseudo-F and R² from squared Horn dissimilarities."""
    import numpy as np

    totals = counts.sum(axis=1, keepdims=True)
    if (totals == 0).any():
        raise ValueError("Horn dissimilarity is undefined for an empty sample")
    relative = counts / totals
    norms = (relative ** 2).sum(axis=1)
    distances = 1 - 2 * (relative @ relative.T) / (norms[:, None] + norms[None, :])
    squared = distances ** 2
    total = squared.sum() / (2 * len(counts))
    labels = sorted(set(groups))
    within = 0.0
    for label in labels:
        mask = groups == label
        within += squared[np.ix_(mask, mask)].sum() / (2 * mask.sum())
    pseudo_f = (total - within) / (len(labels) - 1) / (within / (len(counts) - len(labels)))
    return float(pseudo_f), float(1 - within / total)


def oral(paths):
    import numpy as np
    import xlrd

    path, = paths
    book = xlrd.open_workbook(path, on_demand=True)
    meta = book.sheet_by_index(0)
    sites = {meta.cell_value(i, 0): meta.cell_value(i, 1) for i in range(1, meta.nrows)}
    result = {}
    sheets = (
        ("TAXA COUNTS", "TAXA REPRESENTATIVE"),
        ("3% OTU COUNTS", "OTU REPRESENTATIVES"),
        ("OLIGO COUNTS", "OLIGO REPRESENTATIVES"),
        ("MED COUNTS", "MED REPRESENTATIVES"),
    )
    for data_name, list_name in sheets:
        counts, inventory = book.sheet_by_name(data_name), book.sheet_by_name(list_name)
        full = {inventory.cell_value(i, 0): int(inventory.cell_value(i, 2))
                for i in range(1, inventory.nrows)}
        keys = counts.row_values(0, 1)
        values = np.array([counts.row_values(row, 1) for row in range(1, counts.nrows)])
        if len(set(keys)) != len(keys) or not set(keys) <= full.keys():
            raise ValueError(f"Unexpected feature identifiers in {data_name}")
        if not all(values[:, i].sum() == full[key] for i, key in enumerate(keys)):
            raise ValueError(f"Visible columns fail to reconcile in {data_name}")
        missing = set(full) - set(keys)
        groups = np.array([sites[sample] for sample in counts.col_values(0, 1)])
        nonempty = values.sum(axis=1) > 0
        values, groups = values[nonempty], groups[nonempty]
        # The intact TAXA sheet is the control for this direct-distance statistic.
        pseudo_f, r2 = direct_horn_permanova(values, groups)
        result[data_name] = {
            "features_present": len(keys),
            "features_listed": len(full),
            "features_missing": len(missing),
            "total_reads_in_feature_list": sum(full.values()),
            "reads_in_missing_features": sum(full[v] for v in missing),
            "all_visible_column_totals_match": True,
            "samples": len(values),
            "oral_sites": len(set(groups)),
            "direct_horn_pseudo_F": pseudo_f,
            "direct_horn_R2": r2,
        }
    return result


FILES = {
    "spatial": ("PMC6765407", [f"NIHMS1536533-supplement-{i}.xlsx" for i in [4,5,6]], spatial),
    "plasma": ("PMC7061455", ["NIHMS1541314-supplement-1541314_SourceDataExtFig3.xlsx"], plasma),
    "oral": ("PMC4817710", ["ismej2014195x6.xls"], oral),
}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("case", choices=FILES)
    parser.add_argument("directories", type=Path, nargs="+")
    args = parser.parse_args()
    pmc, names, fn = FILES[args.case]
    paths = []
    for name in names:
        candidates = [f for d in args.directories for f in (d/name,d/pmc/name) if f.is_file()]
        if not candidates:
            parser.error(f"{name} missing; fetch https://pmc-oa-opendata.s3.amazonaws.com/{pmc}.1/{name}")
        paths.append(candidates[0])
    print(json.dumps({"pmcid": pmc, "sha256": {p.name:sha256(p.read_bytes()).hexdigest() for p in paths},
                      "results":fn(paths)},indent=2))


if __name__ == "__main__":
    main()
