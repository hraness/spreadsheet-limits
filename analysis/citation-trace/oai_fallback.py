"""Inspect NCBI's public OAI-PMH full-text format for unresolved Europe PMC requests.

Run after census.py and then repeat the screen using the same cache. Records are
requested sequentially. Only successful XML and structured status receipts are cached.
"""

import csv
import gzip
import hashlib
import json
from pathlib import Path
import sys
import time
from urllib.error import HTTPError
from urllib.request import Request, urlopen
import xml.etree.ElementTree as ET

from census import UA


def main(cache, output):
    folder = cache / "oai"
    folder.mkdir(exist_ok=True)
    with gzip.open(output / "fulltext-screen.tsv.gz", "rt") as stream:
        pending = {
            r["pmcid"]: r
            for r in csv.DictReader(stream, delimiter="\t")
            if r["status"] != "ok"
        }
    for pmc, previous in sorted(pending.items()):
        receipt = folder / (pmc + ".json")
        if receipt.exists():
            continue
        url = (
            "https://pmc.ncbi.nlm.nih.gov/api/oai/v1/mh/?verb=GetRecord&identifier=oai:pubmedcentral.nih.gov:"
            + pmc[3:]
            + "&metadataPrefix=pmc"
        )
        status = "ok"
        try:
            with urlopen(
                Request(url, headers={"User-Agent": UA}), timeout=25
            ) as response:
                body = response.read()
        except HTTPError as error:
            body = error.read()
            status = "HTTP " + str(error.code)
        except OSError as error:
            body = b""
            status = type(error).__name__
        if body:
            try:
                root = ET.fromstring(body)
                error = root.find("{*}error")
                if error is not None:
                    status = "OAI " + str(error.get("code"))
                elif not any(
                    n.tag.rsplit("}", 1)[-1] == "article" for n in root.iter()
                ):
                    status = "No JATS article"
            except ET.ParseError:
                status += " without XML"
        if status == "ok":
            (folder / (pmc + ".xml.gz")).write_bytes(gzip.compress(body, mtime=0))
        record = dict(
            pmcid=pmc,
            europe_status=previous["status"],
            europe_url=previous["xml_url"],
            oai_status=status,
            oai_url=url,
            response_sha256=hashlib.sha256(body).hexdigest() if body else "",
        )
        receipt.write_text(json.dumps(record) + "\n")
        time.sleep(0.4)
    records = [json.loads(p.read_text()) for p in sorted(folder.glob("*.json"))]
    if records:
        with (output / "oai-attempts.tsv").open("w", newline="") as stream:
            writer = csv.DictWriter(
                stream, fieldnames=list(records[0]), delimiter="\t", lineterminator="\n"
            )
            writer.writeheader()
            writer.writerows(records)


if __name__ == "__main__":
    main(Path(sys.argv[1]), Path(sys.argv[2]))
