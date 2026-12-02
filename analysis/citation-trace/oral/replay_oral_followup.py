"""Audit the oral feature table against its predecessor and one direct citer.

Usage: python replay_oral_followup.py PNAS_S2.xlsx ISME_S3.xls UTTER_S3.xlsx
Requires openpyxl and xlrd. Reads count fields, taxon labels and body-site
categories only. No sample ID, feature ID, sequence or sample profile is output.
"""

import argparse
from collections import Counter, defaultdict
import hashlib
import json
import math
import re
from pathlib import Path
import statistics
import warnings

import openpyxl
import xlrd


DIGESTS = ("69dfd4f2ac7ff35065e17a77e1801a52efed337c822f03c9608b05517f03cd40",
           "0aec3170fdd262dc8b3b87f417a7da4346c79ff825dab6319f82d46cbe6d6366",
           "15e17e668854b3cf725fd873d484317ddae92f17ccc8af5924332601a8f50eeb")
SITES = {"BM", "HP", "KG", "PT", "ST", "SUBP", "SUPP", "SV", "TD", "TH"}


def read_pnas(path):
    book = openpyxl.load_workbook(path, data_only=True, read_only=True)
    annotations = iter(book["V3-V5 Oligotypes"].values)
    headers = next(annotations)
    assert (headers[0], headers[1], headers[12]) == ("OLIGOTYPE_NAME", "OLIGOTYPE", "HOMD SPECIES")
    # The two works use different feature labels. The earlier table lists both.
    # Ignore the sequence field. Retain only the first listed genus label.
    mapping = {}
    for row in annotations:
        words = (row[12] or "").split(",")[0].strip().split()
        mapping[row[0]] = (row[1], words[0] if words else "(unspecified)")
    rows = iter(book["V3-V5 Observation Matrix"].values)
    header = next(rows)
    sites = []
    for name in header[1:]:
        groups = [field for field in re.split(r"[^a-zA-Z0-9]+", str(name)) if field in SITES]
        assert len(groups) == 1
        sites.append(groups[0])
    del header
    features, genera, columns = [], [], []
    for row in rows:
        feature, genus = mapping[row[0]]
        values = row[1:]
        assert all(isinstance(v, (float, int)) and v >= 0 and v == int(v) for v in values)
        features.append(feature)
        genera.append(genus)
        columns.append([int(v) for v in values])
    book.close()
    assert len(set(features)) == len(features)
    return sites, features, genera, list(zip(*columns, strict=True))


def read_legacy(path):
    book = xlrd.open_workbook(path, on_demand=True)
    data = book.sheet_by_name("OLIGO COUNTS")
    inventory = book.sheet_by_name("OLIGO REPRESENTATIVES")
    visible = list(data.row_values(0, 1))
    totals = dict(zip(inventory.col_values(0, 1), map(int, inventory.col_values(2, 1)), strict=True))
    profiles = Counter(tuple(map(int, data.row_values(i, 1))) for i in range(1, data.nrows))
    book.release_resources()
    return visible, totals, profiles


def read_citer(path):
    book = openpyxl.load_workbook(path, data_only=True, read_only=True)
    rows = list(book["S3_dataset_comparison.txt"].values)
    book.close()
    published, marked, per_group = {}, {}, {}
    for label, k in (("Jiang reanalysis", 4), ("HMP V1–V3", 8), ("HMP V3–V5", 12)):
        composition = {row[k].strip(): float(row[k+1]) for row in rows[2:]
                       if isinstance(row[k], str) and isinstance(row[k+1], (float, int))}
        excluded = [float(row[k+1]) for row in rows[2:] if row[k+2] == "*"]
        marked[label] = math.fsum(excluded)
        per_group[label] = set(composition)
        if k == 12:
            published = composition
    return published, marked, len(set.intersection(*per_group.values()))


def composition(rows, use, genera):
    profile = Counter()
    total_counts = 0
    pooled = Counter()
    for row in rows:
        n = sum(row[i] for i in use)
        assert n > 0
        total_counts += n
        for i in use:
            profile[genera[i]] += row[i] / n
            pooled[genera[i]] += row[i]
    mean = {k: 100 * value / len(rows) for k, value in profile.items()}
    pooled = {k: 100 * value / total_counts for k, value in pooled.items()}
    return mean, pooled


def compare_compositions(predicted, published):
    top = sorted(published, key=published.get, reverse=True)
    predicted_ranking = sorted(predicted, key=predicted.get, reverse=True)
    matched = {k for k in predicted.keys() & published.keys() if abs(predicted[k] - published[k]) <= 1e-6}
    return {"total_matching_genus_estimates": len(matched),
            "top_15_matching": sum(k in matched for k in top[:15]),
            "top_5_matching": sum(k in matched for k in top[:5]),
            "same_ordered_top_five_genera": predicted_ranking[:5] == top[:5],
            "largest_absolute_difference_among_top_five_pp": max(abs(predicted.get(k, 0) - published[k]) for k in top[:5]),
            "top_five_percent": {k: predicted.get(k, 0.0) for k in top[:5]}}


