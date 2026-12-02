"""Screen supplementary Excel gene lists for gene names turned into dates (design: gene-date-design.md).

Usage: python gene_date_screen.py SHEET_WORK_DIR SYMBOLS_DIR OUT_TSV [--processes 10] [--max-bytes 60000000] [--limit N]
Reads the row-limit screen's articles.tsv and files.tsv to find each downloaded .xls/.xlsx file,
downloads it again, and writes one row per file.
"""
import argparse, csv, datetime, html, http.client, io, json, multiprocessing as mp, re, sys, time, zipfile
from pathlib import Path
from urllib.parse import quote

HOST = "pmc-oa-opendata.s3.amazonaws.com"
UA = {"User-Agent": "open-data-table-screen/1.0"}
MONTHS = "jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec"
DATE_TEXT = re.compile(rf"^(\d{{1,2}}-({MONTHS})[a-z]*(-\d{{2,4}})?|({MONTHS})[a-z]*[-/ ]\d{{1,4}}|(19|20)\d\d-\d\d-\d\d( 00:00:00)?|\d{{1,2}}/\d{{1,2}}/((19|20)\d\d|\d\d))$", re.I)
MONTH_OF = re.compile(rf"({MONTHS})", re.I)
OLD = re.compile(r"^(SEPT\d{1,2}|MARCH\d{1,2}|MARC[12]|DEC1)$")
NEW = re.compile(r"^(SEPTIN\d{1,2}|MARCHF\d{1,2}|MTARC[12]|DELEC1)$")
FAMILY = re.compile(r"^(SEPT|SEPTIN|MARCH|MARCHF|MARC|MTARC)\d{1,2}$")
CELL = re.compile(r'<c\b([^>]*?)(?:/>|>(.*?)</c>)', re.S)
ATTR = re.compile(r'(\w+)="([^"]*)"')
VAL = re.compile(r'<v>(.*?)</v>', re.S)
TEXT = re.compile(r'<t\b[^>]*>(.*?)</t>', re.S)
BUILTIN_DATES = set(range(14, 23)) | set(range(27, 37)) | {45, 46, 47} | set(range(50, 59))

SYMBOLS = None


def load_symbols(d):
    s = set()
    with open(Path(d) / "hgnc_complete_set.txt") as f:
        for r in csv.DictReader(f, delimiter="\t"):
            s.add(r["symbol"].upper())
            for p in (r.get("prev_symbol") or "").split("|"):
                if p: s.add(p.upper())
    with open(Path(d) / "MRK_List2.rpt") as f:
        for r in csv.DictReader(f, delimiter="\t"):
            if r.get("Marker Type") == "Gene" and r.get("Status") == "O": s.add(r["Marker Symbol"].upper())
    return {x for x in s if not x.isdigit()}


def init(symdir):
    global SYMBOLS
    SYMBOLS = load_symbols(symdir)


def is_date_code(fid, code):
    if fid in BUILTIN_DATES: return True
    if not code: return False
    c = re.sub(r'"[^"]*"|\[[^\]]*\]|\\.', "", code).lower()
    return bool(re.search(r"[dy]", c)) or "mmm" in c


class Col:
    __slots__ = ("cells", "genes", "dnum", "dtext", "old", "new", "family", "months", "examples")
    def __init__(self):
        self.cells = self.genes = self.dnum = self.dtext = self.old = self.new = self.family = 0
        self.months = {}; self.examples = []


def add_text(col, text):
    t = text.strip(); col.cells += 1
    u = t.upper()
    if u in SYMBOLS: col.genes += 1
    if OLD.match(u): col.old += 1
    if NEW.match(u): col.new += 1
    if FAMILY.match(u): col.family += 1
    if DATE_TEXT.match(t):
        col.dtext += 1
        m = MONTH_OF.search(t)
        if m: col.months[m.group(1).lower()] = col.months.get(m.group(1).lower(), 0) + 1
        if len(col.examples) < 5: col.examples.append(t)


def add_date(col, label, month):
    col.cells += 1; col.dnum += 1
    if month: col.months[month] = col.months.get(month, 0) + 1
    if len(col.examples) < 5: col.examples.append(label)


def serial_month(v, base):
    try:
        x = float(v)
    except ValueError:
        return None, v
    try:
        d = base + datetime.timedelta(days=int(x))
        return d.strftime("%b").lower(), d.isoformat()
    except (OverflowError, ValueError):
        return None, v


def colkey(ref):
    m = re.match(r"([A-Z]+)", ref or ""); return m.group(1) if m else None


