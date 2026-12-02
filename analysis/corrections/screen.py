"""Retrieve correction text and screen it for missing spreadsheet or tabular data.

Usage: python screen.py CACHE OUTPUT_DIRECTORY [--workers 6]
Public outputs contain decisions and provenance only. Private passages remain in CACHE.
"""

import argparse
import csv
import gzip
import hashlib
import html
import json
import re
import time
import urllib.request
import xml.etree.ElementTree as ET
from concurrent.futures import ThreadPoolExecutor
from html.parser import HTMLParser
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.parse import quote

from search import UA, write_table

FORMAL_TITLE = re.compile(
    r"^\W*(?:(?:an?|the|author'?s?|publisher'?s?|editor'?s?|editorial|formal|notice of|notice:|republication and)\s+){0,4}(?:correction|erratum|corrigendum|addendum|retraction|expression of concern)\b|\b(?:corrigendum|erratum|retraction notice)\b|\bcorrection(?:\s+notice)?\W*$|^error(?:s)? (?:in|to)\b",
    re.I,
)
FORMAL_TYPE = re.compile(
    r"published erratum|retraction of publication|corrective update|expression of concern|corrigendum|^erratum$",
    re.I,
)
SHEET = re.compile(
    r"\b(?:excel|spreadsheets?|worksheets?|workbooks?|xlsx?|csv|tsv|tab[- ]delimited)\b",
    re.I,
)
LIMIT = re.compile(
    r"\b(?:65[,.\u2009\u202f ]?53[56]|1[,.\u2009\u202f ]?048[,.\u2009\u202f ]?57[56]|16[,.\u2009\u202f ]?38[34]|(?:64|65)\s*k\s*rows|256\s+columns|(?:row|column|file size|size|spreadsheet|software|format|capacity|excel) (?:limit(?:ation)?s?|restrict(?:ion)?s?|capacit(?:y|ies))|(?:maximum number of|too many) (?:rows|columns))\b",
    re.I,
)
CUT = re.compile(
    r"\b(?:truncat(?:e|es|ed|ion)|cut off|cut short|lost during|only the first|only includ(?:ed|es) the first|exceed(?:ed|ing|s)? (?:the |its )?(?:maximum|limit|capacity))\b",
    re.I,
)
LOSS = re.compile(
    r"\b(?:miss(?:ing|ed)|omit(?:ted|ting)?|omissions?|delet(?:ed|ion)|drop(?:ped|ping)|lost|incomplete|exclud(?:ed|ing)|did not include|did not contain|lacked|absent|only (?:some|part|a subset)|left out|not (?:contain|included|appearing|uploaded|present|reported))\b",
    re.I,
)
TABLE = re.compile(
    r"\b(?:rows?|columns?|spreadsheet|worksheet|workbook|tables?|datasets?|data\s+(?:sets?|files?)|source data|supporting information|supplementary|supplemental|supplement|appendix|folders?|files?)\b",
    re.I,
)
ERROR = re.compile(
    r"\b(?:errors?|incorrect(?:ly)?|incorrectness|mistake|miscalculat\w*|inadvertently|accidentally|wrong|duplicat\w*|mislabel\w*|misalign\w*|revers\w*|sort(?:ing|ed)|addressed|recalculat\w*|faulty|transpos\w*|shifted|exchang\w*|instead of)\b",
    re.I,
)
TRANSFER = re.compile(
    r"\b(?:upload\w*|export\w*|import(?:ed|ing)|convert(?:ed|ing)|conversion|file (?:size|format)|copy(?:ing)?|copied|pasting|submission|production process)\b",
    re.I,
)
STRUCTURE = re.compile(
    r"\b(?:rows?|columns?|truncat\w*|incomplete|data loss|lines?)\b", re.I
)


def flat(text):
    return " ".join(html.unescape(re.sub(r"<[^>]*>", " ", text or "")).split())


