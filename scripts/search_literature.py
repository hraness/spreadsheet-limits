"""Retrieve the complete result list for the specified focused searches in PMC."""
import argparse
import csv
import json
from pathlib import Path
import time
from urllib.parse import urlencode
from urllib.request import Request, urlopen
from common import PROV, save

DATES = ' AND ("1900/01/01"[PDAT] : "2026/12/02"[PDAT])'
QUERIES = {
    "corrections": '(correction[Title] OR erratum[Title] OR corrigendum[Title] OR addendum[Title]) AND ("65,536"[Body] OR "65536"[Body] OR "1,048,576"[Body] OR "1048576"[Body] OR "row limit"[Body] OR "column limit"[Body] OR "Excel limitation"[Body] OR "Excel limit"[Body] OR ("truncated"[Body] AND "Excel"[Body]))',
    "previous-surveys": '("supplementary spreadsheets"[Body] OR "supplementary tables"[Title/Abstract] OR "supporting spreadsheets"[Body]) AND ("row limit"[Body] OR "column limit"[Body] OR "spreadsheet truncation"[Body] OR "worksheet limit"[Body])',
}


def get(endpoint, **args):
    url = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/" + endpoint + "?" + urlencode(args)
    for attempt in range(4):
        try:
            req = Request(url, headers={"User-Agent": "spreadsheet-limits/1.0"})
            with urlopen(req, timeout=60) as response:
                body = response.read()
            time.sleep(.4)
            return json.loads(body)
        except OSError:
            if attempt == 3:
                raise
            time.sleep(3 * (attempt + 1))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("cache", type=Path)
    args = parser.parse_args()
    args.cache.mkdir(parents=True, exist_ok=True)
    records = []
    for name, query in QUERIES.items():
        query += DATES
        data = get("esearch.fcgi", db="pmc", term=query, retmode="json", retmax=9999)["esearchresult"]
        ids = data["idlist"]
        if len(ids) != int(data["count"]):
            raise ValueError("Search window incomplete")
        (args.cache / (name + ".json")).write_text(json.dumps(data, indent=2))
        print(name, len(ids), flush=True)
        for i in range(0, len(ids), 70):
            group = ids[i:i+70]
            out = get("esummary.fcgi", db="pmc", id=",".join(group), retmode="json")["result"]
            for pid in group:
                row = out[pid]
                doi = next((a["value"] for a in row.get("articleids", []) if a["idtype"] == "doi"), "")
                records.append(dict(search=name, pmcid="PMC" + pid, doi=doi, title=row["title"], publication=row["pubdate"]))
        (args.cache / (name + "-query.txt")).write_text(query + "\n")
    save(PROV / "literature-search.tsv", records, ["search","pmcid","doi","title","publication"])


if __name__ == "__main__":
    main()
