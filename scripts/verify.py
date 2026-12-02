"""Verify the release without live scholarly indexes or third-party source files."""
import gzip
import hashlib
from collections import Counter
from html.parser import HTMLParser
import json
from pathlib import Path
import re
import tempfile
from urllib.parse import unquote, urlsplit

from analyze import build
from check_extents import compare
from common import LOSS, PROV, ROOT, rows

DRAW_SHA = "837ba1adbea5a74e3163a8ab1d85057a932f43448ce02a23478bcf6a00c8c80f"


def check(condition, message):
    if not condition:
        raise ValueError(message)


def digest(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def source_integrity():
    articles = {r["pmcid"]: r for r in rows(PROV / "articles.tsv")}
    sample_hash = hashlib.sha256()
    found = set()
    count = previous = 0
    with gzip.open(PROV / "sample.tsv.gz", "rb") as stream:
        header = stream.readline()
        check(header == b"9389374\n", "Unexpected population")
        sample_hash.update(header)
        for line in stream:
            sample_hash.update(line)
            pid, version = line.rstrip().decode().split("\t")
            numeric = int(pid.removeprefix("PMC"))
            check(numeric > previous and int(version) > 0, "Sample ordering or version")
            previous = numeric
            count += 1
            if pid in articles:
                check(articles[pid]["version"] == version, "Wrong version for " + pid)
                found.add(pid)
    check(count == 1_000_000 and sample_hash.hexdigest() == DRAW_SHA, "Frozen sample digest")
    check(found == set(articles) and len(found) == 244, "Adjudications outside the draw")
    for pid, article in articles.items():
        prefix = f"https://pmc-oa-opendata.s3.amazonaws.com/{pid}.{article['version']}/"
        check(article["xml_url"].startswith(prefix), "Unversioned XML for " + pid)
        check(re.fullmatch("[0-9a-f]{64}", article["xml_sha256"]), "Missing XML SHA-256")
    return found


def evidence_coverage(articles):
    inventory = rows(ROOT / "data/inventory.tsv")
    positive = {r["pmcid"] for r in inventory if r["first_reader"] == LOSS}
    check({r["pmcid"] for r in inventory} == articles, "Inventory membership")
    check(sum(r["endpoint_checked_first"]=="True" for r in inventory)==89 and sum(r["endpoint_checked_both"]=="True" for r in inventory)==79,"Endpoint-corrected cases")
    check(len(positive) == 92 and len(inventory) == len(articles), "Primary case count")
    check(inventory[0]["pmcid"] == "PMC9107348", "Follow-up priority")
    check(sum(r["same_limit_both"] == "True" for r in inventory) == 80, "Agreement cases")
    second = [r for r in inventory if r["second_reader"] != "unread"]
    check(len(second) == 190 and sum(r["second_reader"] == LOSS for r in second) == 92, "Second reading")
    citations = rows(PROV / "citations.tsv")
    check(len(citations) == 244 and all(r["status"] == "indexed" and r["cited_by"].isdigit()
          and r["date"] == "2026-12-02" for r in citations), "Release citation coverage")
    any_reader = {r["pmcid"] for r in inventory if LOSS in (r["first_reader"],r["second_reader"],r["independent_16k"])}
    for file, expected in [(PROV / "article-traces.tsv", articles), (PROV / "crossref.tsv", positive),
                          (ROOT / "data/role-review.tsv", any_reader)]:
        check({r["pmcid"] for r in rows(file)} == expected, "Incomplete coverage in " + file.name)
    files = rows(PROV / "files.tsv")
    measured_files = set()
    nbytes = 0
    for r in files:
        check(r["url"].startswith(f"https://pmc-oa-opendata.s3.amazonaws.com/{r['pmcid']}.{r['version']}/"),
              "Expected a versioned attachment")
        check(re.fullmatch("[0-9a-f]{32}", r["pmc_md5"]), "Missing archive digest")
        if r["pmcid"] in positive:
            check(re.fullmatch("[0-9a-f]{64}", r["sha256"]) and int(r["bytes"]) > 0, "Primary file receipt")
            measured_files.add((r["pmcid"], r["file"]))
            nbytes += int(r["bytes"])
    check(len(files) == 293 and len(measured_files) == 122 and nbytes == 2355218172, "File coverage")
    keys = ("pmcid", "file", "sheet", "check")
    def key(row):
        return tuple(row[k] for k in keys)
    expected = {key(r) for r in rows(ROOT / "data/worksheets.tsv") if r["pmcid"] in positive}
    remeasured = rows(PROV / "remeasurements.tsv")
    check({key(r) for r in remeasured} == expected and len(remeasured) == len(expected), "Remeasurement coverage")
    check({(r["pmcid"],r["file"]) for r in remeasured} == measured_files, "Remeasurement file set")
    check(all(int(r["last_row"]) > 0 and (not r["sheet"] or int(r["last_column"]) > 0) for r in remeasured),
          "Empty measured boundary file")
    with tempfile.TemporaryDirectory() as work:
        compare(remeasured, Path(work))
        for name in ("extent-agreement.tsv","extent-differences.tsv"):
            check((Path(work) / name).read_bytes() == (ROOT / "analysis" / name).read_bytes(),
                  "Mismatch in the frozen coordinate comparison: " + name)
    differences = rows(ROOT / "analysis/extent-differences.tsv")
    check(Counter(r["pmcid"] for r in differences)=={"PMC10187272":1,"PMC4807923":2,"PMC6327427":1},
          "Original primary mismatches require explicit investigation")
    window=rows(PROV / "legacy-window.tsv")
    check(len(window)==315 and len({(r["pmcid"],r["file"]) for r in window})==211,"Legacy control coverage")
    check(all(r["sha256"] and r["url"] and int(r["last_row"])>=0 for r in window),"Missing control receipt")
    def location(row):
        return row["pmcid"],row["file"],row["sheet"].strip() if row["file"].lower().endswith((".xls",".xlsx")) else ""
    sources=[r for split in ("development","held") for r in rows(ROOT/f"data/screen/sheet-limit-{split}-true-rows.tsv")]
    original={location(r):r["last_row_with_value"] for r in sources}
    check(original=={location(r):r["original_end"] for r in window}, "Incorrectly joined window")
    ends={location(r):r["last_row"] for r in window}
    for r in remeasured:
        if location(r) in ends:
            check(r["last_row"]==ends[location(r)],"Two replays disagree on the row extent")
    texts=rows(PROV / "legacy-text.tsv")
    check({(r["pmcid"],r["file"]) for r in texts}=={(r["pmcid"],r["file"]) for r in window if not r["sheet"]},
          "CSV record checks missing")
    for r in texts:
        ends[r["pmcid"],r["file"],""]=r["last_content_line"]
    check(not {key for key, n in ends.items() if int(n)==65536 and original[key]!="65536"}, "Newly eligible boundary needs review")
    check(sum(v=="65536" for v in ends.values())==113, "Verified legacy boundary count")
    readers = ROOT / "review"
    check(digest(readers / "independent-read.tsv") == "8d958f3173fd462ecac458f1cd2e9db895f3de22a9edad22a1d76fb506c16a52",
          "Frozen additional model verdicts")
    packet_body = (readers / "independent-packets.tsv").read_bytes().split(b"\n", 1)[1]
    check(hashlib.sha256(packet_body).hexdigest() == "3713463e12ee027d2e3ec09dc7c5764b2dc1e1d41dce7a294a77c3324d159a4f",
          "Frozen additional reader inputs")


def numerical_outputs():
    targets = ["analysis/estimates.tsv", "analysis/original-estimates.tsv", "analysis/periods.tsv", "analysis/pileup.tsv", "analysis/summary.json",
               "data/inventory.tsv", "data/judgments.tsv", "data/worksheets.tsv", "review/human-worksheet.tsv"]
    with tempfile.TemporaryDirectory() as work:
        build(Path(work))
        for name in targets:
            check((ROOT / name).read_bytes() == (Path(work) / name).read_bytes(), "Rebuild differs for " + name)
    totals = rows(ROOT / "analysis/estimates.tsv")[-1]
    check(tuple(map(int, (totals[k] for k in ("first_projection","first_low","first_high","both_projection",
          "both_low","both_high")))) == (836,680,1017,742,596,914), "Sampling interval regression")
    denominators = {r["quantity"]:int(r["count"]) for r in rows(ROOT / "data/screen/sheet-limit-denominators.tsv")}
    check(denominators["articles with a measured table"] == 51669 and
          sum(v for k,v in denominators.items() if "worksheets or text tables measured" in k) == 493421, "Denominators")
    summary = json.loads((ROOT / "analysis/summary.json").read_text())
    check((summary["judgments"],summary["first_or_second"],summary["any_reader"]) == (248,104,106),
          "Reader union and distinct article/checks")


class PageLinks(HTMLParser):
    def __init__(self):
        super().__init__()
        self.links = []
        self.ids = set()

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if "id" in attrs:
            self.ids.add(attrs["id"])
        for col in ("src","href"):
            if col in attrs:
                self.links.append(attrs[col])


def publication():
    docs = ROOT / "docs"
    parsed = {}
    for source in docs.glob("*.html"):
        page = PageLinks()
        page.feed(source.read_text())
        parsed[source.resolve()] = page
    for source, page in parsed.items():
        for href in page.links:
            link = urlsplit(href)
            if link.netloc == "github.com" and link.path.startswith("/hraness/spreadsheet-limits/blob/v0.1.0/"):
                target = ROOT / unquote(link.path.split("/blob/v0.1.0/",1)[1])
                check(target.exists(), f"{source.name} links to missing repository file {target.name}")
            if link.netloc or link.scheme:
                continue
            target = (source.parent / unquote(link.path)).resolve() if link.path else source
            check(target.exists(), f"Broken {source.name} target {href}")
            if target in parsed and link.fragment:
                check(unquote(link.fragment) in parsed[target].ids, f"Broken {source.name} fragment {href}")
    check(len(parsed[docs.resolve() / "cases.html"].ids & {r["pmcid"] for r in rows(ROOT / "data/inventory.tsv")}) == 244,
          "Case permalinks")
    check((docs / "paper.pdf").read_bytes()[:5] == b"%PDF-", "Paper PDF")
    for row in rows(ROOT / "paper/pdf-checksums.tsv"):
        check(digest(ROOT / row["path"]) == row["sha256"], "Stale paper PDF/input " + row["path"])


if __name__ == "__main__":
    evidence_coverage(source_integrity())
    numerical_outputs()
    publication()
    print("Verified the million-record draw, case evidence, source receipts, numerical outputs, paper and site links.")
