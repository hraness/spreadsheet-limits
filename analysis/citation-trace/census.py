"""Enumerate incoming citations in two indexes, then find article-specific XML pointers.

Run: python census.py CACHE OUTPUT. Use an empty cache and separate output for a new snapshot.
Raw API pages and full text stay in CACHE. Public tables include bibliographic metadata and locators.
"""

import argparse
from collections import Counter, defaultdict
from concurrent.futures import ThreadPoolExecutor, as_completed
import csv
import gzip
import hashlib
import io
import json
from pathlib import Path
import re
import time
import unicodedata
from urllib.error import HTTPError, URLError
from urllib.parse import unquote, urlencode
from urllib.request import Request, urlopen
import xml.etree.ElementTree as ET

SEEDS = {
    "spatial": (
        "PMC6765407",
        "31501547",
        "10.1038/s41592-019-0548-y",
        "W2972983657",
        "High-definition spatial transcriptomics for in situ tissue profiling",
        r"NIHMS1536533.supplement.[46]\b|41592_2019_548_MOESM[68]\b|41592_2019_548_MOESM[68]_",
        r"SCP420|GSE130682",
        r"(?:supp(?:lementary|lemental)?\.?|source)\s*(?:data\s*)?(?:table|data|file)\s*s?0?[46]\b|(?:table|data)\s*S[46]\b",
    ),
    "plasma": (
        "PMC7061455",
        "31768066",
        "10.1038/s41591-019-0652-7",
        "W2990870977",
        "High-intensity sequencing reveals the sources of plasma circulating cell-free DNA variants",
        r"1541314_SourceDataExtFig3|41591_2019_652_MOESM11",
        r"EGAD00001005302|EGAS00001003755",
        r"extended\s+data\s+fig(?:ure)?s?\.?\s*3[\s,.(–-]*[cd]\b",
    ),
    "oral": (
        "PMC4817710",
        "25325381",
        "10.1038/ismej.2014.195",
        "W2079520182",
        "Minimum entropy decomposition: Unsupervised oligotyping for sensitive partitioning of high-throughput marker gene sequences",
        r"ismej2014195x6|41396_2015_BFismej2014195_MOESM40",
        r"hmp-oral-microbiota",
        r"(?:supp(?:lementary|lemental)?\.?|source)\s*(?:data\s*)?(?:table|data|file)\s*s?0?3\b|table\s*S3\b",
    ),
    "ovarian": (
        "PMC9107348",
        "35568777",
        "10.1007/s12032-022-01665-4",
        "W4280496184",
        "A bioinformatic analysis of WFDC2 (HE4) expression in high grade serous ovarian cancer reveals tumor-specific changes in metabolic and extracellular matrix gene expression",
        r"12032_2022_1665_MOESM6",
        r"16924132|DepMap.{0,12}21Q4",
        r"fig(?:ure)?\.?\s*6[\s,.(–-]*[DEF]\b|(?:table|data)\s*S[5-8]\b",
    ),
}
EP = "https://www.ebi.ac.uk/europepmc/webservices/rest/"
OA = "https://api.openalex.org/works"
UA = "Hraness citation provenance study (https://github.com/hraness/spreadsheet-limits)"


def request(url):
    for retry in range(4):
        try:
            with urlopen(Request(url, headers={"User-Agent": UA}), timeout=35) as resp:
                return resp.read()
        except HTTPError as exc:
            if exc.code in (400, 401, 403, 404, 410):
                raise
            if retry == 3:
                raise
        except (URLError, TimeoutError, ConnectionError, OSError):
            if retry == 3:
                raise
        time.sleep(2**retry)


def write_tsv(path, records, fields):
    s = io.StringIO(newline="")
    w = csv.DictWriter(s, fieldnames=fields, delimiter="\t", lineterminator="\n")
    w.writeheader()
    w.writerows(records)
    body = s.getvalue().encode()
    path.write_bytes(
        gzip.compress(body, mtime=0) if path.name.endswith(".gz") else body
    )


def norm(s):
    return "".join(
        ch for ch in unicodedata.normalize("NFKD", s or "").casefold() if ch.isalnum()
    )


