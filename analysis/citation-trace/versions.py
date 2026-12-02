"""Recover archive versions for citing studies from the same frozen PMC inventory as the sample."""

import argparse
import csv
import gzip
import hashlib
import json
from pathlib import Path
import re


def write_versions(edges, inventory, output):
    root = Path(__file__).resolve().parents[2]
    with gzip.open(edges, "rt", newline="") as stream:
        identifiers = {
            row["pmcid"] for row in csv.DictReader(stream, delimiter="\t")
        } - {""}
    versions = dict.fromkeys(identifiers, 0)
    key = re.compile(rb'"metadata/(PMC\d+)\.(\d+)\.json"')
    for receipt in json.loads((root / "data/provenance/inventory.json").read_text())[
        "files"
    ]:
        file = inventory / Path(receipt["key"]).name
        body = file.read_bytes()
        assert hashlib.md5(body).hexdigest() == receipt["MD5checksum"]
        for record, version in key.findall(gzip.decompress(body)):
            pmc = record.decode()
            if pmc in versions:
                versions[pmc] = max(versions[pmc], int(version))
    with output.open("w") as stream:
        stream.write("pmcid\tversion\n")
        for pmc, version in sorted(versions.items()):
            stream.write(f"{pmc}\t{version or ''}\n")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("edges", "inventory", "output"):
        parser.add_argument(name, type=Path)
    write_versions(**vars(parser.parse_args()))
