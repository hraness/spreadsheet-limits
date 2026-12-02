"""Trace the positive controls and the conditional enrichment sensitivity for Figure 6.

Use Python 3.11+, numpy, scipy, openpyxl and xlrd. Positional arguments in order:
S5.xlsx S6.csv CCLE_expression.csv S7.csv S8.csv TCGA-S3.xls TCGA-S4.xls
org-3.11.4.sqlite org-3.13.0.sqlite org-3.14.0.sqlite org-3.15.0.sqlite

Each SQLite file is inst/extdata/org.Hs.eg.sqlite inside its versioned
org.Hs.eg.db source archive. Inputs are authenticated against the two manifests.
The calculation emits aggregate study- and GO-term-level results only.
"""

import argparse
from collections import Counter, defaultdict
import csv
import hashlib
import json
from pathlib import Path
import sqlite3

import numpy as np
from scipy.stats import hypergeom
import xlrd

from replay_pathways import EXPECTED, S6_FIELDS, partition, read_csv, read_inputs, rounded


VERSIONS = ("3.11.4", "3.13.0", "3.14.0", "3.15.0")
FDR_LIMIT = 0.01
TOLERANCE = 1e-7


def check_digest(path, expected):
    with path.open("rb") as stream:
        digest = hashlib.file_digest(stream, "sha256").hexdigest()
    if digest != expected:
        raise ValueError(f"Unexpected SHA-256 for {path.name}")


def tumor_terms(path):
    book = xlrd.open_workbook(path, on_demand=True)
    sheet = book.sheet_by_index(0)
    header = sheet.row_values(0)
    result = [dict(zip(header, sheet.row_values(i), strict=True)) for i in range(1, sheet.nrows)]
    book.release_resources()
    return result


def background_controls(path, tables):
    with sqlite3.connect(f"file:{path.resolve()}?mode=ro", uri=True) as db:
        n = db.execute("SELECT COUNT(DISTINCT _id) FROM go_bp_all").fetchone()[0]
        date = db.execute("SELECT value FROM metadata WHERE name='GOSOURCEDATE'").fetchone()[0]
        checks = {}
        for label, rows in tables.items():
            matches = []
            for row in rows:
                size, universe = map(int, row["BgRatio"].split("/"))
                db_size = db.execute("SELECT COUNT(DISTINCT _id) FROM go_bp_all WHERE go_id=?", (row["ID"],)).fetchone()[0]
                matches.append((db_size == size, n == universe))
            checks[label] = {"terms": len(rows), "matching_term_sizes": sum(k for k, _ in matches),
                             "matching_full_ratios": sum(k and same for k, same in matches)}
    return {"bp_genes": n, "GO_source_date": date, "comparison": checks}


