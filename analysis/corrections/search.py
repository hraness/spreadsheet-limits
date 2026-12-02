"""Freeze discovery results. Usage: python search.py CACHE OUTPUT_DIRECTORY."""

import argparse
import csv
import hashlib
import json
import re
import time
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode
from urllib.request import Request, urlopen
from xml.etree import ElementTree as ET

HERE = Path(__file__).resolve().parent
UA = "Spreadsheet data integrity research (https://github.com/hraness/spreadsheet-limits)"
EPMC = "https://www.ebi.ac.uk/europepmc/webservices/rest/search"
NCBI = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/"
CROSSREF = "https://api.crossref.org/works"


def fetch(url):
    for attempt in range(4):
        try:
            with urlopen(
                Request(url, headers={"User-Agent": UA}), timeout=45
            ) as response:
                return response.read()
        except (HTTPError, URLError, ConnectionError, TimeoutError) as error:
            if isinstance(error, HTTPError) and error.code in (400, 401, 403, 404, 410):
                raise
            if attempt == 3:
                raise
            time.sleep(2**attempt)


def write_table(path, fields, records):
    with path.open("w", newline="", encoding="utf-8") as out:
        writer = csv.DictWriter(
            out, fieldnames=fields, delimiter="\t", lineterminator="\n"
        )
        writer.writeheader()
        writer.writerows(records)


def result(doi="", pmid="", pmcid="", title="", year="", pubtype="", abstract=""):
    return {
        "doi": doi.lower().removeprefix("https://doi.org/").strip(),
        "pmid": str(pmid or ""),
        "pmcid": str(pmcid or "").upper(),
        "title": " ".join((title or "").split()),
        "year": str(year or ""),
        "pubtype": pubtype,
        "abstract": abstract,
    }


def archive_identifiers(hits, cache, output):
    """Look up DOI-less PMC articles in their versioned XML before joining indexes."""
    xml_dir = cache / "identifiers"
    xml_dir.mkdir(exist_ok=True)
    known = {row["pmcid"] for _, row in hits if row["doi"] and row["pmcid"]}
    missing = sorted({row["pmcid"] for _, row in hits if row["pmcid"]} - known)

    def retrieve(pmcid):
        url = f"https://pmc-oa-opendata.s3.amazonaws.com/{pmcid}.1/{pmcid}.1.xml"
        path = xml_dir / (pmcid + ".xml")
        receipt = dict(pmcid=pmcid, pmid="", doi="", status="", url=url, sha256="")
        try:
            if not path.exists():
                path.write_bytes(fetch(url))
        except HTTPError as error:
            if error.code not in (403, 404, 410):
                raise
            receipt["status"] = f"HTTP {error.code}"
            return receipt
        raw = path.read_bytes()
        ids = {
            el.get("pub-id-type"): el.text.strip()
            for el in ET.fromstring(raw).findall("./front/article-meta/article-id")
            if el.text
        }
        if ids.get("pmcid", pmcid) != pmcid:
            raise ValueError("Unexpected archived identifier for " + pmcid)
        receipt.update(
            pmid=ids.get("pmid", ""),
            doi=ids.get("doi", "").lower(),
            status="retrieved",
            sha256=hashlib.sha256(raw).hexdigest(),
        )
        return receipt

    with ThreadPoolExecutor(5) as pool:
        receipts = list(pool.map(retrieve, missing))
    write_table(
        output / "identifier-links.tsv",
        ["pmcid", "pmid", "doi", "status", "url", "sha256"],
        receipts,
    )
    return {r["pmcid"]: r for r in receipts}


