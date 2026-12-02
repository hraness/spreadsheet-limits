"""Compare the capped Table S3 oligotype matrix with an earlier public deposit.

Usage: python check_oral_deposit.py ismej2014195x6.xls percent-matrix-no-patient-id.txt
Dependencies: xlrd, numpy and lxml, as for check_top_cases.py.
Only aggregate results are returned. Workbook sample identifiers are never read.
"""
import argparse
from collections import Counter
import csv
from fractions import Fraction
from hashlib import sha256
import json
from math import lcm
from pathlib import Path

import numpy as np
import xlrd

from check_top_cases import direct_horn_permanova


DEPOSIT_URL = (
    "https://raw.githubusercontent.com/meren/hmp-oral-microbiota/"
    "e79a0bdfbf87df277156c32c82b786383869ee61/v3v5/percent-matrix-no-patient-id.txt"
)
DEPOSIT_SHA256 = "3457d4c78eb9bd3b617080b67a5c85a0c73b4623536f4ea55aae38ef379e8d7d"
ORAL_SITES = {"BM", "HP", "KG", "PT", "SUBP", "SUPP", "SV", "TD", "TH"}


def recover_counts(percentages):
    """Recover the smallest integer sample total compatible with the printed precision."""
    fractions = [float(text) / 100 for text in percentages]
    denominator = 1
    for value in fractions:
        if value:
            divisor = Fraction(value).limit_denominator(100000).denominator
            denominator = lcm(denominator, divisor)
    counts = [round(value * denominator) for value in fractions]
    residual = max(abs(value * denominator - count) for value, count in zip(fractions, counts))
    if denominator > 100000 or sum(counts) != denominator or residual > 1e-5:
        raise ValueError("Percentages do not give integer counts within the stated tolerance")
    return counts, residual


def compare(workbook_path, deposit_path):
    digest = sha256(deposit_path.read_bytes()).hexdigest()
    if digest != DEPOSIT_SHA256:
        raise ValueError("Use the pinned public percentages file identified in DEPOSIT_URL")
    book = xlrd.open_workbook(workbook_path, on_demand=True)
    table = book.sheet_by_name("OLIGO COUNTS")
    inventory = book.sheet_by_name("OLIGO REPRESENTATIVES")
    visible = table.row_values(0, 1)
    full = inventory.col_values(0, 1)
    expected_totals = np.array(inventory.col_values(2, 1), dtype=int)
    # Compare unordered multisets of count vectors, ignoring the sample-ID field.
    published_profiles = Counter(
        tuple(map(int, table.row_values(row, 1))) for row in range(1, table.nrows)
    )
    deposit_profiles = Counter()
    recovered = []
    groups = []
    excluded = 0
    extra_reads = 0
    max_residual = 0.0
    with deposit_path.open(newline="") as source:
        reader = csv.reader(source, delimiter="\t")
        labels = next(reader)[1:]
        by_label = {label: index for index, label in enumerate(labels)}
        if len(by_label) != len(labels):
            raise ValueError("Expected distinct deposit columns")
        visible_indices = [by_label[key] for key in visible]
        full_indices = [by_label[key] for key in full]
        other_indices = sorted(set(by_label.values()) - set(full_indices))
        for row in reader:
            if row[0] not in ORAL_SITES:
                excluded += 1
                continue
            counts, residual = recover_counts(row[1:])
            max_residual = max(max_residual, residual)
            deposit_profiles[tuple(counts[index] for index in visible_indices)] += 1
            recovered.append([counts[index] for index in full_indices])
            extra_reads += sum(counts[index] for index in other_indices)
            groups.append(row[0])

    recovered = np.asarray(recovered)
    groups = np.asarray(groups)
    missing = np.array([key not in visible for key in full])
    observed_totals = recovered.sum(axis=0)
    all_match = observed_totals == expected_totals
    paired_profiles = sum((published_profiles & deposit_profiles).values())
    if published_profiles != deposit_profiles or not all_match.all():
        raise ValueError("The recovered profiles or feature totals disagree with the published counts")
    public_f, public_r2 = direct_horn_permanova(recovered, groups)
    partial_f, partial_r2 = direct_horn_permanova(recovered[:, ~missing], groups)
    return {
        "pmcid": "PMC4817710",
        "pinned_deposit_url": DEPOSIT_URL,
        "deposit_sha256": digest,
        "workbook_sha256": sha256(workbook_path.read_bytes()).hexdigest(),
        "deposit_rows": len(groups) + excluded,
        "oral_site_rows": len(groups),
        "rows_from_other_sites_excluded": excluded,
        "rows_per_oral_site": dict(Counter(groups.tolist())),
        "features_in_deposit": len(labels),
        "workbook_inventory_features_in_deposit": len(full),
        "reads_in_other_deposit_features_for_these_oral_rows": extra_reads,
        "visible_features": len(visible),
        "exact_count_vectors_in_both_unordered_multisets": paired_profiles,
        "feature_totals_reproduced": int(all_match.sum()),
        "missing_feature_totals_reproduced": int(all_match[missing].sum()),
        "reads_recovered_in_missing_features": int(observed_totals[missing].sum()),
        "maximum_absolute_noninteger_residual_in_reads": max_residual,
        "direct_horn_sensitivity": {
            "published_255_features": {"pseudo_F": partial_f, "R2": partial_r2},
            "recovered_385_features": {"pseudo_F": public_f, "R2": public_r2},
        },
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("workbook", type=Path)
    parser.add_argument("deposit", type=Path)
    args = parser.parse_args()
    print(json.dumps(compare(args.workbook, args.deposit), indent=2))