def scan_xlsx(data):
    z = zipfile.ZipFile(io.BytesIO(data)); names = z.namelist()
    wbx = z.read("xl/workbook.xml").decode("utf-8", "replace") if "xl/workbook.xml" in names else ""
    base = datetime.date(1904, 1, 1) if re.search(r'date1904="(1|true)"', wbx) else datetime.date(1899, 12, 30)
    ss = []
    if "xl/sharedStrings.xml" in names:
        x = z.read("xl/sharedStrings.xml").decode("utf-8", "replace")
        for si in re.finditer(r"<si>(.*?)</si>", x, re.S):
            ss.append(html.unescape("".join(TEXT.findall(si.group(1)))))
        hits = sum(1 for t in ss if t.strip().upper() in SYMBOLS)
        inline = any("inlineStr" in z.read(n)[:200000].decode("utf-8", "replace") for n in names if n.startswith("xl/worksheets/") and n.endswith(".xml"))
        if hits < 20 and not inline: return {}, "no_gene_text"
    date_xf = set()
    if "xl/styles.xml" in names:
        st = z.read("xl/styles.xml").decode("utf-8", "replace")
        custom = {}
        for m in re.finditer(r"<numFmt\b([^>]*)/?>", st):
            a = dict(ATTR.findall(m.group(1)))
            if "numFmtId" in a: custom[int(a["numFmtId"])] = html.unescape(a.get("formatCode", ""))
        cx = re.search(r"<cellXfs\b[^>]*>(.*?)</cellXfs>", st, re.S)
        if cx:
            for i, m in enumerate(re.finditer(r"<xf\b([^>]*?)/?>", cx.group(1))):
                a = dict(ATTR.findall(m.group(1))); fid = int(a.get("numFmtId", 0))
                if is_date_code(fid, custom.get(fid)): date_xf.add(str(i))
    out = {}
    for n in sorted(names):
        if not (n.startswith("xl/worksheets/") and n.endswith(".xml")): continue
        x = z.read(n).decode("utf-8", "replace"); cols = {}
        for m in CELL.finditer(x):
            a = dict(ATTR.findall(m.group(1))); k = colkey(a.get("r"))
            if k is None: return {}, "cells_without_reference"
            body = m.group(2) or ""; t = a.get("t", "n")
            if t == "s":
                v = VAL.search(body)
                if not v: continue
                try: text = ss[int(v.group(1))]
                except (ValueError, IndexError): continue
                if text.strip(): add_text(cols.setdefault(k, Col()), text)
            elif t in ("str", "inlineStr"):
                text = html.unescape("".join(TEXT.findall(body))) if t == "inlineStr" else html.unescape((VAL.search(body) or [None, ""])[1] if VAL.search(body) else "")
                if text.strip(): add_text(cols.setdefault(k, Col()), text)
            elif t in ("n", "d"):
                v = VAL.search(body)
                if not v: continue
                c = cols.setdefault(k, Col())
                if t == "d" or a.get("s") in date_xf:
                    month, label = serial_month(v.group(1), base) if t == "n" else (None, v.group(1))
                    if t == "d":
                        mm = re.match(r"\d{4}-(\d\d)", label); month = ["jan","feb","mar","apr","may","jun","jul","aug","sep","oct","nov","dec"][int(mm.group(1)) - 1] if mm else None
                    add_date(c, label, month)
                else:
                    c.cells += 1
            else:
                cols.setdefault(k, Col()).cells += 1
        out[n.rsplit("/", 1)[1]] = cols
    return out, "ok"


def scan_xls(data):
    import xlrd
    book = xlrd.open_workbook(file_contents=data, on_demand=False, logfile=io.StringIO())
    hits = 0; out = {}
    for sh in book.sheets():
        cols = {}
        for ci in range(sh.ncols):
            col = None
            for ri in range(sh.nrows):
                cell = sh.cell(ri, ci); ct = cell.ctype
                if ct == xlrd.XL_CELL_EMPTY or ct == xlrd.XL_CELL_BLANK: continue
                if col is None: col = cols.setdefault(ci, Col())
                if ct == xlrd.XL_CELL_TEXT:
                    if cell.value.strip(): add_text(col, cell.value)
                elif ct == xlrd.XL_CELL_DATE:
                    try:
                        tup = xlrd.xldate_as_tuple(cell.value, book.datemode); month = ["jan","feb","mar","apr","may","jun","jul","aug","sep","oct","nov","dec"][tup[1] - 1] if tup[1] else None
                        label = "%04d-%02d-%02d" % tup[:3]
                    except Exception:
                        month, label = None, str(cell.value)
                    add_date(col, label, month)
                else:
                    col.cells += 1
        out[sh.name] = cols
    return out, "ok"


