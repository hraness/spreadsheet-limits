"""Verify cohort coverage, correction decisions and regenerated release tables offline."""

import json
import sys
import tempfile
from collections import Counter
from pathlib import Path

from common import ROOT, rows

IMPACT = ROOT / "analysis/result-impact"
NOTICES = ROOT / "analysis/corrections"
sys.path.insert(0, str(IMPACT))
from summarize import build


def keyed(path, key):
    records = rows(path)
    result = {row[key]: row for row in records}
    assert len(result) == len(records), path.name
    return result


def check():
    with tempfile.TemporaryDirectory() as tmp:
        build(Path(tmp))
        for name in ("follow-up.tsv", "formats.tsv", "sensitivity.tsv"):
            assert (Path(tmp) / name).read_bytes() == (IMPACT / name).read_bytes(), name
    cohort = keyed(IMPACT / "cohort.tsv", "pmcid")
    articles = keyed(ROOT / "data/provenance/articles.tsv", "pmcid")
    for pid, source in cohort.items():
        assert source["xml_sha256"] == articles[pid]["xml_sha256"]
        assert source["version"] == articles[pid]["version"]
    files = rows(IMPACT / "attachments.tsv")
    assert len({(f["pmcid"], f["file"]) for f in files}) == len(files) == 548
    assert all(len(f["sha256"]) == 64 and len(f["archive_md5"]) == 32 for f in files)
    names = {(f["pmcid"], f["file"]) for f in files if f["matched"] == "1"}
    expected = {
        (r["pmcid"], r["file"])
        for r in rows(ROOT / "data/provenance/remeasurements.tsv")
        if r["pmcid"] in cohort
    }
    assert names == expected
    outcomes = Counter(r["outcome"] for r in rows(IMPACT / "follow-up.tsv"))
    assert outcomes == {
        "Broader analysis evidenced": 14,
        "Restricted analysis supported": 1,
        "Broader source available": 1,
        "Published inventory accounted for": 1,
        "Unresolved": 72,
    }
    replays = json.loads((IMPACT / "replays.json").read_text())
    assert len(replays) == 7 and set(replays) <= set(cohort)
    search = keyed(NOTICES / "records.tsv", "record")
    screen = keyed(NOTICES / "screen.tsv", "record")
    adjudicated = keyed(NOTICES / "adjudications.tsv", "record")
    assert set(screen) == set(search) and len(screen) == 2223
    assert set(adjudicated) == {k for k, r in screen.items() if r["priority_passages"]}
    assert len(adjudicated) == 27
    assert sum(r["stage"] == "candidate" for r in screen.values()) == 406
    affirmative = {
        k
        for k, r in adjudicated.items()
        if r["decision"]
        in {
            "Documented worksheet boundary",
            "Measured worksheet boundary in a corrected file",
        }
    }
    assert affirmative == {
        "PMC1994714",
        "10.1038/srep21355",
        "10.1038/s41467-022-30446-w",
    }
    measured = json.loads((NOTICES / "replacement-measurements.json").read_text())
    assert measured["genographic"] == {
        "identical_prefix": 16384,
        "identical_suffix": 23,
        "inserted_rows": 4761,
        "distinct_added_keys_absent_from_initial": 4761,
    }
    print(
        "Verified article and attachment coverage, outcome and format counts, correction receipts and decisions."
    )


if __name__ == "__main__":
    check()
