"""Trace James et al. Figure 6D into its two published enrichment tables.

Usage: python replay_pathways.py S5.xlsx S6.csv CCLE_expression.csv S7.csv S8.csv org.Hs.eg.sqlite
Prints aggregate comparisons. The tagged DepMap release uses stable Entrez IDs in its header.
"""

import argparse
from collections import Counter, defaultdict
import csv
import hashlib
import json
from pathlib import Path
import sqlite3
import sys

import numpy as np
from scipy.cluster.vq import kmeans2
from scipy.stats import hypergeom

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "figure-traces"))
from replay_ovarian import read_inputs, rounded, S6_FIELDS

EXPECTED = (
    "feae0729375880bf03d7db09fd470bc4cc815dcd929a99d70893e92443614210",
    "c288f4041917f1aec650f5685114ea14edec66e6cecca93bc31cb07423a6b94d",
    "91e8ae2f7ed7fd34a11ff9d068dcf451af4c126037a1b7874a9c57c8629d535d",
)


def read_csv(path):
    with path.open(encoding="utf-8-sig", newline="") as handle:
        return list(csv.DictReader(handle))


def partition(profiles, indices, centers):
    values = profiles[indices]
    fitted, labels = kmeans2(values, centers.copy(), minit="matrix", iter=100)
    assert fitted[1, 5:].mean() > fitted[0, 5:].mean()
    return {int(i): "AB"[1 - label] for i, label in zip(indices, labels, strict=True)}


def replay(s5, s6, expression, s7, s8, annotation):
    for file, digest in zip((s7, s8, annotation), EXPECTED, strict=True):
        with file.open("rb") as handle:
            assert hashlib.file_digest(handle, "sha256").hexdigest() == digest
    short, reference, published = read_inputs(s5, s6, expression)
    with expression.open(encoding="utf-8-sig", newline="") as handle:
        entrez = [
            field.rsplit(" (", 1)[1][:-1] for field in next(csv.reader(handle))[1:]
        ]
    order = np.argsort(short["WFDC2"])
    selected = np.r_[order[:5], order[-5:]]
    data = np.log2(1 + np.asarray(reference)[:, selected])
    anchor = list(short).index(published[0]["Gene"])
    anchor_values = data[anchor] - data[anchor].mean()
    permutation = []
    for j, col in enumerate(S6_FIELDS):
        group = range(5) if j < 5 else range(5, 10)
        hits = [
            i for i in group if abs(anchor_values[i] - float(published[0][col])) < 1e-6
        ]
        assert len(hits) == 1
        permutation.extend(hits)
    matrix = data[:, permutation]
    centered = matrix - matrix.mean(axis=1, keepdims=True)
    ranked = np.argsort(-centered.var(axis=1), kind="stable")
    by_profile = defaultdict(list)
    for i, row in enumerate(centered):
        by_profile[rounded(row)].append(i)
    membership = {}
    for row in published:
        hits = by_profile[rounded([float(row[k]) for k in S6_FIELDS])]
        assert len(hits) == 1
        membership[hits[0]] = row["Cluster"]
    short_top = ranked[ranked < len(short)][:500]
    assert set(membership) == set(short_top)
    centers = np.asarray(
        [
            centered[[i for i, g in membership.items() if g == group]].mean(axis=0)
            for group in "BA"
        ]
    )
    short_labels = partition(centered, short_top, centers)
    assert short_labels == membership

    # Use the exact annotation release named in Methods to crosswalk both
    # Ensembl and NCBI identifiers, retaining every recorded mapping.
    with sqlite3.connect(annotation) as db:
        ensembl = defaultdict(set)
        for key, symbol in db.execute(
            "SELECT ensembl_id,symbol FROM ensembl JOIN gene_info USING (_id)"
        ):
            ensembl[key].add(symbol)
        official = dict(
            db.execute("SELECT gene_id,symbol FROM genes JOIN gene_info USING (_id)")
        )
    s6_symbols = {g: set() for g in "AB"}
    for row in published:
        s6_symbols[row["Cluster"]].update(ensembl[row[""]])
    per_filter = {}
    for minimum in (0, 5, 6):
        eligible = (matrix > 0).sum(axis=1) >= minimum
        full_top = ranked[eligible[ranked]][:500]
        alt = partition(centered, full_top, centers)
        labels = {
            g: {
                official[entrez[i]]
                for i, group in alt.items()
                if group == g and entrez[i] in official
            }
            for g in "AB"
        }
        overlap = short_labels.keys() & alt.keys()
        result = {
            "published_profiles_retained": len(overlap),
            "shared_profiles_changing_cluster": sum(
                short_labels[i] != alt[i] for i in overlap
            ),
            "full_cluster_sizes": dict(Counter(alt.values())),
            "panels": {},
        }
        for group, file in (("B", s7), ("A", s8)):
            terms = read_csv(file)
            reported_symbols = {s for t in terms for s in t["geneID"].split("/")}
            checks = []
            for t in terms:
                k, n = map(int, t["GeneRatio"].split("/"))
                K, N = map(int, t["BgRatio"].split("/"))
                p = float(hypergeom.sf(k - 1, N, K, n))
                assert abs(p / float(t["pvalue"]) - 1) < 1e-7
                hits = set(t["geneID"].split("/"))
                assert len(hits) == k == int(t["Count"])
                checks.append(
                    {
                        "go": t["ID"],
                        "term": t["Description"],
                        "reported_hits": k,
                        "matched_s6": len(hits & s6_symbols[group]),
                        "reported_hits_in_full_cluster": len(hits & labels[group]),
                    }
                )
            result["panels"][group] = {
                "terms_with_reproduced_raw_probability": len(checks),
                "unique_reported_hit_symbols": len(reported_symbols),
                "hit_symbols_in_published_cluster": len(
                    reported_symbols & s6_symbols[group]
                ),
                "hit_symbols_in_either_published_cluster": len(
                    reported_symbols & (s6_symbols["A"] | s6_symbols["B"])
                ),
                "hit_symbols_in_full_cluster": len(reported_symbols & labels[group]),
                "terms": checks,
            }
        per_filter[str(minimum)] = result
    return {
        "published_cluster_sizes": dict(Counter(membership.values())),
        "exact_prefix_cluster_agreement": len(short_labels),
        "full_matrix_sensitivity": per_filter,
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for arg in ("s5", "s6", "expression", "s7", "s8", "annotation"):
        parser.add_argument(arg, type=Path)
    print(json.dumps(replay(**vars(parser.parse_args())), indent=2))