class TextParagraphs(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.current = None
        self.paragraphs = []

    def handle_starttag(self, tag, attrs):
        if tag == "p":
            self.handle_endtag("p")
            self.current = []

    def handle_endtag(self, tag):
        if tag == "p" and self.current is not None:
            text = " ".join("".join(self.current).split())
            if text:
                self.paragraphs.append(text)
            self.current = None

    def handle_data(self, data):
        if self.current is not None:
            self.current.append(data)


def get(url, max_bytes=9_000_000):
    req = urllib.request.Request(
        url, headers={"User-Agent": UA, "Accept": "application/xml,text/html,*/*"}
    )
    for retry in range(2):
        try:
            with urllib.request.urlopen(req, timeout=13) as resp:
                data = resp.read(max_bytes + 1)
                if len(data) > max_bytes:
                    raise ValueError("file exceeds notice-text retrieval scope")
                return data, resp.geturl()
        except HTTPError as err:
            if err.code not in (408, 429, 500, 502, 503, 504) or retry:
                raise
        except (OSError, TimeoutError):
            if retry:
                raise
        time.sleep(1)


def xml_paragraphs(data):
    root = ET.fromstring(data)
    body = root.find("./body")
    paragraphs = []
    if body is not None:
        for el in body.iter("p"):
            p = " ".join("".join(el.itertext()).split())
            if p:
                paragraphs.append(p)
    if not paragraphs:
        for el in root.findall("./front/article-meta/abstract"):
            text = " ".join("".join(el.itertext()).split())
            if text:
                paragraphs.append(text)
    return root.get("article-type", ""), paragraphs


def prepare(r, cache, abstracts):
    key = r["record"]
    formal = FORMAL_TYPE.search(r["pubtype"]) or FORMAL_TITLE.search(r["title"])
    out = dict(
        record=key,
        stage="",
        text_origin="",
        source_url="",
        sha256="",
        notice_article_type="",
        paragraphs=0,
        flags="",
        screened_passage_numbers="",
        priority_passages="",
    )
    if not formal:
        out["stage"] = "metadata_not_a_notice"
        return out, []
    token = hashlib.sha256(key.encode()).hexdigest()[:20]
    stored = cache / "texts" / (token + ".json.gz")
    if stored.exists():
        obj = json.loads(gzip.decompress(stored.read_bytes()))
    else:
        obj = dict(origin="", url="", sha="", article_type="", paragraphs=[])
        if r["pmcid"]:
            pmc = r["pmcid"]
            full_urls = [
                f"https://pmc-oa-opendata.s3.amazonaws.com/{pmc}.1/{pmc}.1.xml",
                f"https://www.ebi.ac.uk/europepmc/webservices/rest/{pmc}/fullTextXML",
            ]
            for url in full_urls:
                try:
                    data, final = get(url)
                    ty, paragraphs = xml_paragraphs(data)
                except (HTTPError, URLError, OSError, ValueError, ET.ParseError):
                    continue
                if paragraphs:
                    obj = dict(
                        origin="PMC full text",
                        url=url,
                        sha=hashlib.sha256(data).hexdigest(),
                        article_type=ty,
                        paragraphs=paragraphs,
                    )
                    break
        # A substantive abstract can itself be the official notice, especially for brief errata.
        if not obj["paragraphs"]:
            clean = [flat(a) for a in abstracts.get(key, []) if flat(a)]
            if clean and any(len(a) > 100 for a in clean):
                url = (
                    "https://pubmed.ncbi.nlm.nih.gov/" + r["pmid"] + "/"
                    if r["pmid"]
                    else "https://doi.org/" + r["doi"]
                )
                obj = dict(
                    origin="indexed abstract",
                    url=url,
                    sha=hashlib.sha256("\n".join(clean).encode()).hexdigest(),
                    article_type="",
                    paragraphs=clean,
                )
        if not obj["paragraphs"] and r["doi"]:
            url = "https://doi.org/" + quote(r["doi"], safe="/")
            try:
                data, final = get(url)
                if b"<html" in data[:65536].lower() and not any(
                    x in data[:3000].lower()
                    for x in (
                        b"captcha",
                        b"just a moment",
                        b"checking your browser",
                        b"enable javascript and cookies",
                    )
                ):
                    parser = TextParagraphs()
                    parser.feed(data.decode("utf-8", errors="replace"))
                    relevant = [
                        p
                        for p in parser.paragraphs
                        if len(p) > 45
                        and re.search(
                            r"\b(?:original|corrigendum|erratum|correction|corrected|we reported|authors wish|authors regret|retract\w*)\b",
                            p,
                            re.I,
                        )
                    ]
                    if relevant:
                        obj = dict(
                            origin="publisher paragraphs",
                            url=final,
                            sha=hashlib.sha256(data).hexdigest(),
                            article_type="",
                            paragraphs=relevant,
                        )
            except (HTTPError, URLError, OSError, ValueError):
                pass
        stored.write_bytes(
            gzip.compress(json.dumps(obj, ensure_ascii=False).encode(), mtime=0)
        )
    public_url = (
        "https://doi.org/" + r["doi"]
        if obj["origin"] == "publisher paragraphs"
        else obj["url"]
    )
    out.update(
        text_origin=obj["origin"],
        source_url=public_url,
        sha256=obj["sha"],
        notice_article_type=obj["article_type"],
        paragraphs=len(obj["paragraphs"]),
    )
    # Research articles using “correction” in the statistical/methodological sense are kept in the ledger.
    if (
        obj["article_type"]
        in ("research-article", "review-article", "methods-report", "protocol")
        and not FORMAL_TYPE.search(r["pubtype"])
        and not re.search(
            r"correction\s*:|erratum|corrigendum|retraction note", r["title"], re.I
        )
    ):
        out["stage"] = "article_not_a_notice"
        return out, []
    if not obj["paragraphs"]:
        out["stage"] = "no_usable_notice_text"
        return out, []
    found = []
    for i, p in enumerate(obj["paragraphs"], 1):
        signals = []
        if LIMIT.search(p) and TABLE.search(p):
            signals.append("capacity wording or boundary count")
        if CUT.search(p) and TABLE.search(p):
            signals.append("truncation wording")
        if SHEET.search(p) and (
            LOSS.search(p) or ERROR.search(p) or TRANSFER.search(p)
        ):
            signals.append("spreadsheet error or transfer")
        if LOSS.search(p) and TABLE.search(p):
            signals.append("table or file omission")
        if TRANSFER.search(p) and TABLE.search(p) and ERROR.search(p):
            signals.append("file transfer error")
        if signals:
            found.append(dict(paragraph=i, flags=signals, text=p))
    out["flags"] = " | ".join(sorted({v for x in found for v in x["flags"]}))
    out["screened_passage_numbers"] = ",".join(str(x["paragraph"]) for x in found)
    out["priority_passages"] = ",".join(
        str(x["paragraph"])
        for x in found
        if {"capacity wording or boundary count", "truncation wording"}.intersection(
            x["flags"]
        )
        or (
            SHEET.search(x["text"])
            and LOSS.search(x["text"])
            and TABLE.search(x["text"])
            and STRUCTURE.search(x["text"])
        )
    )
    out["stage"] = "candidate" if found else "no_structural_cue_in_notice"
    return out, found


def main(cache, output, workers):
    (cache / "texts").mkdir(exist_ok=True)
    abstracts = json.loads((cache / "abstracts.json").read_text())
    with (cache / "metadata.tsv").open() as f:
        rows = list(csv.DictReader(f, delimiter="\t"))
    out = []
    passages = {}
    with ThreadPoolExecutor(workers) as pool:
        for i, (r, p) in enumerate(
            pool.map(lambda x: prepare(x, cache, abstracts), rows), 1
        ):
            out.append(r)
            if p:
                passages[r["record"]] = p
            if i % 200 == 0:
                print("Screened", i, flush=True)
    write_table(output / "screen.tsv", list(out[0]), out)
    (cache / "passages.json").write_text(json.dumps(passages, ensure_ascii=False))
    print("Candidates", len(passages), "among", len(out), flush=True)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("cache", type=Path)
    p.add_argument("output", type=Path)
    p.add_argument("--workers", type=int, default=6)
    a = p.parse_args()
    main(a.cache, a.output, a.workers)
