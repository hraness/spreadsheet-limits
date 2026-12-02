"""Count tables at spreadsheet limits in the screen output (design: sheet-limit-design.md).
Usage: python sheet_limit_analysis.py WORK_DIR OUT_DIR
Reads WORK_DIR/articles.tsv, files.tsv and sheets.tsv. Writes OUT_DIR/sheet-limit-{denominators,spikes,windows,hits}.tsv.
"""
import csv, math, re, sys
from collections import Counter, defaultdict
from pathlib import Path

csv.field_size_limit(10**9)
YEAR = re.compile(r"^(.*?)\.\s+((?:19|20)\d\d)\b")


def rows(path, n):
    with open(path, newline="") as f:
        r = csv.reader(f, delimiter="\t")
        next(r, None)
        for row in r:
            if len(row) == n: yield row


def poisson_log10_upper(k, lam):
    """log10 P(X >= k) for X ~ Poisson(lam), summed in log space."""
    if k <= 0: return 0.0
    terms = [i * math.log(lam) - lam - math.lgamma(i + 1) for i in range(k, k + 400)]
    m = max(terms)
    return (m + math.log(sum(math.exp(t - m) for t in terms))) / math.log(10)


def fmt(name):
    e = name.rsplit(".", 1)[-1].lower()
    return e if e in ("xls", "xlsx") else "text"


def main():
    work, out = Path(sys.argv[1]), Path(sys.argv[2]); out.mkdir(parents=True, exist_ok=True)
    arts = {}
    for pid, ver, status, doi, cit, lic, tables in rows(work / "articles.tsv", 7):
        m = YEAR.match(cit or "")
        arts[pid] = dict(status=status, doi=doi, citation=cit, license=lic, tables=tables,
                         journal=m.group(1).strip() if m else "", year=m.group(2) if m else "")
    files = list(rows(work / "files.tsv", 6))
    sheets = [s for s in rows(work / "sheets.tsv", 5) if s[3].isdigit()]
    okfiles = {(p, f) for p, f, b, st, n, mx in files if st == "ok"}
    sheets = [s for s in sheets if (s[0], s[1]) in okfiles]

    den = []
    den.append(("articles with metadata", sum(a["status"] == "ok" for a in arts.values())))
    den.append(("articles missing metadata", sum(a["status"] != "ok" for a in arts.values())))
    den.append(("articles listing an eligible table file", sum(a["status"] == "ok" and a["tables"].isdigit() and int(a["tables"]) > 0 for a in arts.values())))
    st = Counter((fmt(f), "error" if s.startswith("error") else s) for p, f, b, s, n, mx in files)
    for (k, s), v in sorted(st.items()): den.append((f"{k} files {s}", v))
    by = Counter(fmt(s[1]) for s in sheets)
    for k, v in sorted(by.items()): den.append((f"{k} worksheets or text tables measured", v))
    den.append(("articles with a measured table", len({s[0] for s in sheets})))
    with open(out / "sheet-limit-denominators.tsv", "w", newline="") as f:
        w = csv.writer(f, delimiter="\t"); w.writerow(["quantity", "count"]); w.writerows(den)

    # signatures: (name, selector of tables, measured value, limit, primary?)
    sigs = [
        ("65,536 rows, all tables (primary)", lambda s: True, 3, 65536),
        ("65,536 rows, .xls worksheets", lambda s: fmt(s[1]) == "xls", 3, 65536),
        ("65,536 rows, .xlsx worksheets", lambda s: fmt(s[1]) == "xlsx", 3, 65536),
        ("65,536 lines, text files (exploratory)", lambda s: fmt(s[1]) == "text", 3, 65536),
        ("1,048,576 rows (exploratory)", lambda s: True, 3, 1048576),
        ("256 columns, .xls worksheets (exploratory)", lambda s: fmt(s[1]) == "xls", 4, 256),
        ("16,384 columns, .xlsx worksheets (exploratory)", lambda s: fmt(s[1]) == "xlsx", 4, 16384),
    ]
    spikes, windows = [], []
    for name, sel, col, lim in sigs:
        c = Counter()
        for s in sheets:
            if sel(s) and s[col].isdigit(): c[int(s[col])] += 1
        at = c[lim]
        below = sum(c[v] for v in range(lim - 100, lim)); above = sum(c[v] for v in range(lim + 1, lim + 101))
        lam = (below + above) / 200
        lam_floor = max(lam, 1 / 200)  # if both windows are empty, use one table in 200 values as a conservative floor
        spikes.append((name, lim, at, below, above, f"{lam:.4f}", f"{at / lam_floor:.0f}" if at else "0",
                       f"{poisson_log10_upper(at, lam_floor):.1f}", sum(1 for s in sheets if sel(s))))
        for v in range(lim - 100, lim + 101):
            if c[v]: windows.append((name, v, c[v]))
    with open(out / "sheet-limit-spikes.tsv", "w", newline="") as f:
        w = csv.writer(f, delimiter="\t")
        w.writerow(["signature", "limit", "tables_at_limit", "tables_100_below", "tables_100_above", "mean_per_value_in_windows",
                    "ratio_to_window_mean_or_floor", "log10_poisson_p_upper", "tables_measured"])
        w.writerows(spikes)
    with open(out / "sheet-limit-windows.tsv", "w", newline="") as f:
        w = csv.writer(f, delimiter="\t"); w.writerow(["signature", "value", "tables"]); w.writerows(windows)

    hits = [s for s in sheets if s[3] in ("65536", "1048576") or (fmt(s[1]) == "xls" and s[4] == "256") or (fmt(s[1]) == "xlsx" and s[4] == "16384")]
    with open(out / "sheet-limit-hits.tsv", "w", newline="") as f:
        w = csv.writer(f, delimiter="\t")
        w.writerow(["pmcid", "file", "sheet", "rows", "columns", "format", "journal", "year", "doi", "license"])
        for s in sorted(hits):
            a = arts.get(s[0], {})
            w.writerow(s + [fmt(s[1]), a.get("journal", ""), a.get("year", ""), a.get("doi", ""), a.get("license", "")])
    for r in den: print(*r, sep="\t")
    for r in spikes: print(*r, sep="\t")


if __name__ == "__main__":
    main()