def ids(doi="", pmid="", pmcid="", oa=""):
    pmcid = (pmcid or "").rstrip("/").split("/")[-1].upper()
    if pmcid.isdigit():
        pmcid = "PMC" + pmcid
    if pmcid and not re.fullmatch(r"PMC[0-9]+", pmcid):
        raise ValueError(f"Unexpected PMC identifier {pmcid}")
    return dict(
        doi=(doi or "").lower().removeprefix("https://doi.org/").strip(),
        pmid=(pmid or "").rstrip("/").split("/")[-1],
        pmcid=pmcid,
        openalex=(oa or "").split("/")[-1],
    )


def pages(cache, key, service, parameters):
    after = "*"
    for i in range(1000):
        cursor = "page" if service == "OpenAlex" else "cursorMark"
        url = (
            (OA if service == "OpenAlex" else EP + "search")
            + "?"
            + urlencode(
                {**parameters, cursor: (i + 1 if service == "OpenAlex" else after)}
            )
        )
        file = cache / "api" / f"{key}-{service}-page-{i:03d}.json"
        if not file.exists():
            file.write_bytes(request(url))
        obj = json.loads(file.read_bytes())
        records = (
            obj["results"]
            if service == "OpenAlex"
            else obj.get("resultList", {}).get("result", [])
        )
        yield (
            records,
            dict(
                seed=key,
                index=service,
                page=i + 1,
                records=len(records),
                reported_total=(
                    obj["meta"]["count"] if service == "OpenAlex" else obj["hitCount"]
                ),
                sha256=hashlib.sha256(file.read_bytes()).hexdigest(),
                url=url,
            ),
        )
        nxt = str(i + 2) if service == "OpenAlex" else obj.get("nextCursorMark")
        if (
            not records
            or not nxt
            or nxt == after
            or len(records)
            < int(parameters.get("per_page", parameters.get("pageSize")))
        ):
            break
        after = nxt


def index(cache):
    edges = []
    receipts = []
    for key, (pmc, pmid, doi, wid, *_) in SEEDS.items():
        for service, query in [
            (
                "OpenAlex",
                {
                    "filter": "cites:" + wid,
                    "per_page": 100,
                    "select": "id,ids,doi,title,publication_year",
                },
            ),
            (
                "EuropePMC",
                {
                    "query": "CITES:" + pmid + "_med",
                    "pageSize": 500,
                    "resultType": "lite",
                    "format": "json",
                },
            ),
        ]:
            for page, receipt in pages(cache, key, service, query):
                receipts.append(receipt)
                for x in page:
                    if service == "OpenAlex":
                        xid = x.get("ids", {})
                        row = ids(
                            x.get("doi"), xid.get("pmid"), xid.get("pmcid"), x["id"]
                        )
                        title, year = x.get("title", ""), x.get("publication_year", "")
                    else:
                        row = ids(
                            x.get("doi"),
                            x.get("pmid") or (x["id"] if x["source"] == "MED" else ""),
                            x.get("pmcid"),
                        )
                        title, year = x.get("title", ""), x.get("pubYear", "")
                        row["europe_id"] = x["source"] + ":" + x["id"]
                    edges.append(
                        dict(
                            seed=key,
                            index=service,
                            title=title or "",
                            year=year or "",
                            **row,
                        )
                    )
            print(
                key,
                service,
                sum(
                    r["records"]
                    for r in receipts
                    if r["seed"] == key and r["index"] == service
                ),
                flush=True,
            )
    return edges, receipts


def merge(edges):
    parent = {}

    def root(x):
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    def keys(e):
        return [
            k + ":" + e[k]
            for k in ("pmid", "doi", "pmcid", "openalex", "europe_id")
            if e.get(k)
        ]

    for e in edges:
        tokens = keys(e)
        for t in tokens:
            parent.setdefault(t, t)
        for t in tokens[1:]:
            parent[root(t)] = root(tokens[0])
    agg = defaultdict(
        lambda: dict(
            id_map=defaultdict(set), sources=defaultdict(set), titles=[], years=[]
        )
    )
    for e in edges:
        entry = agg[root(keys(e)[0])]
        for k in ("pmid", "doi", "pmcid", "openalex", "europe_id"):
            if e.get(k):
                entry["id_map"][k].add(e[k])
        entry["sources"][e["seed"]].add(e["index"])
        entry["titles"].append(e["title"])
        entry["years"].append(str(e["year"]))
    output = []
    for item in agg.values():
        row = {
            k: " | ".join(sorted(item["id_map"][k]))
            for k in ("pmid", "doi", "pmcid", "openalex", "europe_id")
        }
        row.update(
            title=next((t for t in item["titles"] if t), ""),
            year=next((t for t in item["years"] if t), ""),
        )
        row["key"] = (
            row["pmid"]
            or row["doi"]
            or row["pmcid"]
            or row["openalex"]
            or row["europe_id"]
        )
        for seed, sources in sorted(item["sources"].items()):
            output.append({**row, "seed": seed, "index": " + ".join(sorted(sources))})
    return sorted(output, key=lambda r: (r["seed"], r["key"]))


