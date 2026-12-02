"""Extract display names and journals for the supported studies from the hashed JATS articles."""

import argparse
import csv
import hashlib
from pathlib import Path
import xml.etree.ElementTree as ET

from common import PROV, ROOT, rows


def content(element):
    return " ".join("".join(element.itertext()).split()) if element is not None else ""


def bibliography(directory):
    supported = {
        r["pmcid"]
        for r in rows(ROOT / "data/inventory.tsv")
        if r["endpoint_checked_first"] == "True"
    }
    for receipt in rows(PROV / "articles.tsv"):
        pmc = receipt["pmcid"]
        if pmc not in supported:
            continue
        xml = (directory / (pmc + ".xml")).read_bytes()
        assert hashlib.sha256(xml).hexdigest() == receipt["xml_sha256"]
        article = ET.fromstring(xml)
        names = []
        for c in article.findall("./front/article-meta/contrib-group/contrib"):
            if c.get("contrib-type", "author") != "author":
                continue
            surname = content(c.find("name/surname"))
            given = content(c.find("name/given-names"))
            name = " ".join(filter(None, (given, surname))) or content(c.find("collab"))
            if name:
                names.append(name)
        assert names, pmc
        journal = content(
            article.find("./front/journal-meta/journal-title-group/journal-title")
        )
        yield (pmc, names[0], len(names), journal)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("xml", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    with args.output.open("w", newline="", encoding="utf-8") as stream:
        writer = csv.writer(stream, delimiter="\t", lineterminator="\n")
        writer.writerow(("pmcid", "first_author", "credited_authors", "journal"))
        writer.writerows(bibliography(args.xml))
