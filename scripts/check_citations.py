"""Check the frozen citation census, independent case measurements and scholarly metadata."""

import csv
import gzip
from html.parser import HTMLParser
import json
from pathlib import Path
import sys
import xml.etree.ElementTree as ET

from common import ROOT, rows

TRACE = ROOT / "analysis/citation-trace"
DOMAIN = "https://hraness.github.io/spreadsheet-limits/"
sys.path.insert(0, str(TRACE))
from summarize import summary


class Metadata(HTMLParser):
    def __init__(self, source):
        super().__init__()
        self.meta = {}
        self.canonical = None
        self.jsonld = None
        self.reading_schema = False
        self.feed(source)

    def handle_starttag(self, tag, attributes):
        attrs = dict(attributes)
        if tag == "link" and attrs.get("rel") == "canonical":
            self.canonical = attrs["href"]
        if tag == "meta":
            self.meta[attrs.get("name") or attrs.get("property")] = attrs.get("content")
        if tag == "script":
            self.reading_schema = attrs.get("type") == "application/ld+json"

    def handle_endtag(self, tag):
        if tag == "script":
            self.reading_schema = False

    def handle_data(self, data):
        if self.reading_schema:
            self.jsonld = json.loads(data)


def check_discovery(inventory):
    docs = ROOT / "docs"
    pages = {p.name: Metadata(p.read_text()) for p in docs.glob("*.html")}
    urls = [
        n.text
        for n in ET.parse(docs / "sitemap.xml").getroot().findall("{*}url/{*}loc")
    ]
    expected = {DOMAIN + (name if name != "index.html" else "") for name in pages}
    assert len(set(urls)) == len(urls) and set(urls) == expected
    for name, record in pages.items():
        assert record.canonical == record.jsonld["url"] == record.meta["og:url"]
        assert record.canonical == DOMAIN + (name if name != "index.html" else "")
        assert record.meta["description"] == record.meta["og:description"]
    supported = [row for row in inventory if row["endpoint_checked_first"] == "True"]
    lookup = {"case-" + row["pmcid"].lower() + ".html": row for row in supported}
    assert set(lookup) == {name for name in pages if name.startswith("case-")}
    assert len({pages[name].meta["description"] for name in lookup}) == 89
    ranking = (docs / "most-cited.html").read_text()
    order = []
    for name, row in lookup.items():
        page = pages[name]
        assert page.jsonld["about"]["name"] == row["title"]
        assert page.jsonld["about"]["identifier"] == row["doi"]
        assert page.jsonld["about"]["author"]["name"]
        assert (
            page.jsonld["author"]["name"] == "Hraness"
            and "citation_title" not in page.meta
        )
        order.append((ranking.index('href="' + name + '"'), int(row["cited_by"])))
    counts = [n for _, n in sorted(order)]
    assert counts == sorted(counts, reverse=True) and sum(counts) == 6913
    assert pages["paper.html"].meta["citation_pdf_url"] == DOMAIN + "paper.pdf"
    assert pages["paper.html"].jsonld["@type"] == "ScholarlyArticle"
    assert pages["cases.html"].jsonld["@type"] == "Dataset"


def check_science():
    def frozen(path):
        return json.loads((TRACE / path).read_text())

    assert summary(TRACE) == frozen("summary.json")
    with gzip.open(TRACE / "fulltext-screen.tsv.gz", "rt") as handle:
        screened = list(csv.DictReader(handle, delimiter="\t"))
    candidates = {
        (r["seed"], r["pmcid"])
        for r in screened
        if any(
            int(r[key])
            for key in (
                "exact_file_in_body",
                "archive_id_in_body",
                "table_near_citation",
            )
        )
    }
    decisions = rows(TRACE / "context-review.tsv")
    assert candidates == {(r["seed"], r["pmcid"]) for r in decisions} and len(
        decisions
    ) == len(candidates)
    assert len(rows(TRACE / "ovarian/citing-studies.tsv")) == 12
    spatial = frozen("spatial/measurements.json")["SPARK-X"]
    assert (
        spatial["conditional_filtered_spots_with_absent_label"],
        spatial["conditional_filtered_spots"],
    ) == (57584, 103602)
    plasma = frozen("plasma/aggregate.json")["plasmachord_validation"]
    assert (
        plasma["unique_original_matches"] == plasma["reference_origins_agree"] == 1418
    )
    oral = frozen("oral/results.json")["utter_citer_figure_1b"]
    assert oral["predecessor_481"]["top_5_matching"] == 5
    annotation = frozen("ovarian/annotation-results.json")["conditional_S8_enrichment"]
    assert annotation["one_gene_deletions_reproducing_all_raw_and_BH_values"] == 65
    for result in annotation["minimum_nonzero_cell_lines"].values():
        assert result["displayed_terms_exceeding_0_01_in_any_compatible_model"] == 0
        flagged = {term["go"] for term in result["terms"] if term["full_bh_range"][0] > .01}
        assert {"GO:0043627", "GO:0051346"} <= flagged
    pathways = frozen("ovarian/results.json")["full_matrix_sensitivity"]["0"]
    assert pathways["published_profiles_retained"] == 444
    assert (
        pathways["panels"]["B"]["unique_reported_hit_symbols"],
        pathways["panels"]["B"]["hit_symbols_in_published_cluster"],
    ) == (120, 91)
    assert (
        sum(
            t["matched_s6"] != t["reported_hits"]
            for t in pathways["panels"]["B"]["terms"]
        )
        == 64
    )


if __name__ == "__main__":
    check_discovery(rows(ROOT / "data/inventory.tsv"))
    check_science()
    print(
        "Verified scholarly metadata, 89 ranked case pages, census coverage, adjudications and numerical replays."
    )
