"""Serialize case records for the static renderer using the same TSV dialect as the audit."""
from collections import defaultdict
import json
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
from common import ROOT, PROV, rows

grouped={}
for name,src in [("judgments",ROOT/"data/judgments.tsv"),("files",PROV/"files.tsv"),("sheets",ROOT/"data/worksheets.tsv"),("measurements",PROV/"remeasurements.tsv")]:
    grouped[name]=defaultdict(list)
    for r in rows(src): grouped[name][r["pmcid"]].append(r)
traces={r["pmcid"]:r for r in rows(PROV/"article-traces.tsv")}
independent={r["pmcid"]:r for r in rows(ROOT/"review/independent-read.tsv")}
cases=rows(ROOT/"data/inventory.tsv")
bibliography = {r["pmcid"]: r for r in rows(PROV / "case-bibliography.tsv")}
for a in cases:
    a["bibliography"] = bibliography.get(a["pmcid"], {})
    for name,records in grouped.items():
        a[name]=records[a["pmcid"]]
    a["trace"]=traces.get(a["pmcid"],{})
    a["review"]=independent.get(a["pmcid"],{})
print(json.dumps(cases,ensure_ascii=False))
