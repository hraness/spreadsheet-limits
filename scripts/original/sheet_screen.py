"""Screen PubMed Central supplementary tables for the 65,536-row limit of the .xls format.

Usage: python sheet_screen.py INVENTORY_DIR WORK_DIR [--articles 1000000] [--seed 20261201] [--first I] [--last J]
With --first/--last only the sampled articles at positions I to J-1 (in ascending PMC order) are screened,
so a second process can screen the end of the same sample into another WORK_DIR. With --positions FILE only the
sampled positions listed in FILE (one per line) are screened, to repeat articles whose tables were not all measured.
Writes WORK_DIR/articles.tsv, files.tsv, sheets.tsv and keeps tables at the limit in WORK_DIR/hits/.
"""

import argparse, csv, gzip, io, json, os, random, re, sys, time, threading, urllib.request, urllib.error
import concurrent.futures as cf
from pathlib import Path

BASE = "https://pmc-oa-opendata.s3.amazonaws.com/"
TABLE = re.compile(r"\.(xls|xlsx|csv|tsv|txt)$", re.I)
LIMIT = 65536
UA = {"User-Agent": "open-data-table-screen/1.0"}


import http.client
_local = threading.local()


def _conn(timeout):
    c = getattr(_local, "c", None)
    if c is None:
        c = http.client.HTTPSConnection("pmc-oa-opendata.s3.amazonaws.com", timeout=timeout)
        _local.c = c
    c.timeout = timeout
    return c


def _request(method, url, timeout):
    path = url.replace(BASE, "/")
    for k in range(5):
        c = _conn(timeout)
        try:
            c.request(method, path, headers=UA)
            r = c.getresponse(); body = r.read()
            if r.status == 404: return r, None
            if r.status >= 500 or r.status == 429: raise IOError(f"HTTP {r.status}")
            if r.status != 200: raise IOError(f"HTTP {r.status}")
            return r, body
        except Exception:
            try: c.close()
            except Exception: pass
            _local.c = None
            if k == 4: raise
            time.sleep(2 ** k)


def fetch(url, tries=4, timeout=120):
    return _request("GET", url, timeout)[1]


def head_size(url):
    r, _ = _request("HEAD", url, 60)
    return int(r.headers.get("Content-Length", -1))


def sample(inventory, n, seed):
    cache = Path(inventory) / f"sample-{n}-{seed}.tsv"
    if cache.exists():
        lines = cache.read_text().split("\n")
        return int(lines[0]), [(p, int(v)) for p, v in (x.split("\t") for x in lines[1:] if x)]
    total, picks = draw(inventory, n, seed)
    tmp = cache.with_suffix(".tmp")
    tmp.write_text(f"{total}\n" + "".join(f"{p}\t{v}\n" for p, v in picks)); tmp.replace(cache)
    return total, picks


def draw(inventory, n, seed):
    latest = {}
    for f in sorted(Path(inventory).glob("*.csv.gz")):
        with gzip.open(f, "rt") as h:
            for line in h:
                key = line.split('","')[1]
                m = re.match(r"metadata/(PMC\d+)\.(\d+)\.json$", key)
                if m:
                    pid, v = m[1], int(m[2])
                    if latest.get(pid, 0) < v: latest[pid] = v
    ids = sorted(latest)
    rng = random.Random(seed)
    pick = rng.sample(ids, min(n, len(ids)))
    return len(ids), [(p, latest[p]) for p in sorted(pick, key=lambda s: int(s[3:]))]


def count_xls(data):
    import xlrd
    book = xlrd.open_workbook(file_contents=data, on_demand=True)
    out = []
    for i in range(book.nsheets):
        s = book.sheet_by_index(i)
        out.append((s.name, s.nrows, s.ncols))
        book.unload_sheet(i)
    return out


def count_xlsx(data):
    import openpyxl
    wb = openpyxl.load_workbook(io.BytesIO(data), read_only=True, data_only=True)
    out = []
    for ws in wb.worksheets:
        try:
            ws.reset_dimensions() if False else None
            mr, mc = ws.max_row, ws.max_column
        except Exception:
            mr = mc = None
        if mr is None:
            mr = mc = 0
            for row in ws.iter_rows(values_only=True):
                mr += 1; mc = max(mc, len(row))
        out.append((ws.title, mr, mc))
    wb.close()
    return out


