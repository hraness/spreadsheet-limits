"""Refresh file receipts from PMC and bibliographic records from OpenAlex and Crossref."""
import argparse
from concurrent.futures import ThreadPoolExecutor
import gzip
import hashlib
import json
from pathlib import Path
import time
import tempfile
from urllib.error import HTTPError
from urllib.parse import parse_qs, quote, urlencode, unquote, urlsplit
import urllib.request
from common import boundary_sheets, decisions, LOSS, PROV, rows, save

BASE = "https://pmc-oa-opendata.s3.amazonaws.com/"
AGENT = "spreadsheet-limits/1.0 (https://github.com/hraness/spreadsheet-limits)"


def fetch(url, path):
    if path.exists():
        return path.read_bytes()
    path.parent.mkdir(parents=True, exist_ok=True)
    for attempt in range(4):
        try:
            request = urllib.request.Request(url, headers={"User-Agent": AGENT})
            with urllib.request.urlopen(request, timeout=100) as response:
                body = response.read()
            with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as tmp:
                tmp.write(body)
            Path(tmp.name).replace(path)
            return body
        except HTTPError as error:
            if error.code not in (429, 500, 502, 503, 504) or attempt == 3:
                raise
        except OSError:
            if attempt == 3:
                raise
        time.sleep(2 ** (attempt + 1))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("cache", type=Path)
    parser.add_argument("--index", choices=["pmc", "citations", "corrections"], required=True)
    parser.add_argument("--workbooks", action="store_true", help="Hash every boundary file in a first-reader probable-loss article")
    parser.add_argument("--as-of", required=True, help="Retrieval date (use a fresh cache for a new citation snapshot)")
    opt = parser.parse_args()
    output = opt.cache / "receipts" / opt.as_of
    output.mkdir(parents=True, exist_ok=True)
    xml_receipts = {r["pmcid"]:r["xml_sha256"] for r in rows(PROV/"articles.tsv")}
    file_receipts = {(r["pmcid"],r["file"]):r for r in rows(PROV/"files.tsv")}
    cases = decisions()
    ids = sorted({p for p, k in cases})
    with gzip.open(PROV / "sample.tsv.gz", "rt") as f:
        next(f)
        version = dict(line.strip().split("\t") for line in f)
    sheets = boundary_sheets()
    loss = {p for (p, k), d in cases.items() if d.get("first") == LOSS}
    files = {p: {f for pid, _, f, _ in sheets if p == pid} for p in ids}

    def get_article(p):
        v = version[p]
        url = f"{BASE}metadata/{p}.{v}.json"
        meta = json.loads(fetch(url, opt.cache / "metadata" / (p + ".json")))
        if (meta["pmcid"], str(meta["version"])) != (p, v):
            raise ValueError(f"Metadata identity changed: {p} v{v}")
        return meta

    def doi_for(p):
        return get_article(p).get("doi") or ""

    def pmc(p):
        meta = get_article(p)
        v = version[p]
        xml = (meta.get("xml_url") or "").split("?")[0].replace("s3://pmc-oa-opendata/", BASE)
        xml_hash = ""
        if xml:
            body = fetch(xml, opt.cache / "xml" / (p + ".xml"))
            xml_hash = hashlib.sha256(body).hexdigest()
        if xml_hash != xml_receipts[p]:
            raise ValueError(f"{p}: article XML differs from the release")
        result = []
        for u in meta.get("media_urls") or []:
            key = unquote(urlsplit(u).path.lstrip("/"))
            filename = key.split("/", 1)[1]
            if filename not in files[p]:
                continue
            src = BASE + quote(key, safe="/")
            md5 = parse_qs(urlsplit(u).query).get("md5", [""])[0]
            frozen = file_receipts[p, filename]
            if (md5, src) != (frozen["pmc_md5"], frozen["url"]):
                raise ValueError(f"{p} {filename}: archive metadata differs from the release")
            digest, size = frozen["sha256"], frozen["bytes"]
            if p in loss and opt.workbooks:
                body = fetch(src, opt.cache / "files" / p / filename)
                if md5 and hashlib.md5(body).hexdigest() != md5:
                    raise ValueError(f"{p} {filename}: PMC MD5 mismatch")
                digest, size = hashlib.sha256(body).hexdigest(), len(body)
                if (digest, str(size)) != (frozen["sha256"], frozen["bytes"]):
                    raise ValueError(f"{p} {filename}: attachment differs from the release")
            result.append(dict(pmcid=p, version=v, file=filename, url=src, pmc_md5=md5, sha256=digest, bytes=size))
        missing = files[p] - {r["file"] for r in result}
        if missing:
            raise ValueError(f"{p}: unresolved file names {missing}")
        return (dict(pmcid=p, version=v, doi=meta.get("doi") or "", title=meta["title"], citation=meta.get("citation"),
                     license=meta.get("license_code"), xml_url=xml, xml_sha256=xml_hash, pmc_retracted=meta.get("is_retracted")), result)

    def corrections(p):
        doi = doi_for(p)
        if not doi:
            return dict(pmcid=p, doi="", status="no DOI", updates="", date=opt.as_of)
        try:
            url = "https://api.crossref.org/works?" + urlencode({
                "filter": "updates:" + doi, "rows": 100, "select": "DOI,update-to,title"})
            obj = json.loads(fetch(url, opt.cache / "crossref" / (p + ".json")))["message"]
            related = [(rel.get("type", "update"), a["DOI"]) for a in obj["items"]
                       for rel in a.get("update-to", []) if rel.get("DOI", "").lower() == doi.lower()]
            return dict(pmcid=p, doi=doi, status="queried", updates=" | ".join(k + " " + d for k,d in related), date=opt.as_of)
        except HTTPError as error:
            return dict(pmcid=p, doi=doi, status=f"HTTP {error.code}", updates="", date=opt.as_of)

    def citations(p):
        doi = doi_for(p)
        pmid = get_article(p).get("pmid")
        ident = "https://doi.org/" + doi if doi else f"pmid:{pmid}"
        url = "https://api.openalex.org/works/" + quote(ident, safe=":/") + "?" + urlencode({"select": "id,doi,title,cited_by_count"})
        try:
            obj = json.loads(fetch(url, opt.cache / "openalex" / (p + ".json")))
            return dict(pmcid=p, doi=doi, work=obj["id"], cited_by=obj["cited_by_count"], status="indexed", date=opt.as_of)
        except HTTPError as error:
            return dict(pmcid=p, doi=doi, work="", cited_by="", status=f"HTTP {error.code}", date=opt.as_of)

    with ThreadPoolExecutor(5 if opt.index == "pmc" else 3) as pool:
        if opt.index == "pmc":
            result = list(pool.map(pmc, ids))
            save(output / "articles.tsv", (a for a, _ in result))
            save(output / "files.tsv", (f for _, group in result for f in sorted(group, key=lambda v:v["file"])))
        elif opt.index == "citations":
            save(output / "citations.tsv", pool.map(citations, ids))
        else:
            save(output / "crossref.tsv", pool.map(corrections, sorted(loss)))
    print(f"{opt.index}: receipts for {len(loss) if opt.index == 'corrections' else len(ids)} articles in {output}")


if __name__ == "__main__":
    main()
