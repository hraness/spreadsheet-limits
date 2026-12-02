"""Recover the exact original draw from the pinned public PMC inventory."""
import argparse
import concurrent.futures
import gzip
import hashlib
import json
from pathlib import Path
import re
import urllib.request

ROOT = Path(__file__).resolve().parents[1]
BASE = "https://pmc-oa-opendata.s3.amazonaws.com/"
EXPECTED = "837ba1adbea5a74e3163a8ab1d85057a932f43448ce02a23478bcf6a00c8c80f"


def main():
    import random
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("cache", type=Path)
    args = parser.parse_args()
    args.cache.mkdir(parents=True, exist_ok=True)
    manifest = json.loads((ROOT / "data/provenance/inventory.json").read_text())

    def inventory(entry):
        path = args.cache / Path(entry["key"]).name
        if not path.exists():
            with urllib.request.urlopen(BASE + entry["key"], timeout=180) as src:
                body = src.read()
            if hashlib.md5(body).hexdigest() != entry["MD5checksum"]:
                raise ValueError(entry["key"])
            path.write_bytes(body)
        if hashlib.md5(path.read_bytes()).hexdigest() != entry["MD5checksum"]:
            raise ValueError(path)
        return path

    latest = {}
    pattern = re.compile(rb'"metadata/(PMC\d+)\.(\d+)\.json"')
    with concurrent.futures.ThreadPoolExecutor(4) as pool:
        for path in pool.map(inventory, manifest["files"]):
            with gzip.open(path) as rows:
                for line in rows:
                    match = pattern.search(line)
                    if match:
                        pid, version = match[1], int(match[2])
                        latest[pid] = max(version, latest.get(pid, 0))
    picked = random.Random(20261201).sample(sorted(latest), 1_000_000)
    body = str(len(latest)).encode() + b"\n" + b"".join(
        pid + b"\t" + str(latest[pid]).encode() + b"\n"
        for pid in sorted(picked, key=lambda s: int(s[3:])))
    digest = hashlib.sha256(body).hexdigest()
    if digest != EXPECTED:
        raise ValueError(f"Recovered draw does not match the original: {digest}")
    target = ROOT / "data/provenance/sample.tsv.gz"
    target.write_bytes(gzip.compress(body, compresslevel=9, mtime=0))
    print(f"{len(picked):,} sampled articles from {len(latest):,}; SHA-256 {digest}")


if __name__ == "__main__":
    main()