def count_text(data):
    n = data.count(b"\n")
    if data and not data.endswith(b"\n"): n += 1
    return [("text", n, None)]


def measure(name, data):
    ext = name.rsplit(".", 1)[-1].lower()
    if ext == "xls": return count_xls(data)
    if ext == "xlsx": return count_xlsx(data)
    return count_text(data)


def main():
    a = argparse.ArgumentParser(description=__doc__)
    a.add_argument("inventory"); a.add_argument("work", type=Path)
    a.add_argument("--articles", type=int, default=1000000); a.add_argument("--seed", type=int, default=20261201)
    a.add_argument("--max-bytes", type=int, default=300_000_000); a.add_argument("--threads", type=int, default=96)
    a.add_argument("--first", type=int, default=0); a.add_argument("--last", type=int, default=None)
    a.add_argument("--positions", type=Path, default=None)
    o = a.parse_args(); o.work.mkdir(parents=True, exist_ok=True); (o.work / "hits").mkdir(exist_ok=True)
    total, picks = sample(o.inventory, o.articles, o.seed)
    print(f"{total} articles in inventory; sampled {len(picks)}", flush=True)
    if o.positions: picks = [picks[int(x)] for x in o.positions.read_text().split()]
    picks = picks[o.first:o.last]
    if o.first or o.last is not None: print(f"screening positions {o.first} to {o.first + len(picks) - 1}: {picks[0][0]} to {picks[-1][0]}", flush=True)
    lock = threading.Lock()
    art = open(o.work / "articles.tsv", "w", newline=""); fil = open(o.work / "files.tsv", "w", newline=""); sht = open(o.work / "sheets.tsv", "w", newline="")
    aw, fw, sw = csv.writer(art, delimiter="\t"), csv.writer(fil, delimiter="\t"), csv.writer(sht, delimiter="\t")
    aw.writerow(["pmcid", "version", "status", "doi", "citation", "license", "tables"])
    fw.writerow(["pmcid", "file", "bytes", "status", "sheets", "max_rows"])
    sw.writerow(["pmcid", "file", "sheet", "rows", "columns"])
    done = [0]

    def article(p):
        pid, v = p
        raw = fetch(f"{BASE}metadata/{pid}.{v}.json")
        if raw is None:
            with lock: aw.writerow([pid, v, "missing", "", "", "", 0])
            return
        meta = json.loads(raw)
        urls = [u.split("?")[0] for u in meta.get("media_urls") or []]
        tables = [u for u in urls if TABLE.search(u)]
        with lock:
            aw.writerow([pid, v, "ok", meta.get("doi") or "", (meta.get("citation") or "").replace("\t", " "), meta.get("license_code") or "", len(tables)])
        for u in tables:
            key = u.replace("s3://pmc-oa-opendata/", "")
            name = key.split("/", 1)[1]
            try:
                size = head_size(BASE + key)
                if size > o.max_bytes:
                    with lock: fw.writerow([pid, name, size, "skipped_large", 0, ""])
                    continue
                data = fetch(BASE + key, timeout=600)
                sheets = measure(name, data)
                mx = max((s[1] or 0) for s in sheets) if sheets else 0
                with lock:
                    fw.writerow([pid, name, size, "ok", len(sheets), mx])
                    for s in sheets: sw.writerow([pid, name, s[0], s[1], s[2] if s[2] is not None else ""])
                if any((s[1] or 0) == LIMIT for s in sheets):
                    (o.work / "hits" / f"{pid}__{name.replace('/', '_')}").write_bytes(data)
            except Exception as e:
                with lock: fw.writerow([pid, name, "", f"error:{type(e).__name__}:{str(e)[:80]}", 0, ""])
        with lock:
            done[0] += 1
            if done[0] % 20000 == 0:
                print(f"{done[0]} articles", flush=True); art.flush(); fil.flush(); sht.flush()

    with cf.ThreadPoolExecutor(o.threads) as pool:
        list(pool.map(article, picks))
    for h in (art, fil, sht): h.close()
    print("done", flush=True)


if __name__ == "__main__":
    main()
