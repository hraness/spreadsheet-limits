"""Compare the saved Fig. 1C plot data to the PMC11271586 source workbook.

Usage: python replay_reef.py power_law_linear_fig.rds SOURCE_DATA.xlsx
The hash checks fix the serialization layout used by this small read-only decoder.
Only aggregate counts leave the process.
"""

import argparse
import array
import gzip
import hashlib
import json
import math
import struct
import sys
import xml.etree.ElementTree as ET
import zipfile
from pathlib import Path


PLOT_SHA = "c43252a98a7183869876d3bac41eab88b25b216845b2190d118600fc67c9405a"
SHEET_SHA = "21fcf6e3ec694a137d687b1bdcc8ce42b292e4b63610238fcb0ad48209468b9b"
SHEET_NS = "{http://schemas.openxmlformats.org/spreadsheetml/2006/main}"
COLUMNS = ("LogBiomassKGMean", "LogFecunditySD", ".row", ".chain", ".iteration", ".draw", ".prediction")
RETAINED = 1_048_575


def verify(path, expected):
    with path.open("rb") as stream:
        actual = hashlib.file_digest(stream, "sha256").hexdigest()
    if actual != expected:
        raise ValueError(f"Unexpected SHA-256 for {path.name}: {actual}")


def read_plot(path):
    # Version-3 XDR serializes this ggplot as a list. Its first element is
    # the seven-column data frame used by ggplot and by the figure exporter.
    with gzip.open(path, "rb") as plot:
        head = plot.read(39)
        assert head.startswith(b"X\n") and struct.unpack(">4i", head[-16:]) == (787, 11, 787, 7)
        columns, lengths = [], []
        for name in COLUMNS:
            tag, count = struct.unpack(">2i", plot.read(8))
            assert tag in (13, 14) and count >= RETAINED, (name, tag, count)
            data = array.array("d" if tag == 14 else "i")
            assert data.itemsize == (8 if tag == 14 else 4)
            data.frombytes(plot.read(RETAINED * data.itemsize))
            if sys.byteorder == "little":
                data.byteswap()
            plot.seek((count - RETAINED) * data.itemsize, 1)
            columns.append(data)
            lengths.append(count)
        attributes = plot.read(340)
        assert all(name.encode() in attributes for name in COLUMNS)
        assert len(set(lengths)) == 1
    return columns, lengths[0]


def compare(plot_path, sheet_path):
    verify(plot_path, PLOT_SHA)
    verify(sheet_path, SHEET_SHA)
    columns, model_rows = read_plot(plot_path)
    matches = [0] * len(COLUMNS)
    sheet_rows = 0
    with zipfile.ZipFile(sheet_path) as book:
        strings = ["".join(node.itertext()) for node in ET.fromstring(book.read("xl/sharedStrings.xml"))]
        with book.open("xl/worksheets/sheet4.xml") as sheet:
            for event, node in ET.iterparse(sheet, events=("start", "end")):
                if event == "start" and node.tag == SHEET_NS + "sheetData":
                    parent = node
                if event != "end" or node.tag != SHEET_NS + "row":
                    continue
                rownum = int(node.get("r"))
                if rownum == 1:
                    assert tuple(strings[int(c.findtext(SHEET_NS + "v"))] for c in node) == COLUMNS
                else:
                    index = rownum - 2
                    assert index == sheet_rows
                    cells = {ord(c.get("r")[0]) - ord("A"): float(c.findtext(SHEET_NS + "v"))
                             for c in node if c.find(SHEET_NS + "v") is not None}
                    for j, col in enumerate(columns):
                        value = col[index]
                        if j not in cells:
                            equal = value == -2_147_483_648
                        else:
                            equal = math.isclose(value, cells[j], rel_tol=1e-12, abs_tol=1e-12)
                        matches[j] += int(equal)
                    sheet_rows += 1
                parent.clear()
    assert sheet_rows == RETAINED
    return {"model_draw_rows": model_rows, "sheet_draw_rows": sheet_rows,
            "absent_row_coordinates": model_rows - sheet_rows,
            "matching_cells_per_column": dict(zip(COLUMNS, matches, strict=True)),
            "relative_and_absolute_tolerance": 1e-12}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("plot", type=Path)
    parser.add_argument("sheet", type=Path)
    args = parser.parse_args()
    print(json.dumps(compare(args.plot, args.sheet), indent=2))
