import csv
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCREEN = ROOT / "data/screen"
PROV = ROOT / "data/provenance"
CHECKS = {
    "65,536 rows": (["sheet-limit-development-classification", "sheet-limit-held-classification"], "sheet-limit-second-reader"),
    "256 columns (.xls)": (["column-limit-classification"], "column-limit-second-reader"),
    "256 columns (.xlsx)": (["column-limit-xlsx-classification"], "xlsx-column-second-reader"),
    "Current row or column limit": (["modern-limit-classification"], "modern-limit-second-reader"),
    "16,384 rows (.xls)": (["row16k-first-reader"], "row16k-second-reader"),
    "16,384 rows (.xlsx)": (["row16k-xlsx-first-reader"], "row16k-xlsx-second-reader"),
}
LOSS = "probable silent loss"
RANK = {"undetermined": 0, "deliberate fill": 1, "continued elsewhere": 2, LOSS: 3}


def rows(path):
    with path.open(encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f, delimiter="\t"))


def save(path, items, fields=None):
    items = list(items)
    with path.open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fields or list(items[0]), delimiter="\t", lineterminator="\n")
        writer.writeheader()
        writer.writerows(items)


def clean_class(value):
    return "deliberate fill" if value in ("full-row fill", "full-column fill") else value


def decisions():
    result = {}
    for check, (firsts, second) in CHECKS.items():
        for reader, files in (("first", firsts), ("second", [second])):
            for name in files:
                for row in rows(SCREEN / (name + ".tsv")):
                    label = clean_class(row["class"])
                    if label == "size record only":
                        continue
                    key = row["pmcid"], check
                    item = result.setdefault(key, {})
                    if reader not in item or RANK[label] > RANK[item[reader]]:
                        item[reader] = label
    return result


def boundary_sheets():
    """Return the exact worksheets from the screen, including shorthand multi-file verdicts."""
    data = decisions()
    out = set()

    def add(check, row, sheet=None):
        if (row["pmcid"], check) in data:
            out.add((row["pmcid"], check, row["file"], (sheet or row["sheet"]).strip()))

    for source in ["development", "held"]:
        for row in rows(SCREEN / f"sheet-limit-{source}-true-rows.tsv"):
            if row["last_row_with_value"] == "65536":
                add("65,536 rows", row)
    for row in rows(SCREEN / "sheet-limit-hits.tsv"):
        if row["columns"] == "256" and row["file"].lower().endswith(".xls"):
            add("256 columns (.xls)", row)
    for row in rows(SCREEN / "column-limit-xlsx-remeasured.tsv"):
        if row["last_column_with_value"] == "256":
            add("256 columns (.xlsx)", row)
    for row in rows(SCREEN / "modern-limit-measured.tsv"):
        if (row["group"] == "rows" and row["last_row_with_value"] == "1048576"
            or row["group"] == "columns" and row["last_column_with_value"] == "16384"):
            add("Current row or column limit", row)
    for source, check in [("row16k-worksheets", "16,384 rows (.xls)"), ("row16k-xlsx-worksheets", "16,384 rows (.xlsx)")]:
        for row in rows(SCREEN / (source + ".tsv")):
            if row["last_row_with_value"] == "16384":
                add(check, row)
    return sorted(out)
