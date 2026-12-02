"""Compare freshly measured endpoints with the correct axis of each original check."""
from collections import Counter, defaultdict
from pathlib import Path

from common import PROV, ROOT, SCREEN, rows, save


def compare(measurements, output):
    current = defaultdict(list)
    for row in rows(SCREEN / "modern-limit-measured.tsv"):
        axis = "last_row" if row["group"] == "rows" else "last_column"
        limit = 1048576 if axis == "last_row" else 16384
        if row[axis + "_with_value"] == str(limit):
            current[row["pmcid"],row["file"],row["sheet"].strip()].append((axis,limit))
    summary = defaultdict(Counter)
    exceptions = []
    for row in measurements:
        check = row["check"]
        if check == "Current row or column limit":
            axes = current[row["pmcid"],row["file"],row["sheet"]]
        else:
            limit = int(check.split()[0].replace(",",""))
            axes = [("last_row" if "rows" in check else "last_column",limit)]
        if not axes:
            raise ValueError("No original extent for " + str(row))
        for axis,limit in axes:
            counts = summary[check]
            counts["tested"] += 1
            if row[axis] == str(limit):
                counts["matched"] += 1
            else:
                exceptions.append({**row,"axis":axis,"expected":limit})
    save(output / "extent-agreement.tsv", (dict(check=k,tested=v["tested"],matched=v["matched"],
         different=v["tested"]-v["matched"]) for k,v in sorted(summary.items())))
    save(output / "extent-differences.tsv", exceptions,
         ["pmcid","file","sheet","check","last_row","last_column","axis","expected"])


if __name__ == "__main__":
    compare(rows(PROV / "remeasurements.tsv"), ROOT / "analysis")

