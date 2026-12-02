"""Reproduce the Figure 6D feature-selection and expression checks for PMC9107348.

Usage: python replay_ovarian.py TABLE_S5.xlsx TABLE_S6.csv CCLE_expression.csv
Requires openpyxl. Outputs aggregate checks only.
"""

import argparse
import csv
import hashlib
import json
import math
import statistics
from collections import defaultdict
from pathlib import Path

import openpyxl


SHA = ("684ef28d4e9ac98fb6a929cf1885a4806a8471434042ccd061bffedcc78de5eb",
       "a19d25bd7cbbd5caa286a06d02823b58afa398b2e61660ee706af372dd7932ba",
       "94a1ce7231ce6f839f13a4140ffa5bd6820755bb9189b7783c1eef7026994413")
S6_FIELDS = ("low", "low1", "low2", "low3", "low4", "high", "high1", "high2", "high3", "high4")


def centered(values):
    mean = statistics.fmean(values)
    return [v - mean for v in values]


def rounded(values):
    return tuple(round(value, 4) for value in values)


def read_inputs(table_s5, table_s6, release):
    for path, expected in zip((table_s5, table_s6, release), SHA, strict=True):
        with path.open("rb") as stream:
            assert hashlib.file_digest(stream, "sha256").hexdigest() == expected, path
    with table_s6.open(encoding="utf-8-sig", newline="") as stream:
        published = list(csv.DictReader(stream))
    book = openpyxl.load_workbook(table_s5, read_only=True, data_only=True)
    rows = iter(book["Table S5"].values)
    sample_ids = [h.split()[0] for h in next(rows)[1:]]
    short = {r[0]: r[1:] for r in rows}
    book.close()
    with release.open(encoding="utf-8-sig", newline="") as stream:
        rows = csv.reader(stream)
        genes = [v.rsplit(" (", 1)[0] for v in next(rows)[1:]]
        wanted = set(sample_ids)
        samples = {row[0]: [float(v) for v in row[1:]] for row in rows if row[0] in wanted}
    reference = list(zip(*(samples[s] for s in sample_ids), strict=True))
    assert len(short) == 16_383 and list(short) == genes[:len(short)]
    assert len(reference) == len(genes) and len(samples) == len(sample_ids) == 24
    return short, reference, published


def compare(table_s5, table_s6, release):
    short, reference, published = read_inputs(table_s5, table_s6, release)
    max_source_error = max(abs(v - w) for row, upstream in zip(short.values(), reference) for v, w in zip(row, upstream))
    assert max_source_error < 1e-8
    # Choose exactly the five lowest and five highest lines by marker value.
    order = sorted(range(24), key=lambda i: short["WFDC2"][i])
    selected = order[:5] + order[-5:]
    # S6 anonymizes its 10 column labels. Infer their within-group order from
    # its first named row, then keep this single permutation fixed for all 500.
    anchor = published[0]
    anchor_values = centered([math.log2(short[anchor["Gene"]][i] + 1) for i in selected])
    reordered = []
    for j, field in enumerate(S6_FIELDS):
        allowed = range(0, 5) if j < 5 else range(5, 10)
        target = float(anchor[field])
        matches = [i for i in allowed if abs(anchor_values[i] - target) < 1e-6]
        assert len(matches) == 1
        reordered.append(selected[matches[0]])
    assert set(reordered) == set(selected)
    def profiles(rows):
        return [[math.log2(1 + row[j]) for j in reordered] for row in rows]
    deposited = profiles(short.values())
    fuller = profiles(reference)
    keyed = defaultdict(list)
    for i, row in enumerate(fuller):
        keyed[rounded(centered(row))].append(i)
    reported, max_profile_error = set(), 0.0
    labels = list(short)
    same_label = 0
    for row in published:
        vector = [float(row[k]) for k in S6_FIELDS]
        matches = keyed[rounded(vector)]
        assert len(matches) == 1
        index = matches[0]
        assert index < len(deposited)
        same_label += row["Gene"] == labels[index]
        reported.add(index)
        max_profile_error = max(max_profile_error, max(abs(v-w) for v,w in zip(vector, centered(deposited[index]))))
    assert len(reported) == 500 and max_profile_error < 1e-6
    checks = {}
    for minimum_present in (0, 5, 6):
        checks[minimum_present] = {}
        for label, rows in (("deposit", deposited), ("full_release", fuller)):
            eligible = [i for i, v in enumerate(rows) if sum(x > 0 for x in v) >= minimum_present]
            ranked = sorted(eligible, key=lambda i: statistics.pvariance(rows[i]), reverse=True)
            assert statistics.pvariance(rows[ranked[499]]) > statistics.pvariance(rows[ranked[500]])
            top = set(ranked[:500])
            checks[minimum_present][label] = {"eligible": len(eligible), "matched_published_500": len(top & reported),
                                              "selected_beyond_deposit": sum(i >= len(deposited) for i in top)}
    return {"release_genes": len(fuller), "deposited_gene_labels_matching_release_prefix": len(short),
            "matched_prefix_values_across_24_lines": len(short) * 24, "max_source_abs_error": max_source_error,
            "unique_profiles_reproduced": len(reported), "exact_gene_labels_at_profile_match": same_label,
            "max_profile_abs_error": max_profile_error,
            "minimum_nonzero_lines_sensitivity": checks}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("s5", "s6", "release"):
        parser.add_argument(name, type=Path)
    args = parser.parse_args()
    print(json.dumps(compare(args.s5, args.s6, args.release), indent=2))
