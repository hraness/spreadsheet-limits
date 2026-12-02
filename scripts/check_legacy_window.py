"""Read the physical extents of every table in the original 65,536-row comparison."""
import argparse
from collections import defaultdict
from concurrent.futures import ProcessPoolExecutor, ThreadPoolExecutor
import gzip
import hashlib
import json
import os
from pathlib import Path
import subprocess
import tempfile
from urllib.parse import parse_qs, quote, unquote, urlsplit

from common import PROV, ROOT, SCREEN, rows, save
from fetch_evidence import BASE, fetch
from measure import measure


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("cache",type=Path)
    parser.add_argument("--jobs",type=int,default=2)
    opt = parser.parse_args()
    candidates = [r for q in ("development","held") for r in rows(SCREEN/f"sheet-limit-{q}-true-rows.tsv")]
    groups = defaultdict(list)
    for r in candidates:
        groups[r["pmcid"],r["file"]].append(r)
    with gzip.open(PROV/"sample.tsv.gz","rt") as stream:
        next(stream)
        versions = dict(line.strip().split("\t") for line in stream)
    committed = {(r["pmcid"],r["file"]):r for r in rows(PROV/"files.tsv")}
    def get_file(key):
        pid,name = key
        version = versions[pid]
        meta = json.loads(fetch(f"{BASE}metadata/{pid}.{version}.json",opt.cache/"metadata"/(pid+".json")))
        assert (meta["pmcid"], str(meta["version"])) == (pid,version)
        for link in meta["media_urls"]:
            raw = unquote(urlsplit(link).path.lstrip("/"))
            if raw != f"{pid}.{version}/{name}":
                continue
            source = BASE+quote(raw,safe="/")
            md5 = parse_qs(urlsplit(link).query)["md5"][0]
            path = opt.cache/"files"/pid/name
            body = fetch(source,path)
            sha = hashlib.sha256(body).hexdigest()
            assert hashlib.md5(body).hexdigest() == md5
            known = committed.get(key,{})
            assert not known.get("sha256") or sha == known["sha256"]
            return key,(path,source,sha)
        raise ValueError(f"No matching source object for {pid} {name}")
    with ThreadPoolExecutor(4) as downloads:
        files = dict(downloads.map(get_file, sorted(groups)))
    with tempfile.TemporaryDirectory() as directory:
        exe = Path(directory)/"xlsx_extent"
        subprocess.run([os.getenv("CC","cc"),"-O2",str(ROOT/"scripts/xlsx_extent.c"),"-lexpat","-o",str(exe)],check=True)
        jobs = []
        for (p,f),group in sorted(groups.items()):
            path,url,sha = files[p,f]
            sheets = {("legacy window",r["sheet"].strip() if path.suffix.lower() in (".xls",".xlsx") else "") for r in group}
            jobs.append((p,f,path,sha,sheets,exe))
        with ProcessPoolExecutor(opt.jobs) as pool:
            measured = {(r["pmcid"],r["file"],r["sheet"]):r for group in pool.map(measure,jobs) for r in group}
    result = []
    for (pid,f),group in sorted(groups.items()):
        path,url,sha = files[pid,f]
        for r in sorted(group,key=lambda s:s["sheet"]):
            sheet = r["sheet"].strip() if path.suffix.lower() in (".xls",".xlsx") else ""
            actual = measured[pid,f,sheet]
            result.append(dict(pmcid=pid,file=f,sheet=sheet,original_end=r["last_row_with_value"],
                               last_row=actual["last_row"],last_column=actual["last_column"],url=url,sha256=sha))
    save(PROV/"legacy-window.tsv",result)
    print(f"{len(result)} worksheet/text endpoints in {len(files)} files; "+
          f"{sum(int(r['original_end']) != r['last_row'] for r in result)} revised extents")


if __name__ == "__main__":
    main()

