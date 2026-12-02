"""Count sample slots and pathway labels in the published Figure 9 vector artwork.

Usage: python replay_skin.py PAPER.pdf DataSheet9.xlsx
Requires openpyxl, pdftocairo and pdftotext. Tested with Poppler 26.08.0.
Only aggregate counts and public pathway labels are reported.
"""

import argparse
import hashlib
import json
import re
import subprocess
import tempfile
import xml.etree.ElementTree as ET
from pathlib import Path

import openpyxl


PATH_RECT = re.compile(r"M ([\d.]+) ([\d.]+) L ([\d.]+) ([\d.]+) L ([\d.]+) ([\d.]+) L ([\d.]+) ([\d.]+) Z")
AGE_GROUPS = ("Young", "Aging I", "Old")


def sample_slots(artwork):
    # Sources are the native PDF rectangles. Across the expression area of
    # this fixed page, each sample rectangle is about 0.41 PDF points wide.
    # Test ten traversals so vertical merging of similar colors cannot
    # silently create an apparent extra or missing sample location.
    cross_sections = {y: set() for y in (195, 205, 215, 225, 232, 260, 300, 410, 430, 440)}
    for path in ET.parse(artwork).iter("{http://www.w3.org/2000/svg}path"):
        points = PATH_RECT.match(path.get("d", ""))
        if points is None:
            continue
        x0, y0, x1, y1, x2, y2, x3, y3 = map(float, points.groups())
        if (y0, y2, x0, x2) != (y1, y3, x3, x1) or not 0.40 < abs(x2 - x0) < 0.42:
            continue
        for y, positions in cross_sections.items():
            if min(y0, y2) < y < max(y0, y2):
                positions.add(min(x0, x2))
    positions, *others = cross_sections.values()
    assert positions and all(s == positions for s in others)
    ordered = sorted(positions)
    spacing = [b - a for a, b in zip(ordered, ordered[1:])]
    assert all(0.40 < w < 0.42 or 2.60 < w < 2.63 for w in spacing)
    breaks = [0, *(i for i, width in enumerate(spacing, 1) if width > 1.0), len(ordered)]
    # The red, blue and green age-band legend fixes the left-to-right group order.
    sizes = [b - a for a, b in zip(breaks, breaks[1:])]
    return dict(zip(AGE_GROUPS, sizes, strict=True))


def compare(pdf, appendix):
    for path, expected in ((pdf, "e1ccfdffbd3330bd0124cbfae48f41d74f0dd0a30137ff69db13f6e928559046"),
                           (appendix, "1ec3ed62e8d3546a2ca9e9682ffe9eb821126fd5e580e8843f2f91c09d228be1")):
        with path.open("rb") as stream:
            assert hashlib.file_digest(stream, "sha256").hexdigest() == expected, path
    with tempfile.TemporaryDirectory() as workspace:
        artwork = Path(workspace, "figure9.svg")
        subprocess.run(["pdftocairo", "-svg", "-f", "10", "-l", "10", str(pdf), str(artwork)], check=True)
        plotted = sample_slots(artwork)
    text = subprocess.check_output(["pdftotext", "-layout", "-f", "10", "-l", "10", str(pdf), "-"], text=True)
    labels, caption_and_body = text.split("FIGURE 9", 1)
    assert "59" in caption_and_body
    figure_pathways = {"ko" + n for n in re.findall(r"ko\s?(\d{5})", labels)}
    book = openpyxl.load_workbook(appendix, read_only=True, data_only=True)
    sample_counts, pathways = {}, {}
    for group in AGE_GROUPS:
        pathways[group] = set()
        for row in book[group].values:
            if row[0] == "ko number":
                sample_headers = [value for value in row[3:] if value is not None]
                assert len(set(sample_headers)) == len(sample_headers)
                sample_counts[group] = len(sample_headers)
            elif isinstance(row[0], str) and re.fullmatch(r"ko\d{5}", row[0]):
                pathways[group].add(row[0])
    book.close()
    appendix_pathways = set.union(*pathways.values())
    return {"figure_sample_positions": plotted, "appendix_sample_headers": sample_counts,
            "figure_pathways": len(figure_pathways), "appendix_distinct_pathways": len(appendix_pathways),
            "appendix_pathways_by_group": {g: len(s) for g, s in pathways.items()},
            "figure_only_pathways": sorted(figure_pathways - appendix_pathways),
            "appendix_only_pathways": sorted(appendix_pathways - figure_pathways)}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("paper", type=Path)
    parser.add_argument("appendix", type=Path)
    args = parser.parse_args()
    print(json.dumps(compare(args.paper, args.appendix), indent=2))