def summarize(sheets):
    gene_cols = []; summary = dict(gene_columns=0, gene_cells=0, date_errors=0, date_numeric=0, date_text=0, old_names=0, new_names=0,
                                    family_columns=0, family_new_columns=0, months={}, examples=[])
    for sname, cols in sheets.items():
        for k, c in cols.items():
            if c.genes >= 20 and c.genes >= 0.5 * c.cells:
                summary["gene_columns"] += 1; summary["gene_cells"] += c.genes
                summary["date_numeric"] += c.dnum; summary["date_text"] += c.dtext
                summary["date_errors"] += c.dnum + c.dtext
                summary["old_names"] += c.old; summary["new_names"] += c.new
                fam_dates = sum(v for m, v in c.months.items() if m in ("sep", "mar"))
                if c.family + fam_dates > 0:
                    summary["family_columns"] += 1
                    if c.new > 0: summary["family_new_columns"] += 1
                for m, v in c.months.items(): summary["months"][m] = summary["months"].get(m, 0) + v
                if c.examples and len(summary["examples"]) < 6: summary["examples"].append(f"{sname}!{k}: " + "; ".join(c.examples[:3]))
    return summary


def fetch(conn_holder, path):
    for attempt in range(5):
        try:
            if conn_holder[0] is None: conn_holder[0] = http.client.HTTPSConnection(HOST, timeout=120)
            conn_holder[0].request("GET", path, headers=UA); r = conn_holder[0].getresponse(); body = r.read()
            if r.status == 200: return body
            if r.status == 404: return None
        except Exception:
            try: conn_holder[0].close()
            except Exception: pass
            conn_holder[0] = None
        time.sleep(1 + attempt * 2)
    raise RuntimeError("download failed")


CONN = [None]


def work(job):
    pmcid, version, name, size = job
    row = dict(pmcid=pmcid, file=name, bytes=size)
    try:
        data = fetch(CONN, "/" + quote(f"{pmcid}.{version}/{name}"))
        if data is None: row.update(status="missing"); return row
        sheets, status = (scan_xls(data) if name.lower().endswith(".xls") else scan_xlsx(data))
        row.update(status=status, **summarize(sheets))
    except Exception as e:
        row.update(status="error:" + type(e).__name__ + ":" + str(e)[:80])
    return row


FIELDS = ["pmcid", "file", "bytes", "status", "gene_columns", "gene_cells", "date_errors", "date_numeric", "date_text", "old_names", "new_names",
          "family_columns", "family_new_columns", "months", "examples"]


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("work", type=Path); p.add_argument("symbols", type=Path); p.add_argument("out", type=Path)
    p.add_argument("--processes", type=int, default=10); p.add_argument("--max-bytes", type=int, default=60_000_000)
    p.add_argument("--limit", type=int, default=0)
    p.add_argument("--done", type=Path, action="append", default=[], help="earlier output whose files are skipped")
    a = p.parse_args()
    done_keys = set()
    for d in a.done:
        with open(d) as f:
            for r in csv.DictReader(f, delimiter="\t"): done_keys.add((r["pmcid"], r["file"]))
    versions = {}
    with open(a.work / "articles.tsv") as f:
        for r in csv.DictReader(f, delimiter="\t"): versions[r["pmcid"]] = r["version"]
    jobs = []; skipped = []
    with open(a.work / "files.tsv") as f:
        for r in csv.DictReader(f, delimiter="\t"):
            if not re.search(r"\.xlsx?$", r["file"], re.I) or r["status"] != "ok": continue
            if (r["pmcid"], r["file"]) in done_keys or r["pmcid"] not in versions or not (r.get("bytes") or "").isdigit(): continue
            size = int(r["bytes"] or 0)
            if size > a.max_bytes: skipped.append(r); continue
            jobs.append((r["pmcid"], versions[r["pmcid"]], r["file"], size))
    if a.limit: jobs = jobs[: a.limit]
    print(f"{len(jobs)} files to scan; {len(skipped)} over the size cap", flush=True)
    done = 0; t0 = time.time()
    with open(a.out, "w", newline="") as f, mp.Pool(a.processes, initializer=init, initargs=(str(a.symbols),)) as pool:
        w = csv.DictWriter(f, fieldnames=FIELDS, delimiter="\t", extrasaction="ignore"); w.writeheader()
        for r in skipped:
            w.writerow(dict(pmcid=r["pmcid"], file=r["file"], bytes=r["bytes"], status="skipped_large"))
        for row in pool.imap_unordered(work, jobs, chunksize=2):
            row["months"] = json.dumps(row.get("months", {}), sort_keys=True); row["examples"] = " | ".join(row.get("examples", []))
            w.writerow(row); done += 1
            if done % 1000 == 0:
                f.flush(); print(f"{done} files in {time.time() - t0:.0f} s", flush=True)
    print(f"finished {done} files in {time.time() - t0:.0f} s", flush=True)


if __name__ == "__main__":
    main()