def equal_depth_richness(counts, retained_depth):
    # Missing a feature with abundance c in a size-n draw requires all c of
    # its reads to fall among the discarded N-n reads (hypergeometric).
    total = sum(counts)
    dropped = total - retained_depth
    def logchoose(n, k):
        return math.lgamma(n+1) - math.lgamma(k+1) - math.lgamma(n-k+1)
    miss = math.fsum(math.exp(logchoose(dropped, c) - logchoose(total, c))
                     for c in counts if 0 < c <= dropped)
    return sum(c > 0 for c in counts) - miss


def richness(rows, complete, visible):
    metrics = defaultdict(list)
    for site, row in rows:
        counts = [row[i] for i in complete]
        depth = sum(row[i] for i in visible)
        total = sum(counts)
        full_richness = sum(c > 0 for c in counts)
        limited_richness = sum(row[i] > 0 for i in visible)
        control = equal_depth_richness(counts, depth)
        assert limited_richness <= full_richness and 0 <= control <= full_richness + 1e-8
        values = (total, total-depth, full_richness, limited_richness, control)
        metrics["all"].append(values)
        metrics[site].append(values)
    out = {}
    for site in sorted(metrics):
        total, missing, full, partial, control = zip(*metrics[site], strict=True)
        out[site] = {"samples": len(full), "removed_reads_pooled_percent": 100 * sum(missing) / sum(total),
                     "mean_full_richness": statistics.fmean(full),
                     "mean_limited_richness": statistics.fmean(partial),
                     "mean_full_richness_at_limited_depth": statistics.fmean(control),
                     "mean_difference_at_matched_depth": statistics.fmean(control)-statistics.fmean(partial),
                     "samples_with_a_missing_observed_feature": sum(a > b for a, b in zip(full, partial))}
    return out


def compare(pnas, isme, utter):
    for path, expected in zip((pnas, isme, utter), DIGESTS, strict=True):
        with path.open("rb") as source:
            assert hashlib.file_digest(source, "sha256").hexdigest() == expected, path.name
    sites, labels, genera, all_rows = read_pnas(pnas)
    visible_labels, totals, published_vectors = read_legacy(isme)
    actual, marked, literal_shared = read_citer(utter)
    by_label = {s: i for i, s in enumerate(labels)}
    visible = [by_label[s] for s in visible_labels]
    complete = [by_label[s] for s in totals]
    plaque = [r for s, r in zip(sites, all_rows) if s == "SUPP"]
    oral = [(s, r) for s, r in zip(sites, all_rows) if s != "ST"]
    source_vectors = Counter(tuple(row[i] for i in visible) for _, row in oral)
    assert source_vectors == published_vectors
    restored = [sum(r[i] for _, r in oral) for i in complete]
    assert restored == list(totals.values())
    published_top = sorted(actual, key=actual.get, reverse=True)[:5]
    replay = {"reported_top_five_percent": {k: actual[k] for k in published_top},
              "reported_table_genus_count_v3v5": len(actual), "excluded_percent_for_marked_rows": marked,
              "literal_three_column_genus_intersection": literal_shared}
    for name, selected in (("predecessor_481", range(len(labels))), ("inventory_385", complete), ("released_255", visible)):
        profile, pooled = composition(plaque, selected, genera)
        replay[name] = compare_compositions(profile, actual)
        if name == "predecessor_481":
            replay["pooled_reads_control"] = compare_compositions(pooled, actual)
    return {"common_input": {"predecessor_samples": len(sites), "oral_samples": len(oral), "supragingival_samples": len(plaque),
                             "predecessor_features": len(labels), "released_features": len(visible), "inventory_features": len(complete),
                             "exact_visible_input_rows": sum(source_vectors.values()), "all_385_feature_totals_match": True,
                             "recovered_reads_in_130_features": sum(totals[s] for s in totals.keys() - set(visible_labels))},
            "utter_citer_figure_1b": replay, "hypothetical_observed_richness_by_site": richness(oral, complete, visible)}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for arg in ("pnas_s2", "isme_s3", "utter_s3"):
        parser.add_argument(arg, type=Path)
    args = parser.parse_args()
    with warnings.catch_warnings():
        warnings.filterwarnings("ignore", category=UserWarning, module="openpyxl")
        print(json.dumps(compare(args.pnas_s2, args.isme_s3, args.utter_s3), indent=2, ensure_ascii=False))