def xml_body(cache, pmc, version):
    oai = cache / "oai" / (pmc + ".json")
    if oai.exists():
        receipt = json.loads(oai.read_text())
        if receipt["oai_status"] == "ok":
            return (
                "ok",
                gzip.decompress(oai.with_suffix(".xml.gz").read_bytes()),
                receipt["oai_url"],
            )
        return receipt["oai_status"], b"", receipt["oai_url"]
    europe = EP + pmc + "/fullTextXML"
    if version:
        record = pmc + "." + version
        url = (
            "https://pmc-oa-opendata.s3.amazonaws.com/" + record + "/" + record + ".xml"
        )
        dest = cache / "aws" / (record + ".xml.gz")
        if dest.exists():
            return "ok", gzip.decompress(dest.read_bytes()), url
        try:
            body = request(url)
            ET.fromstring(body)
        except (HTTPError, URLError, ET.ParseError, TimeoutError, OSError):
            pass
        else:
            dest.write_bytes(gzip.compress(body, compresslevel=3, mtime=0))
            return "ok", body, url
    path = cache / "xml" / (pmc + ".xml.gz")
    status = cache / "xml" / (pmc + ".status")
    if path.exists():
        return "ok", gzip.decompress(path.read_bytes()), europe
    if status.exists():
        return status.read_text(), b"", europe
    try:
        body = request(EP + pmc + "/fullTextXML")
        ET.fromstring(body)
    except HTTPError as ex:
        if ex.code in (403, 404, 410):
            status.write_text("HTTP " + str(ex.code))
        return "HTTP " + str(ex.code), b"", europe
    except (ET.ParseError, URLError, TimeoutError, ConnectionError, OSError) as ex:
        return type(ex).__name__, b"", europe
    path.write_bytes(gzip.compress(body, compresslevel=3, mtime=0))
    return "ok", body, europe


def words(e):
    return " ".join("".join(e.itertext()).split()) if e is not None else ""


def citing_elements(root, targets, parent):
    """Resolve bibr pointers, including adjacent numbered range endpoints."""
    xrefs = root.findall(".//body//xref")
    located = [x for x in xrefs if targets.intersection(x.get("rid", "").split())]
    ranks = {ref.get("id"): i for i, ref in enumerate(root.findall(".//ref-list//ref"))}
    target_ranks = {ranks[t] for t in targets if t in ranks}
    for x in xrefs:
        if not re.fullmatch(r"\s*[-–—]\s*", x.tail or "") or x not in parent:
            continue
        siblings = list(parent[x])
        i = siblings.index(x)
        if i + 1 == len(siblings):
            continue
        y = siblings[i + 1]
        if y.tag != "xref" or x.get("rid") not in ranks or y.get("rid") not in ranks:
            continue
        a, b = ranks[x.get("rid")], ranks[y.get("rid")]
        left, right = words(x).strip("[](). "), words(y).strip("[](). ")
        if left.isdigit() and right.isdigit() and int(right) - int(left) == b - a:
            if any(a < t < b for t in target_ranks):
                located.append(x)
    result = set()
    for item in located:
        while item in parent and item.tag not in ("p", "caption", "sec", "body"):
            item = parent[item]
        result.add(item)
    return result


