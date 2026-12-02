"""Inventory the article and every publicly indexed plain-table attachment in the supported cohort."""

import argparse
import hashlib
import json
import re
import sys
import tempfile
import time
import urllib.request
from collections import Counter, defaultdict
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from urllib.parse import parse_qs, quote, unquote, urlsplit
from xml.etree import ElementTree as ET

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from common import rows, save
from trace_articles import inspect

BASE = "https://pmc-oa-opendata.s3.amazonaws.com/"
FORMATS = {".xls", ".xlsx", ".txt", ".csv", ".tsv"}
ACCESSION = re.compile(
    r"\b(?:GSE\d+|PRJ(?:NA|EB|DB)\d+|PXD\d+|E-MTAB-\d+|[SED]RP\d{6,}|EGAS\d+|E-GEOD-\d+)\b",
    re.I,
)
REPOSITORY = re.compile(
    r"https?://(?:www\.)?(?:github\.com|gitlab\.com|bitbucket\.org)/[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+",
    re.I,
)
HREF = "{http://www.w3.org/1999/xlink}href"


def linked_results(root, anchors):
    """Keep JATS locators. A co-mention identifies a place to inspect, not a source of data."""
    anchors = set(anchors)
    matches = 0
    results = set()
    for paragraph in root.findall(".//body//p"):
        refs = [ref for ref in paragraph.iter("xref") if ref.get("rid")]
        if not any(anchors.intersection(ref.get("rid").split()) for ref in refs):
            continue
        matches += 1
        for ref in refs:
            if ref.get("ref-type") in {"fig", "table"}:
                results.update(ref.get("rid").split())
    return matches, " | ".join(sorted(results))


def hashes(path):
    md5, sha = hashlib.md5(), hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            md5.update(block)
            sha.update(block)
    return md5.hexdigest(), sha.hexdigest()


def retrieve(url, target, download, limit=None):
    if target.exists():
        return (
            target,
            target.stat().st_size,
            "measured"
            if not limit or target.stat().st_size <= limit
            else "over size limit",
        )
    if not download:
        raise FileNotFoundError(target)
    target.parent.mkdir(parents=True, exist_ok=True)
    for attempt in range(3):
        try:
            with urllib.request.urlopen(url, timeout=90) as response:
                length = int(response.headers.get("Content-Length") or 0)
                if limit and length > limit:
                    return None, length, "over size limit"
                with tempfile.NamedTemporaryFile(
                    dir=target.parent, delete=False
                ) as stream:
                    temporary = Path(stream.name)
                    try:
                        while chunk := response.read(1024 * 1024):
                            stream.write(chunk)
                            if limit and stream.tell() > limit:
                                return None, length or "", "over size limit"
                        stream.close()
                        temporary.replace(target)
                    finally:
                        temporary.unlink(missing_ok=True)
            return target, target.stat().st_size, "measured"
        except (OSError, TimeoutError):
            if attempt == 2:
                raise
            time.sleep(2**attempt)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("cache", type=Path)
    parser.add_argument(
        "--source-cache",
        type=Path,
        help="Use existing versioned metadata, XML and boundary files",
    )
    parser.add_argument("--download", action="store_true")
    parser.add_argument("--jobs", type=int, default=4)
    parser.add_argument("--out", type=Path, default=HERE)
    args = parser.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)

    def location(part, name):
        old = args.source_cache / part / name if args.source_cache else None
        return old if old and old.is_file() else args.cache / part / name

    cohort = [
        r
        for r in rows(ROOT / "data/inventory.tsv")
        if r["endpoint_checked_first"] == "True"
    ]
    sources = {r["pmcid"]: r for r in rows(ROOT / "data/provenance/articles.tsv")}
    matched = defaultdict(set)
    sheets = defaultdict(set)
    for row in rows(ROOT / "data/provenance/remeasurements.tsv"):
        matched[row["pmcid"]].add(row["file"])
        if row["sheet"]:
            sheets[row["pmcid"]].add(row["sheet"])
    articles, attachments = [], []
    for case in sorted(cohort, key=lambda r: r["pmcid"]):
        pid = case["pmcid"]
        src = sources[pid]
        metadata_url = BASE + f"metadata/{pid}.{src['version']}.json"
        meta, _, _ = retrieve(
            metadata_url, location("metadata", pid + ".json"), args.download
        )
        xml, _, _ = retrieve(
            src["xml_url"], location("xml", pid + ".xml"), args.download
        )
        if hashes(xml)[1] != src["xml_sha256"]:
            raise ValueError("Wrong version of " + pid)
        info = json.loads(meta.read_bytes())
        if (info["pmcid"], str(info["version"])) != (pid, src["version"]):
            raise ValueError("Metadata version mismatch")
        anchors, sections, availability, _, _, _ = inspect(xml, matched[pid])
        root = ET.parse(xml).getroot()
        paragraph_count, result_ids = linked_results(root, anchors)
        parts = (
            list(root.findall(".//body"))
            + list(root.findall(".//back/sec"))
            + list(root.findall(".//back/notes"))
        )
        content = "\n".join(" ".join(part.itertext()) for part in parts)
        links = "\n".join(el.get(HREF, "") for part in parts for el in part.iter())
        types = Counter()
        for item in info["media_urls"]:
            u = urlsplit(item)
            key = unquote(u.path.lstrip("/"))
            name = Path(key).name
            suffix = Path(key).suffix.lower()
            types[suffix] += 1
            if suffix not in FORMATS:
                continue
            attachments.append(
                dict(
                    pmcid=pid,
                    file=name,
                    matched=int(name in matched[pid]),
                    format=suffix,
                    url=BASE + quote(key),
                    archive_md5=parse_qs(u.query)["md5"][0],
                )
            )
        articles.append(
            dict(
                pmcid=pid,
                version=src["version"],
                xml_url=src["xml_url"],
                xml_sha256=src["xml_sha256"],
                metadata_url=metadata_url,
                metadata_sha256=hashes(meta)[1],
                table_attachments=sum(types[s] for s in FORMATS),
                all_media=sum(types.values()),
                matched_attachments=len(matched[pid]),
                attachment_anchors=" | ".join(anchors),
                matched_sheets=" | ".join(sorted(sheets[pid])),
                linked_paragraphs=paragraph_count,
                co_mentioned_figures_or_tables=result_ids,
                referring_sections=" | ".join(sections),
                availability_anchors=" | ".join(availability),
                accession_mentions=" | ".join(
                    sorted(set(x.upper() for x in ACCESSION.findall(content)))
                ),
                repository_mentions=" | ".join(
                    sorted(
                        {
                            v.rstrip(".")
                            for v in REPOSITORY.findall(content + "\n" + links)
                        }
                    )
                ),
            )
        )

    def measure(record):
        path = location("files", Path(record["pmcid"]) / record["file"])
        path, size, status = retrieve(record["url"], path, args.download, 300_000_000)
        checksum = ""
        if status == "measured":
            md5, checksum = hashes(path)
            if md5 != record["archive_md5"]:
                raise ValueError("Attachment digest mismatch " + record["url"])
        return {**record, "bytes": size, "sha256": checksum, "status": status}

    attachments.sort(key=lambda r: (r["pmcid"], r["file"]))
    with ThreadPoolExecutor(args.jobs) as pool:
        records = list(pool.map(measure, attachments))
    save(args.out / "cohort.tsv", articles)
    save(args.out / "attachments.tsv", records)
    print(
        len(articles),
        "articles;",
        len(records),
        "attachments;",
        dict(Counter(x["status"] for x in records)),
    )


if __name__ == "__main__":
    main()