class Annotation:
    def __init__(self, path):
        self.symbol = defaultdict(set)
        self.alias = defaultdict(set)
        self.ensembl = defaultdict(set)
        self.entrez = {}
        self.term_index = {}
        self.gene_terms = defaultdict(list)
        sizes = Counter()
        with sqlite3.connect(f"file:{path.resolve()}?mode=ro", uri=True) as db:
            for internal, stable, gene in db.execute("SELECT _id,gene_id,symbol FROM genes JOIN gene_info USING (_id)"):
                self.symbol[gene].add(internal)
                self.entrez[stable] = internal
            for key, label in db.execute("SELECT _id,alias_symbol FROM alias"):
                self.alias[label].add(key)
            for table in ("ensembl", "ensembl2ncbi", "ncbi2ensembl"):
                for key, stable in db.execute(f"SELECT _id,ensembl_id FROM {table}"):
                    self.ensembl[stable].add(key)
            for gene, term in db.execute("SELECT DISTINCT _id,go_id FROM go_bp_all"):
                index = self.term_index.setdefault(term, len(self.term_index))
                self.gene_terms[gene].append(index)
                sizes[index] += 1
        self.sizes = np.array([sizes[i] for i in range(len(sizes))])
        self.allowed = (self.sizes >= 10) & (self.sizes <= 500)
        self.universe = set(self.gene_terms)
        self.probabilities = defaultdict(dict)

    def counts(self, genes):
        return np.bincount([i for g in genes for i in self.gene_terms.get(g, ())], minlength=len(self.sizes))

    def enrich(self, counts, n):
        # enrichGO/DOSE conditions on terms with a query hit, then applies
        # minGSSize=10 and maxGSSize=500 before BH over that tested family.
        keep = (counts > 0) & self.allowed
        compressed = counts[keep] * 1000 + self.sizes[keep]
        pairs, inverse = np.unique(compressed, return_inverse=True)
        cache = self.probabilities[n]
        new = np.array([pair for pair in pairs if pair not in cache], dtype=int)
        if len(new):
            probability = hypergeom.sf(new // 1000 - 1, len(self.universe), new % 1000, n)
            cache.update(zip(new, probability, strict=True))
        p = np.array([cache[pair] for pair in pairs])[inverse]
        ranked = np.argsort(p)
        ordered_bh = p[ranked] * len(p) / np.arange(1, len(p)+1)
        adjusted = np.empty_like(p)
        adjusted[ranked] = np.minimum(1, np.minimum.accumulate(ordered_bh[::-1])[::-1])
        raw, bh = np.ones(len(self.sizes)), np.ones(len(self.sizes))
        raw[keep], bh[keep] = p, adjusted
        return raw, bh, len(p)


def expression_inputs(s5, s6, release):
    short, reference, published = read_inputs(s5, s6, release)
    with release.open(encoding="utf-8-sig", newline="") as stream:
        fields = next(csv.reader(stream))[1:]
    depmap_symbols = [field.rsplit(" (", 1)[0] for field in fields]
    depmap_entrez = [field.rsplit(" (", 1)[1][:-1] for field in fields]
    order = np.argsort(short["WFDC2"])
    selected = np.r_[order[:5], order[-5:]]
    profiles = np.log2(1 + np.array(reference)[:, selected])
    first = published[0]
    anchor = profiles[list(short).index(first["Gene"])]
    anchor = anchor - anchor.mean()
    permutation = []
    for j, field in enumerate(S6_FIELDS):
        pool = range(5) if j < 5 else range(5, 10)
        matches = [i for i in pool if abs(anchor[i] - float(first[field])) < 1e-6]
        assert len(matches) == 1
        permutation.extend(matches)
    profiles = profiles[:, permutation]
    centered = profiles - profiles.mean(axis=1, keepdims=True)
    keys = defaultdict(list)
    for i, row in enumerate(centered):
        keys[rounded(row)].append(i)
    s6_rows = {}
    for row in published:
        match = keys[rounded([float(row[f]) for f in S6_FIELDS])]
        assert len(match) == 1
        s6_rows[match[0]] = row
    ranked = np.argsort(-centered.var(axis=1), kind="stable")
    prefix_rank = {int(i): rank for rank, i in enumerate(ranked[ranked < len(short)], 1)}
    assert set(list(prefix_rank)[:500]) == set(s6_rows)
    centers = np.array([centered[[i for i,r in s6_rows.items() if r["Cluster"] == g]].mean(axis=0) for g in "BA"])
    assert partition(centered, list(s6_rows), centers) == {i:r["Cluster"] for i,r in s6_rows.items()}
    full_groups = {}
    for threshold in (0, 5, 6):
        eligible = (profiles > 0).sum(axis=1) >= threshold
        top = ranked[eligible[ranked]][:500]
        full_groups[threshold] = partition(centered, top, centers)
    return depmap_symbols, depmap_entrez, s6_rows, prefix_rank, full_groups


def hits_from_terms(db, terms):
    by_term, positives, negatives = {}, set(), set()
    for row in terms:
        key = db.term_index[row["ID"]]
        members = {g for g, keys in db.gene_terms.items() if key in keys}
        reported = set().union(*(db.symbol[s] for s in row["geneID"].split("/")))
        by_term[key] = (members, reported)
        positives.update(reported)
        negatives.update(members - reported)
    assert not positives & negatives
    return by_term, positives, negatives


def diagnose(db, group, terms, s6_rows, entrez, prefix_rank):
    by_term, positive, negative = hits_from_terms(db, terms)
    rows = {i:r for i,r in s6_rows.items() if r["Cluster"] == group}
    maps = {
        "ensembl": set().union(*(db.ensembl[r[""]] for r in rows.values())),
        "stable_entrez_by_expression": {db.entrez[entrez[i]] for i in rows if entrez[i] in db.entrez},
        "literal_symbol": set().union(*(db.symbol[r["Gene"]] for r in rows.values())),
        "first_token_symbol": set().union(*(db.symbol[r["Gene"].split()[0]] for r in rows.values())),
        "symbol_or_alias": set().union(*(db.symbol[r["Gene"].split()[0]] | db.alias[r["Gene"].split()[0]]
                                         for r in rows.values()))}
    report = {}
    for name, ids in maps.items():
        report[name] = {"bp_annotated": len(ids & db.universe), "published_hits_missing": len(positive - ids),
                        "present_genes_inconsistent_with_output_hits": len(ids & negative),
                        "exact_term_hit_lists": sum((ids & members) == printed for members,printed in by_term.values())}
    missing = positive - set.union(*maps.values())
    outside_ranks = sorted(rank for i,rank in prefix_rank.items() if db.entrez.get(entrez[i]) in missing)
    diagnostic = {"distinct_reported_hit_genes": len(positive), "mapping_controls": report,
            "unexplained_hits_after_all_mappings": len(missing),
            "unexplained_hits_found_in_deposit": len(outside_ranks),
            "unexplained_hits_deposit_variance_rank_range": [outside_ranks[0], outside_ranks[-1]] if outside_ranks else []}
    return diagnostic, maps["first_token_symbol"] & db.universe, positive


def conditional_s8(db, rows, query, reported_hit_genes, s6_rows, raw_symbols, full_groups):
    terms = np.array([db.term_index[r["ID"]] for r in rows])
    expected_p = np.array([float(r["pvalue"]) for r in rows])
    expected_bh = np.array([float(r["p.adjust"]) for r in rows])
    n = int(rows[0]["GeneRatio"].split("/")[1])
    assert len(query) == n+1
    counts = db.counts(query)
    models, sizes = [], set()
    raw_errors, bh_errors = [], []
    for drop in sorted(query-reported_hit_genes):
        count = counts.copy()
        count[db.gene_terms[drop]] -= 1
        raw, bh, size = db.enrich(count, n)
        raw_error = float(np.max(abs(raw[terms]/expected_p-1)))
        bh_error = float(np.max(abs(bh[terms]/expected_bh-1)))
        if max(raw_error, bh_error) < TOLERANCE:
            models.append(drop)
            sizes.add(size)
            raw_errors.append(raw_error)
            bh_errors.append(bh_error)
    assert models
    selections = {}
    for minimum, assignments in full_groups.items():
        # Retain the published symbol conventions on shared profiles. Use the
        # Broad 21Q4 symbol on newly admitted profiles whose iDEP name is unknown.
        alternate = set().union(*(db.symbol[s6_rows[i]["Gene"].split()[0] if i in s6_rows else raw_symbols[i]]
                                  for i,g in assignments.items() if g == "A")) & db.universe
        alt_counts = db.counts(alternate)
        p_values, bh_values, term_counts, annotated_sizes, family_sizes = [], [], [], [], []
        for drop in models:
            count = alt_counts.copy()
            query_n = len(alternate)
            if drop in alternate:
                count[db.gene_terms[drop]] -= 1
                query_n -= 1
            raw, bh, size = db.enrich(count, query_n)
            p_values.append(raw[terms]); bh_values.append(bh[terms]); term_counts.append(count[terms])
            annotated_sizes.append(query_n); family_sizes.append(size)
        p, bh, hits = map(np.asarray, (p_values, bh_values, term_counts))
        recorded = []
        for i,r in enumerate(rows):
            recorded.append({"go":r["ID"], "term":r["Description"], "published_hits":int(r["Count"]),
                             # The first fifteen deposited rows are the fifteen labels in Figure 6F.
                             "displayed_in_published_figure_6F":i<15,
                             "published_bh":float(r["p.adjust"]), "full_hits_range":[int(hits[:,i].min()), int(hits[:,i].max())],
                             "full_raw_p_range":[float(p[:,i].min()),float(p[:,i].max())],
                             "full_bh_range":[float(bh[:,i].min()),float(bh[:,i].max())],
                             "models_exceeding_0_01":int((bh[:,i] > FDR_LIMIT).sum())})
        selections[str(minimum)] = {"cluster_A_annotated_size_range":[min(annotated_sizes),max(annotated_sizes)],
                                    "tested_term_count_range":[min(family_sizes),max(family_sizes)],
                                    "terms_exceeding_0_01_in_every_compatible_model":sum(r["models_exceeding_0_01"]==len(models) for r in recorded),
                                    "displayed_terms_exceeding_0_01_in_any_compatible_model":sum(r["models_exceeding_0_01"]>0 for r in recorded[:15]),
                                    "terms":recorded}
    return {"mapping":"Use the first whitespace-delimited S6 gene symbol, without alias expansion.",
            "annotated_high_cluster_before_omission":len(query),"published_query_denominator":n,
            "one_gene_deletions_preserving_all_published_hits":len(query-reported_hit_genes),
            "one_gene_deletions_reproducing_all_raw_and_BH_values":len(models),
            "relative_tolerance":TOLERANCE,"short_input_tested_term_counts":sorted(sizes),
            "maximum_relative_raw_p_error_for_compatible_models":max(raw_errors),
            "maximum_relative_BH_error_for_compatible_models":max(bh_errors),
            "assumption":"Carry the same unidentified omission to the expanded selection when present. Hold cluster centroids' initialization and symbol policy fixed. Full selections are counterfactual.",
            "scope":"BH is computed before semantic simplification, over default-size BP terms with a query hit. Storey q-values and the simplify/display stage are outside this replay.",
            "minimum_nonzero_cell_lines":selections}


def main(args):
    with (Path(__file__).parent/"annotation-sources.tsv").open() as stream:
        manifest = {r["label"]:r for r in csv.DictReader(stream,delimiter="\t")}
    for k,v in zip(VERSIONS, args.databases, strict=True):
        check_digest(v,manifest[k]["extracted_sqlite_sha256"])
    check_digest(args.s7,EXPECTED[0]); check_digest(args.s8,EXPECTED[1])
    check_digest(args.tcga_s3,manifest["TCGA S3"]["download_sha256"])
    check_digest(args.tcga_s4,manifest["TCGA S4"]["download_sha256"])
    tables = {"TCGA_S3":tumor_terms(args.tcga_s3),"TCGA_S4":tumor_terms(args.tcga_s4),
              "cell_line_S7":read_csv(args.s7),"cell_line_S8":read_csv(args.s8)}
    comparison = {v:background_controls(db,tables) for v,db in zip(VERSIONS,args.databases,strict=True)}
    raw_symbols, entrez, s6, ranks, full = expression_inputs(args.s5,args.s6,args.expression)
    db = Annotation(args.databases[2])
    s7,_,_ = diagnose(db,"B",tables["cell_line_S7"],s6,entrez,ranks)
    s8,query,positive = diagnose(db,"A",tables["cell_line_S8"],s6,entrez,ranks)
    return {"annotation_controls":comparison, "matching_cell_line_annotation":"3.14.0",
            "low_cluster_S7":s7,"high_cluster_S8":s8,
            "conditional_S8_enrichment":conditional_s8(db,tables["cell_line_S8"],query,positive,s6,raw_symbols,full)}


if __name__ == "__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    for field in ("s5","s6","expression","s7","s8","tcga_s3","tcga_s4"):
        parser.add_argument(field,type=Path)
    parser.add_argument("databases",nargs=4,type=Path,metavar="SQLITE")
    print(json.dumps(main(parser.parse_args()),indent=2))