def inspect(cache, pmc, seeds, version):
    status, body, url = xml_body(cache, pmc, version)
    root = ET.fromstring(body) if body else None
    if root is not None:
        for node in root.iter():
            node.tag = node.tag.rsplit("}", 1)[-1]
    sha = hashlib.sha256(body).hexdigest() if body else ""
    parent = {c: p for p in root.iter() for c in p} if root is not None else {}
    records = []
    contexts = []
    for key in sorted(seeds):
        _, pmid, doi, wid, title, filename, accession, table = SEEDS[key]
        r = dict(
            seed=key,
            pmcid=pmc,
            status=status,
            xml_url=url,
            xml_sha256=sha,
            matched_references=0,
            citing_paragraphs=0,
            exact_file_in_body=0,
            archive_id_in_body=0,
            table_near_citation=0,
            locators="",
        )
        if root is not None:
            refs = set()
            for ref in root.findall(".//ref-list//ref"):
                rd = {
                    v.strip().lower()
                    for e in ref.findall(".//pub-id")
                    for v in e.itertext()
                }
                if (
                    doi in rd
                    or pmid in rd
                    or doi in words(ref).lower()
                    or norm(title) in norm(words(ref))
                ):
                    if ref.get("id"):
                        refs.add(ref.get("id"))
            r["matched_references"] = len(refs)
            parents = citing_elements(root, refs, parent)
            r["citing_paragraphs"] = len(parents)
            loc = []
            tcount = 0
            # Availability, code and supplementary notes often live in JATS back matter.
            # Exclude bibliographic entries so a source citation alone is not a file pointer.
            excluded = {
                n for ref in root.findall(".//back//ref-list") for n in ref.iter()
            }
            paragraphs = root.findall(".//body//p") + [
                p for p in root.findall(".//back//p") if p not in excluded
            ]
            for p in paragraphs:
                w = words(p)
                a = p
                while a in parent and not a.get("id"):
                    a = parent[a]
                anchor = a.get("id", "")
                hrefs = [
                    unquote(v)
                    for element in p.iter()
                    for k, v in element.attrib.items()
                    if k.endswith("}href") or k == "href"
                ]
                links_and_text = " ".join([w, *hrefs])
                filehit = bool(re.search(filename, links_and_text, re.I))
                acchit = bool(re.search(accession, links_and_text, re.I))
                near = p in parents and bool(re.search(table, w, re.I))
                if filehit:
                    r["exact_file_in_body"] += 1
                if acchit:
                    r["archive_id_in_body"] += 1
                if near:
                    tcount += 1
                if filehit or acchit or near or p in parents:
                    contexts.append(
                        dict(
                            seed=key,
                            pmcid=pmc,
                            anchor=anchor,
                            text=w,
                            hrefs=hrefs,
                            file=filehit,
                            accession=acchit,
                            table=near,
                            ref=p in parents,
                        )
                    )
                    if anchor and (filehit or acchit or near):
                        loc.append(anchor)
            r["table_near_citation"] = tcount
            r["locators"] = " | ".join(dict.fromkeys(loc))
        records.append(r)
    return records, contexts


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("cache", type=Path)
    p.add_argument("output", type=Path)
    p.add_argument("--jobs", type=int, default=5)
    p.add_argument(
        "--versions",
        type=Path,
        required=True,
        help="Frozen highest PMC versions from versions.py",
    )
    o = p.parse_args()
    with o.versions.open() as stream:
        versions = {
            row["pmcid"]: row["version"]
            for row in csv.DictReader(stream, delimiter="\t")
        }
    for d in (o.cache / "api", o.cache / "xml", o.cache / "aws", o.output):
        d.mkdir(parents=True, exist_ok=True)
    edges, logs = index(o.cache)
    joined = merge(edges)
    write_tsv(o.output / "index-pages.tsv", logs, list(logs[0]))
    write_tsv(o.output / "citation-edges.tsv.gz", joined, list(joined[0]))
    pmcs = defaultdict(set)
    for row in joined:
        for pmc in row["pmcid"].split(" | "):
            if pmc:
                pmcs[pmc].add(row["seed"])
    output = []
    with (
        (o.cache / "contexts.jsonl").open("w") as context,
        ThreadPoolExecutor(o.jobs) as pool,
    ):
        futures = [
            pool.submit(inspect, o.cache, k, v, versions.get(k, ""))
            for k, v in sorted(
                pmcs.items(), key=lambda item: ("ovarian" not in item[1], item[0])
            )
        ]
        for i, future in enumerate(as_completed(futures), 1):
            records, contexts = future.result()
            output.extend(records)
            for ctx in contexts:
                context.write(json.dumps(ctx, ensure_ascii=False) + "\n")
            if i % 200 == 0:
                print("Full texts attempted", i, "of", len(pmcs), flush=True)
    output.sort(key=lambda r: (r["seed"], r["pmcid"]))
    write_tsv(o.output / "fulltext-screen.tsv.gz", output, list(output[0]))
    print(Counter(r["status"] for r in output), flush=True)


if __name__ == "__main__":
    main()
