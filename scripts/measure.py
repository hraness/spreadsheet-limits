"""Independently measure the boundary worksheets of every primary probable-loss article."""
import argparse
from concurrent.futures import as_completed, ProcessPoolExecutor, ThreadPoolExecutor
from collections import defaultdict
import hashlib
import json
import os
from pathlib import Path
import posixpath
import subprocess
import tempfile
import xml.etree.ElementTree as ET
import zipfile
from common import boundary_sheets, decisions, LOSS, PROV, ROOT, rows, save
from fetch_evidence import fetch


def measure(job):
    pid, filename, path, digest, checks, exe = job
    with path.open("rb") as stream:
        if hashlib.file_digest(stream, "sha256").hexdigest() != digest:
            raise ValueError("SHA-256 mismatch for " + filename)
    names = {s for _,s in checks}
    extents = {}
    suffix = path.suffix.lower()
    if suffix == ".xls":
        import xlrd
        book = xlrd.open_workbook(str(path), on_demand=True, ragged_rows=True)
        for actual in book.sheet_names():
            if actual.strip() not in names:
                continue
            sheet = book.sheet_by_name(actual)
            last_row, last_col = 0, 0
            for r in range(sheet.nrows):
                types = sheet.row_types(r)
                for c in range(len(types)-1, -1, -1):
                    if types[c] not in (xlrd.XL_CELL_EMPTY, xlrd.XL_CELL_BLANK):
                        last_row, last_col = r+1, max(last_col,c+1)
                        break
            extents[actual.strip()] = last_row, last_col
            book.unload_sheet(actual)
        book.release_resources()
    elif suffix == ".xlsx":
        with zipfile.ZipFile(path) as book:
            wb = ET.fromstring(book.read("xl/workbook.xml"))
            rels = ET.fromstring(book.read("xl/_rels/workbook.xml.rels"))
            targets = {r.get("Id"):r.get("Target") for r in rels}
            for sheet in wb.findall(".//{*}sheet"):
                name = sheet.get("name").strip()
                if name not in names:
                    continue
                rel = next(v for k,v in sheet.attrib.items() if k.endswith("}id"))
                target = targets[rel]
                part = target.lstrip("/") if target.startswith("/") else posixpath.normpath(posixpath.join("xl",target))
                with book.open(part) as part_stream, tempfile.TemporaryFile() as result:
                    proc = subprocess.Popen([exe],stdin=subprocess.PIPE,stdout=result)
                    with proc.stdin:
                        while chunk := part_stream.read(1024*1024):
                            proc.stdin.write(chunk)
                    if proc.wait():
                        raise ValueError(f"XML parse failed: {pid} {filename} {name}")
                    result.seek(0)
                    extents[name] = tuple(map(int,result.read().split()))
    else:
        with path.open("rb") as text:
            extents[""] = (sum(1 for _ in text), "")
    return [dict(pmcid=pid, file=filename, sheet=s, check=check,
                 last_row=extents[s][0], last_column=extents[s][1]) for check,s in sorted(checks)]


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("cache",type=Path)
    parser.add_argument("--jobs",type=int,default=2)
    parser.add_argument("--download",action="store_true",help="Fetch the versioned attachments in the frozen manifest")
    args=parser.parse_args()
    loss={p for (p,k),d in decisions().items() if d["first"]==LOSS}
    groups=defaultdict(set)
    for p,k,f,s in boundary_sheets():
        if p in loss: groups[p,f].add((k,s))
    receipts={(r["pmcid"],r["file"]):r for r in rows(PROV/"files.tsv")}
    if args.download:
        def retrieve(key):
            p,f=key
            fetch(receipts[key]["url"], args.cache/"files"/p/f)
        with ThreadPoolExecutor(4) as downloads:
            list(downloads.map(retrieve, sorted(groups)))
    with tempfile.TemporaryDirectory() as tmp:
        exe=Path(tmp)/"xlsx_extent"
        subprocess.run([os.getenv("CC","cc"),"-O2",str(ROOT/"scripts/xlsx_extent.c"),"-lexpat","-o",str(exe)],check=True)
        jobs=[(p,f,args.cache/"files"/p/f,receipts[p,f]["sha256"],checks,exe) for (p,f),checks in sorted(groups.items())]
        # Keep completed parses across interruptions. The key also identifies the
        # two parser implementations and the full list of requested worksheets.
        cache = args.cache / "extents"
        cache.mkdir(exist_ok=True)
        parser_digest = hashlib.sha256(Path(__file__).read_bytes() + (ROOT/"scripts/xlsx_extent.c").read_bytes()).hexdigest()
        output = []
        with ProcessPoolExecutor(args.jobs) as pool:
            pending = {}
            for job in jobs:
                pid, filename, _, digest, checks, _ = job
                key = json.dumps([parser_digest, pid, filename, digest, sorted(checks)])
                receipt = cache / (hashlib.sha256(key.encode()).hexdigest()+".json")
                if receipt.exists():
                    output.extend(json.loads(receipt.read_text()))
                else:
                    pending[pool.submit(measure, job)] = receipt
            for future in as_completed(pending):
                records = future.result()
                receipt = pending[future]
                temporary = receipt.with_suffix(".tmp")
                temporary.write_text(json.dumps(records))
                temporary.replace(receipt)
                output.extend(records)
                if len(list(cache.glob("*.json"))) % 20 == 0:
                    print(f"{len(output)} sheet/check pairs completed", flush=True)
        output.sort(key=lambda row:(row["pmcid"],row["file"],row["check"],row["sheet"]))
    save(PROV/"remeasurements.tsv",output)
    print(f"{len(jobs)} files, {len(output)} sheet/threshold pairs from {len(loss)} articles")


if __name__=="__main__":
    main()
