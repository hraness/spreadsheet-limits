"""Count the frozen citation edges, retrieval outcomes and file-pointer candidates."""

import argparse
from collections import Counter
import csv
import gzip
import json
from pathlib import Path


def table(path):
    opener = gzip.open if path.suffix == ".gz" else open
    with opener(path, "rt", encoding="utf-8", newline="") as stream:
        return list(csv.DictReader(stream, delimiter="\t"))


def summary(directory):
    edges = table(directory / "citation-edges.tsv.gz")
    texts = table(directory / "fulltext-screen.tsv.gz")
    keys = [(r["seed"], r["key"]) for r in edges]
    assert len(keys) == len(set(keys))
    assert {(r["seed"], r["pmcid"]) for r in texts} == {
        (r["seed"], r["pmcid"]) for r in edges if r["pmcid"]
    }
    selected = ("exact_file_in_body", "archive_id_in_body", "table_near_citation")
    report = {}
    for seed in sorted({r["seed"] for r in edges}):
        es = [r for r in edges if r["seed"] == seed]
        xs = [r for r in texts if r["seed"] == seed]
        report[seed] = {
            "index_edges": len(es),
            "openalex": sum("OpenAlex" in r["index"] for r in es),
            "europe_pmc": sum("EuropePMC" in r["index"] for r in es),
            "both_indexes": sum("+" in r["index"] for r in es),
            "with_pmc_identifier": len(xs),
            "xml_retrieval": dict(sorted(Counter(r["status"] for r in xs).items())),
            "with_resolved_bibliography": sum(
                int(r["matched_references"]) > 0 for r in xs
            ),
            "with_resolved_body_reference": sum(
                int(r["citing_paragraphs"]) > 0 for r in xs
            ),
            "with_candidate_pointer": sum(any(int(r[k]) for k in selected) for r in xs),
        }
    return {
        "dated_snapshot": "2026-12-02",
        "unique_index_records": len({r["key"] for r in edges}),
        "seed_to_record_edges": len(edges),
        "unique_pmcs_attempted": len({r["pmcid"] for r in texts}),
        "per_seed": report,
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path)
    args = parser.parse_args()
    print(json.dumps(summary(args.directory), indent=2))
