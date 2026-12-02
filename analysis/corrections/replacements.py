"""Measure original and replacement attachments for two notices that use the word truncated."""

import argparse
import csv
import hashlib
import json
from pathlib import Path
import time
from urllib.parse import parse_qs, unquote, urlsplit
from urllib.request import urlopen

import xlrd

ARCHIVE = "https://pmc-oa-opendata.s3.amazonaws.com/"
ARTICLES = {
    "PMC1904368": "pgen.0030104.sd001.xls",
    "PMC1994714": "pgen.0030169.sd001.xls",
    "PMC7108747": "pcbi.1007732.s012.tsv",
    "PMC8664182": "pcbi.1009687.s001.tsv",
}


def fetch(cache, key):
    path = cache / Path(key).name
    if not path.exists():
        for attempt in range(4):
            try:
                with urlopen(ARCHIVE + key, timeout=45) as stream:
                    payload = stream.read()
                path.write_bytes(payload)
                break
            except OSError:
                if attempt == 3:
                    raise
                time.sleep(2**attempt)
    return path


def main(cache):
    cache.mkdir(exist_ok=True, parents=True)
    out = []
    workbooks = {}
    tables = {}
    for pid, name in ARTICLES.items():
        meta = json.loads(fetch(cache, f"metadata/{pid}.1.json").read_bytes())
        (item,) = [u for u in meta["media_urls"] if Path(urlsplit(u).path).name == name]
        url = urlsplit(item)
        key = unquote(url.path.lstrip("/"))
        path = fetch(cache, key)
        blob = path.read_bytes()
        if hashlib.md5(blob).hexdigest() != parse_qs(url.query)["md5"][0]:
            raise ValueError("Archive digest mismatch " + key)
        if path.suffix.lower() == ".xls":
            book = xlrd.open_workbook(path, on_demand=True)
            dimensions = [[s.nrows, s.ncols] for s in book.sheets()]
            workbooks[pid] = book.sheet_by_index(0)
            cell_sizes = {}
        else:
            csv.field_size_limit(len(blob))
            with path.open(encoding="utf-8-sig") as stream:
                records = csv.reader(stream, delimiter="\t")
                table = [row for row in records if any(cell.strip() for cell in row)]
            dimensions = [[len(table), max(map(len, table))]]
            tables[pid] = {r[0]: r[-1].split(",") for r in table[1:]}
            if len(tables[pid]) != len(table) - 1:
                raise ValueError("Species identifiers must be unique")
            lengths = [len(cell) for row in table for cell in row]
            cell_sizes = dict(
                max_characters=max(lengths), cells_at_32767=lengths.count(32767)
            )
        out.append(
            dict(
                pmcid=pid,
                url=ARCHIVE + key,
                sha256=hashlib.sha256(blob).hexdigest(),
                dimensions=dimensions,
                **cell_sizes,
            )
        )
    old, new = workbooks["PMC1904368"], workbooks["PMC1994714"]
    offset = new.nrows - old.nrows
    prefix = 0
    while prefix < old.nrows and old.row_values(prefix) == new.row_values(prefix):
        prefix += 1
    suffix = 0
    while suffix < old.nrows - prefix and old.row_values(
        old.nrows - 1 - suffix
    ) == new.row_values(new.nrows - 1 - suffix):
        suffix += 1
    if prefix + suffix != old.nrows:
        raise ValueError("Additional workbook differences outside insertion")
    inserted = set(new.col_values(0, prefix, prefix + offset))
    a, b = tables["PMC7108747"], tables["PMC8664182"]
    if set(a) != set(b):
        raise ValueError("Taxonomic keys changed")
    changed = [k for k in a if set(a[k]) != set(b[k])]
    return dict(
        sources=out,
        genographic=dict(
            identical_prefix=prefix,
            identical_suffix=suffix,
            inserted_rows=offset,
            distinct_added_keys_absent_from_initial=len(
                inserted - set(old.col_values(0))
            ),
        ),
        accession_list=dict(
            species=len(a),
            changed_accession_sets=len(changed),
            corrected_accessions_absent_from_initial_by_species=sum(
                len(set(b[k]) - set(a[k])) for k in changed
            ),
            initial_cell_lengths_among_changed=sorted(
                {len(",".join(a[k])) for k in changed}
            ),
        ),
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("cache", type=Path)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    result = main(args.cache)
    if args.check:
        assert result == json.loads(
            Path(__file__).with_name("replacement-measurements.json").read_text()
        )
    else:
        print(json.dumps(result, indent=2))
