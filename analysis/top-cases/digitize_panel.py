"""Measure the colored markers in Razavi et al., Extended Data Figure 3c.

Usage: python digitize_panel.py nihms-1541314-f0008.jpg plasma.json
Dependencies: Pillow, numpy.
"""
import argparse
import hashlib
import json
from pathlib import Path
import statistics

import numpy as np
from PIL import Image


IMAGE_SHA256 = "1e1f2a61db33ea803eea9f8e47cf0418f29da85728c89b57f2e407e80013f26e"
MARKER_X = [603, 620, 637, 654, 671, 688, 705, 722, 739, 755, 772, 789]
TICK_ZERO_Y, TICK_EIGHT_Y = 197.6, 17.6
PIXELS_PER_UNIT = (TICK_ZERO_Y - TICK_EIGHT_Y) / 8


def marker_centres(pixels, minimum_chroma):
    """Take the median y value of colored pixels within each marker's x window."""
    centres = []
    for x in MARKER_X:
        window = pixels[10:195, x - 4:x + 5]
        chroma = window.max(axis=2) - window.min(axis=2)
        y, _ = np.where(chroma > minimum_chroma)
        if len(y) < 3:
            raise ValueError(f"Fewer than three colored pixels at x={x}")
        centres.append(10 + statistics.median(y.tolist()))
    return centres


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("image", type=Path)
    parser.add_argument("plasma_result", type=Path)
    args = parser.parse_args()
    digest = hashlib.sha256(args.image.read_bytes()).hexdigest()
    if digest != IMAGE_SHA256:
        parser.error("Use the deposited 800-by-888-pixel image. Its calibration is file-specific.")
    pixels = np.asarray(Image.open(args.image).convert("RGB"), dtype=np.int16)
    means = json.loads(args.plasma_result.read_text())["results"]["c_d_panel_means_left_to_right"]
    expected_y = [TICK_ZERO_Y - PIXELS_PER_UNIT * mean for mean in means]
    records = []
    counts = {}
    for threshold in [25, 33, 40]:
        observed_y = marker_centres(pixels, threshold)
        distances = [abs(a - b) for a, b in zip(observed_y, expected_y)]
        counts[str(threshold)] = {
            str(tolerance): sum(distance > tolerance for distance in distances)
            for tolerance in [9, 10, 11]
        }
        if threshold == 33:
            for i, (y, d, mean) in enumerate(zip(observed_y, distances, means), start=1):
                records.append({
                    "category_left_to_right": i,
                    "marker_centre_y_px": y,
                    "digitized_posterior_mean_x100000": round((TICK_ZERO_Y - y) / PIXELS_PER_UNIT, 3),
                    "workbook_posterior_mean_x100000": round(mean, 3),
                    "discrepancy_px": round(d, 2),
                })
    print(json.dumps({
        "image_sha256": digest,
        "image_url": "https://pmc-oa-opendata.s3.amazonaws.com/PMC7061455.1/nihms-1541314-f0008.jpg",
        "panel": "Extended Data Figure 3c",
        "tick_zero_y_px": TICK_ZERO_Y,
        "tick_eight_y_px": TICK_EIGHT_Y,
        "default_colour_threshold": 33,
        "marker_centres_x_px": MARKER_X,
        "count_exceeding_pixel_tolerance_by_colour_threshold": counts,
        "categories": records,
    }, indent=2))


if __name__ == "__main__":
    main()