def main(cache, output):
    cache.mkdir(parents=True, exist_ok=True)
    pages = cache / "pages"
    pages.mkdir(exist_ok=True)
    output.mkdir(parents=True, exist_ok=True)
    hits, receipts, coverage = [], [], []
    searches = json.loads((HERE / "queries.json").read_text())

    def get(query, label, endpoint, parameters):
        url = endpoint + "?" + urlencode(parameters)
        name = query["id"] + "-" + label
        file = pages / (name + ".json")
        if not file.exists():
            data = fetch(url)
            file.write_bytes(data)
            if query["service"] in ("PubMed", "PMC"):
                time.sleep(0.38)
        raw = file.read_bytes()
        receipts.append(
            dict(
                query=query["id"],
                page=name,
                url=url,
                sha256=hashlib.sha256(raw).hexdigest(),
            )
        )
        return json.loads(raw)

    for query in searches:
        start = len(hits)
        label, source = query["id"], query["service"]
        if source == "Europe PMC":
            cursor = "*"
            while True:
                page = get(
                    query,
                    "1000-" + str(len(hits) - start),
                    EPMC,
                    dict(
                        query=query["query"],
                        format="json",
                        pageSize=1000,
                        cursorMark=cursor,
                        resultType="core",
                    ),
                )
                total = int(page["hitCount"])
                batch = page["resultList"]["result"]
                for r in batch:
                    typ = "|".join(r.get("pubTypeList", {}).get("pubType", []))
                    row = result(
                        r.get("doi", ""),
                        r.get("pmid", ""),
                        r.get("pmcid", ""),
                        r.get("title", ""),
                        r.get("pubYear", ""),
                        typ,
                        r.get("abstractText", ""),
                    )
                    hits.append((label, row))
                nxt = page.get("nextCursorMark")
                if len(hits) - start >= total or not nxt or cursor == nxt:
                    break
                cursor = nxt
        elif source in ("PubMed", "PMC"):
            db = source.lower()
            page = get(
                query,
                "ids",
                NCBI + "esearch.fcgi",
                dict(
                    db=db,
                    term=query["query"],
                    retmode="json",
                    retmax=9999,
                    tool="spreadsheet_integrity",
                ),
            )
            es = page["esearchresult"]
            total = int(es["count"])
            found = es["idlist"]
            if len(found) != total:
                raise ValueError(f"NCBI subset incomplete for {label}")
            for offset in range(0, len(found), 100):
                chunk = found[offset : offset + 100]
                obj = get(
                    query,
                    "summaries-" + str(offset),
                    NCBI + "esummary.fcgi",
                    dict(
                        db=db,
                        id=",".join(chunk),
                        retmode="json",
                        version="2.0",
                        tool="spreadsheet_integrity",
                    ),
                )["result"]
                for uid in chunk:
                    r = obj[uid]
                    ids = {i["idtype"]: i["value"] for i in r.get("articleids", [])}
                    row = result(
                        ids.get("doi", ""),
                        (ids.get("pubmed") or uid)
                        if db == "pubmed"
                        else ids.get("pmid", ""),
                        (ids.get("pmcid") or "PMC" + uid)
                        if db == "pmc"
                        else ids.get("pmc", ""),
                        r.get("title", ""),
                        r.get("pubdate", "")[:4],
                        "|".join(r.get("pubtype", [])),
                    )
                    hits.append((label, row))
        else:
            pg = get(
                query,
                "top",
                CROSSREF,
                {
                    "filter": query["filter"],
                    "query.bibliographic": query["query"],
                    "rows": query["max_rank"],
                    "select": "DOI,title,published,update-to,abstract",
                },
            )
            total = pg["message"]["total-results"]
            for r in pg["message"]["items"]:
                row = result(
                    r["DOI"],
                    title=(r.get("title") or [""])[0],
                    year=r.get("published", {}).get("date-parts", [[""]])[0][0],
                    pubtype="Crossref corrective update",
                    abstract=r.get("abstract", ""),
                )
                hits.append((label, row))
        extracted = len(hits) - start
        if source != "Crossref" and extracted != total:
            raise ValueError(
                f"Incomplete {source} query {label}: {extracted} of {total}"
            )
        coverage.append(
            dict(query=label, service=source, service_hits=total, retained=extracted)
        )
        print(label, extracted, total, flush=True)
    extra = archive_identifiers(hits, cache, output)
    for _, row in hits:
        if row["pmcid"] in extra:
            source = extra[row["pmcid"]]
            for field in ("doi", "pmid"):
                if row[field] and source[field] and row[field] != source[field]:
                    raise ValueError(
                        "Conflicting archive identifier for " + row["pmcid"]
                    )
                row[field] = row[field] or source[field]

    # Compare aliases across sources. A record with PMID but no DOI must merge with its DOI-rich entry.
    parent = {}

    def root(k):
        parent.setdefault(k, k)
        while k != parent[k]:
            parent[k] = parent[parent[k]]
            k = parent[k]
        return k

    def aliases(r):
        tokens = [k + ":" + r[k] for k in ("doi", "pmid", "pmcid") if r[k]]
        return tokens or ["title:" + re.sub(r"\W+", "", r["title"].casefold())]

    for _, r in hits:
        keys = aliases(r)
        for k in keys:
            parent[root(k)] = root(keys[0])
    grouped = defaultdict(list)
    for q, r in hits:
        grouped[root(aliases(r)[0])].append((q, r))
    records = []
    detail = {}
    for group in grouped.values():
        row = {}
        for k in ("doi", "pmid", "pmcid", "title", "year", "pubtype"):
            values = list(dict.fromkeys(r[k] for _, r in group if r[k]))
            if k in ("doi", "pmid", "pmcid") and len(values) > 1:
                raise ValueError(f"Conflicting {k} aliases {values}")
            row[k] = (
                " | ".join(values) if k == "pubtype" else (values[0] if values else "")
            )
        row["record"] = (
            row["doi"] or row["pmid"] or row["pmcid"] or aliases(group[0][1])[0]
        )
        row["queries"] = " | ".join(sorted({q for q, _ in group}))
        detail[row["record"]] = list(
            dict.fromkeys(r["abstract"] for _, r in group if r["abstract"])
        )
        records.append(row)
    # Abstracts and complete registry records stay in the user's chosen cache.
    (cache / "abstracts.json").write_text(json.dumps(detail))
    records.sort(key=lambda r: r["record"])
    fields = ["record", "doi", "pmid", "pmcid", "year", "title", "pubtype", "queries"]
    write_table(cache / "metadata.tsv", fields, records)
    public = [k for k in fields if k != "title"]
    write_table(
        output / "records.tsv", public, ({k: r[k] for k in public} for r in records)
    )
    write_table(
        output / "search-counts.tsv",
        ["query", "service", "service_hits", "retained"],
        coverage,
    )
    write_table(
        output / "search-pages.tsv", ["query", "page", "sha256", "url"], receipts
    )
    print("Unique records", len(records), flush=True)


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("cache", type=Path)
    ap.add_argument("output", type=Path)
    args = ap.parse_args()
    main(args.cache, args.output)
