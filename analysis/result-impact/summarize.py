"""Join the complete follow-up cohort and tabulate tested boundaries by deposited format."""

import argparse
from collections import Counter, defaultdict
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from analyze import project
from common import rows, save


def boundary_names(row):
    check = row["check"]
    num_rows = int(row["last_row"])
    num_cols = int(row["last_column"] or 0)
    if check == "Current row or column limit":
        return (["1,048,576 rows"] if num_rows == 1048576 else []) + (
            ["16,384 columns"] if num_cols == 16384 else []
        )
    if check.startswith("256 columns") and num_cols == 256:
        return ["256 columns"]
    if check.startswith("16,384 rows") and num_rows == 16384:
        return ["16,384 rows"]
    if check == "65,536 rows" and num_rows == 65536:
        return [check]
    return []


def build(out):
    out.mkdir(parents=True, exist_ok=True)
    inventory = {
        r["pmcid"]: r
        for r in rows(ROOT / "data/inventory.tsv")
        if r["endpoint_checked_first"] == "True"
    }
    cohort = {r["pmcid"]: r for r in rows(HERE / "cohort.tsv")}
    if set(inventory) != set(cohort):
        raise ValueError("Follow-up coverage differs from file-screen cohort")
    receipts = defaultdict(list)
    for a in rows(HERE / "attachments.tsv"):
        receipts[a["pmcid"]].append(a)
    review = []
    for pid, article in sorted(inventory.items()):
        trace = cohort[pid]
        files = receipts[pid]
        if len(files) != int(trace["table_attachments"]) or any(
            f["status"] != "measured" for f in files
        ):
            raise ValueError("Incomplete file receipts for " + pid)
        matched = [f["file"] for f in files if f["matched"] == "1"]
        candidate = trace["co_mentioned_figures_or_tables"]
        if article["stage_evidence"]:
            evidence = article["stage_evidence"]
        else:
            evidence = "The file check concerns " + ", ".join(matched) + ". "
            if candidate:
                evidence += (
                    "The article cites the supplement alongside "
                    + candidate.replace(" | ", ", ")
                    + ". "
                )
            evidence += "Identification of the data used for a published result requires a matched input, output or execution record."
        review.append(
            dict(
                pmcid=pid,
                doi=article["doi"],
                article=article["pmc"],
                outcome=article["analysis_stage"],
                matched_files=" | ".join(matched),
                other_tables=len(files) - len(matched),
                figure_and_table_locators=candidate,
                accession_mentions=trace["accession_mentions"],
                repository_mentions=trace["repository_mentions"],
                evidence=evidence,
            )
        )
    save(out / "follow-up.tsv", review)

    article_sets = defaultdict(set)
    for m in rows(ROOT / "data/provenance/remeasurements.tsv"):
        pid = m["pmcid"]
        if pid not in inventory or m["check"] not in inventory[pid][
            "loss_limits"
        ].split(" | "):
            continue
        for signature in boundary_names(m):
            suffix = Path(m["file"]).suffix.lower()
            article_sets[signature, suffix].add(pid)
            article_sets[signature, "all"].add(pid)
    save(
        out / "formats.tsv",
        (
            dict(signature=k, deposited_format=f, articles=len(papers))
            for (k, f), papers in sorted(article_sets.items())
        ),
    )
    kept = [
        r
        for r in inventory.values()
        if r["analysis_stage"] != "Published inventory accounted for"
    ]
    sensitivity = []
    for label, group in [
        ("Verified file screen", list(inventory.values())),
        ("Excluding explained inventory", kept),
    ]:
        for criterion, subset in [
            ("primary", group),
            ("both", [r for r in group if r["endpoint_checked_both"] == "True"]),
        ]:
            n = len(subset)
            estimate, lo, hi = project(n)
            sensitivity.append(
                dict(
                    assessment=label,
                    reader=criterion,
                    articles=n,
                    measured=51669,
                    percent=f"{100 * n / 51669:.3f}",
                    projected=estimate,
                    low_95=lo,
                    high_95=hi,
                )
            )
    save(out / "sensitivity.tsv", sensitivity)
    print(dict(Counter(r["outcome"] for r in review)))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, default=HERE)
    build(parser.parse_args().out)
