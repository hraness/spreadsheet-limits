"""Verify physical data beyond the declared dimensions in three public workbooks.

Usage: python replay_reader_extents.py /path/to/files
Input layout: files/<PMCID>/<original workbook name>. Python 3.11+, standard
library only. No cell values or record identifiers are printed or written.
"""

import argparse
from collections import Counter, defaultdict
import hashlib
import json
import math
import posixpath
import re
import zipfile
import xml.etree.ElementTree as ET
from pathlib import Path


S = "{http://schemas.openxmlformats.org/spreadsheetml/2006/main}"
R = "{http://schemas.openxmlformats.org/officeDocument/2006/relationships}"
BOUNDARY = 65536
BOOKS = [
    ("PMC10187272", "media-3.xlsx", "705ec640f9267960fd4e14bd6aa386082282419a11a92f655d5f3e67055a4948",
     ["neuronal"]),
    ("PMC4807923", "pone.0151722.s018.xlsx", "f4a2ff8fad7d79b635deefdc86864336d3c3f7b297dd3cb552fd2de1a502c300",
     ["Sheet3", "Sheet4"]),
    ("PMC6327427", "12967_2018_1751_MOESM3_ESM.xlsx",
     "8ce7a255cf19c068933b5c0b160f6929dc6bb88eda517353d94ca42eec83d9d8", ["0vs5_dmCpGs"]),
]


def read_shared(book):
    return ["".join(t.text or "" for t in item.iter(S + "t"))
            for item in ET.fromstring(book.read("xl/sharedStrings.xml"))]


def value(cell, shared):
    kind = cell.get("t", "n")
    raw = cell.findtext(S + "v", "").strip()
    if kind == "s":
        return shared[int(raw)].strip() if raw else None
    if kind == "inlineStr":
        return "".join(t.text or "" for t in cell.iter(S + "t")).strip() or None
    if kind == "n":
        if raw:
            number = float(raw)
            return number if math.isfinite(number) else None
        return None
    # Errors, cacheless formulas and empty strings do not qualify as observations.
    return raw if raw and kind in {"b", "d", "str"} else None


def numeric(row, *cols):
    return all(isinstance(row.get(c), float) for c in cols)


def pvalues(row, *cols):
    return numeric(row, *cols) and all(0 <= row[c] <= 1 for c in cols)


def count_pairs(identifiers):
    sizes = Counter((cell_types["bs"], cell_types["ms"]) for cell_types in identifiers.values())
    return {"distinct_gene_labels": len(identifiers), "exactly_one_bs_and_one_ms": sizes[1, 1],
            "bs_only": sizes[1, 0], "ms_only": sizes[0, 1],
            "other_multiplicities": sum(v for k, v in sizes.items() if k not in {(1, 1), (1, 0), (0, 1)})}


def examine(stream, shared, name):
    counts = Counter()
    pairs_all, pairs_prefix, pairs_tail = (defaultdict(Counter) for _ in range(3))
    label_hash = hashlib.sha256()
    tail_markers, tail_pvalues = set(), set()
    probe_formats = Counter()
    last_referenced, last_nonblank, dimension = 0, 0, None
    for event, element in ET.iterparse(stream, events=("start", "end")):
        if event == "start":
            if element.tag == S + "dimension":
                dimension = element.get("ref")
            elif element.tag == S + "sheetData":
                sheet_data = element
            continue
        if element.tag != S + "row":
            continue
        i = int(element.get("r"))
        cells = {}
        for cell in element.iterfind(S + "c"):
            last_referenced = max(last_referenced, i)
            datum = value(cell, shared)
            if datum is not None and datum != "":
                cells[cell.get("r").rstrip("0123456789")] = datum
        tail = i > BOUNDARY
        if cells:
            last_nonblank = max(last_nonblank, i)
            counts["populated_rows_total"] += 1
            if tail:
                counts["populated_rows_beyond"] += 1
                counts["rows_beyond_with_two_or_more_nonblank_cells"] += len(cells) >= 2
        if name in {"Sheet3", "Sheet4"}:
            match = re.fullmatch(r"(bs|ms)_(.+)", str(cells.get("A", "")))
            if match:
                tag, gene = match.groups()
                pairs_all[gene][tag] += 1
                (pairs_tail if tail else pairs_prefix)[gene][tag] += 1
                label_hash.update(str(cells["A"]).encode() + b"\n")
            if tail and match and numeric(cells, *"BCDEFGHIJKLMNOP"):
                counts["tail_semantic_rows"] += 1
                counts["tail_semantic_rows_with_nonzero_measurement"] += any(cells[k] != 0 for k in "BCDEFGHIJKLMNOP")
        elif name == "neuronal" and tail:
            if (cells.get("A") and numeric(cells, "B", "C", "E") and
                0 <= cells["B"] <= cells["C"] and pvalues(cells, "J", "K")):
                counts["tail_semantic_rows"] += 1
                tail_markers.add((cells["A"], cells["B"], cells["C"]))
                tail_pvalues.add(cells["J"])
        elif name == "0vs5_dmCpGs" and tail:
            if (cells.get("E") and cells.get("B") and
                numeric(cells, "C", "K") and cells["C"] >= 0 and pvalues(cells, "N", "O")):
                counts["tail_semantic_rows"] += 1
                tail_markers.add(cells["E"])
                tail_pvalues.add(cells["N"])
                probe = str(cells["E"])
                if re.fullmatch(r"cg\d{8}", probe):
                    probe_formats["canonical_cg"] += 1
                elif probe.startswith("ch."):
                    probe_formats["ch_dot_prefix"] += 1
                elif re.fullmatch(r"rs\d+", probe):
                    probe_formats["rs_prefix_digits"] += 1
                else:
                    probe_formats["other_nonempty"] += 1
        sheet_data.clear()
    checked = {"sheet": name, "declared_dimension": dimension, "last_cell_xml_row": last_referenced,
               "last_populated_row": last_nonblank, "populated_rows_total": counts["populated_rows_total"],
               "populated_rows_beyond": counts["populated_rows_beyond"],
               "rows_beyond_with_two_or_more_nonblank_cells": counts["rows_beyond_with_two_or_more_nonblank_cells"],
               "tail_semantic_rows": counts["tail_semantic_rows"]}
    if name in {"Sheet3", "Sheet4"}:
        checked.update({"gene_labels_whole_sheet": count_pairs(pairs_all),
                        "gene_labels_first_65536": count_pairs(pairs_prefix),
                        "gene_labels_beyond": count_pairs(pairs_tail),
                        "tail_semantic_rows_with_nonzero_measurement": counts["tail_semantic_rows_with_nonzero_measurement"]})
    else:
        checked.update({"distinct_tail_markers_or_intervals": len(tail_markers),
                        "distinct_numeric_tail_p_values": len(tail_pvalues)})
        if name == "0vs5_dmCpGs":
            checked["tail_probe_label_formats"] = dict(probe_formats)
    return checked, label_hash.hexdigest()


def audit(root):
    result = {}
    for pmcid, filename, expected, names in BOOKS:
        path = root / pmcid / filename
        with path.open("rb") as file:
            checksum = hashlib.file_digest(file, "sha256").hexdigest()
        if checksum != expected:
            raise ValueError(f"Unexpected SHA-256 for {filename}")
        record = {"filename": filename, "sha256": checksum, "sheets": []}
        with zipfile.ZipFile(path) as book:
            catalog = ET.fromstring(book.read("xl/workbook.xml"))
            ids = {s.get("name"): s.get(R + "id") for s in catalog.iter(S + "sheet")}
            rels = {r.get("Id"): r.get("Target") for r in ET.fromstring(book.read("xl/_rels/workbook.xml.rels"))}
            strings = read_shared(book)
            label_digests = []
            for name in names:
                member = rels[ids[name]]
                member = member.lstrip("/") if member.startswith("/") else posixpath.normpath(posixpath.join("xl", member))
                with book.open(member) as data:
                    observed, label_digest = examine(data, strings, name)
                record["sheets"].append(observed)
                label_digests.append(label_digest)
            if pmcid == "PMC4807923":
                record["both_sheets_same_gene_labels_in_same_order"] = len(set(label_digests)) == 1
        result[pmcid] = record
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("files", type=Path)
    print(json.dumps(audit(parser.parse_args().files), indent=2))
