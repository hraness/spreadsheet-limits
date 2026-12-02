"""Score the gene-name date screen against gene-date-design.md.
Usage: python gene_date_analysis.py SHEET_WORK_DIR OUT_DIR GENES_TSV [GENES_TSV ...]
Writes OUT_DIR/gene-date-{by-year,primary,months,check-sample}.tsv.
"""
import csv, json, math, random, re, sys
from collections import Counter, defaultdict
from pathlib import Path
import numpy as np

csv.field_size_limit(10**9)
YEAR = re.compile(r"^(.*?)\.\s+((?:19|20)\d\d)\b")
SEED = 20261201


def tsv(path, n=None):
    with open(path, newline="") as f:
        r = csv.reader(f, delimiter="\t"); head = next(r, None)
        for row in r:
            if n is None or len(row) == n: yield head, row


def wilson(k, n, z=1.959964):
    if n == 0: return float("nan"), float("nan")
    p = k / n; d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d; h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return c - h, c + h


def period(y):
    if y is None: return None
    if 2015 <= y <= 2018: return "2015-2018"
    if 2019 <= y <= 2023: return "2019-2023"
    if 2024 <= y <= 2026: return "2024-2026"
    return None


def main():
    work, out = Path(sys.argv[1]), Path(sys.argv[2]); out.mkdir(parents=True, exist_ok=True)
    years, journals = {}, {}
    for _, (pid, ver, st, doi, cit, lic, tables) in tsv(work / "articles.tsv", 7):
        m = YEAR.match(cit or "")
        years[pid] = int(m.group(2)) if m else None
        journals[pid] = m.group(1).strip() if m else ""
    rows, seen = [], set()
    for path in sys.argv[3:]:
        for head, r in tsv(path, 15):
            d = dict(zip(head, r))
            k = (d["pmcid"], d["file"])
            if k in seen: continue
            seen.add(k); rows.append(d)
    art = defaultdict(lambda: dict(gene=False, err=False, months=Counter(), fam=0, famnew=0, numeric=0, text=0, files=0, skipped=0))
    for d in rows:
        a = art[d["pmcid"]]; a["files"] += 1
        if d["status"] == "skipped_large": a["skipped"] += 1; continue
        if d["status"] != "ok": continue
        gc = int(d["gene_columns"] or 0)
        if gc > 0:
            a["gene"] = True
            a["fam"] += int(d["family_columns"] or 0); a["famnew"] += int(d["family_new_columns"] or 0)
            if int(d["date_errors"] or 0) > 0:
                a["err"] = True; a["numeric"] += int(d["date_numeric"] or 0); a["text"] += int(d["date_text"] or 0)
                a["months"].update(json.loads(d["months"] or "{}"))
    # by year
    by = defaultdict(lambda: Counter())
    for pid, a in art.items():
        y = years.get(pid)
        if y is None: by["no year"]["files_skipped_large"] += a["skipped"]; continue
        c = by[y]; c["files_skipped_large"] += a["skipped"]
        if a["gene"]:
            c["articles"] += 1; c["errors"] += a["err"]; c["fam_columns"] += a["fam"]; c["fam_new_columns"] += a["famnew"]
            c["fam_articles"] += a["fam"] > 0; c["fam_new_articles"] += a["famnew"] > 0
    with open(out / "gene-date-by-year.tsv", "w", newline="") as f:
        w = csv.writer(f, delimiter="\t")
        w.writerow(["year", "articles_with_gene_lists", "articles_with_date_errors", "prevalence", "wilson_low", "wilson_high",
                    "family_columns", "family_columns_with_new_names", "articles_with_family_entries", "of_which_using_new_names", "excel_files_skipped_over_60MB"])
        for y in sorted(k for k in by if isinstance(k, int)):
            c = by[y]; lo, hi = wilson(c["errors"], c["articles"])
            w.writerow([y, c["articles"], c["errors"], f"{c['errors'] / c['articles']:.4f}" if c["articles"] else "", f"{lo:.4f}", f"{hi:.4f}",
                        c["fam_columns"], c["fam_new_columns"], c["fam_articles"], c["fam_new_articles"], c["files_skipped_large"]])
        w.writerow(["no year", "", "", "", "", "", "", "", "", "", by["no year"]["files_skipped_large"]])
    # primary
    groups = defaultdict(list)
    for pid, a in art.items():
        p = period(years.get(pid))
        if p and a["gene"]: groups[p].append(1 if a["err"] else 0)
    rng = np.random.default_rng(SEED)
    b = np.array(groups["2015-2018"], dtype=float); f_ = np.array(groups["2024-2026"], dtype=float)
    pb, pa = b.mean(), f_.mean()
    diffs, rels = np.empty(10000), np.empty(10000)
    for i in range(10000):
        x = rng.choice(b, b.size, replace=True).mean(); z = rng.choice(f_, f_.size, replace=True).mean()
        diffs[i] = z - x; rels[i] = 1 - z / x if x > 0 else np.nan
    dlo, dhi = np.percentile(diffs, [2.5, 97.5]); rlo, rhi = np.nanpercentile(rels, [2.5, 97.5])
    rel = 1 - pa / pb
    verdict = "declined" if (rel >= 0.25 and dhi < 0) else "persisted"
    with open(out / "gene-date-primary.tsv", "w", newline="") as f:
        w = csv.writer(f, delimiter="\t")
        w.writerow(["period", "articles_with_gene_lists", "articles_with_date_errors", "prevalence", "wilson_low", "wilson_high"])
        for p in ("2015-2018", "2019-2023", "2024-2026"):
            g = groups[p]; lo, hi = wilson(sum(g), len(g))
            w.writerow([p, len(g), sum(g), f"{sum(g) / len(g):.4f}" if g else "", f"{lo:.4f}", f"{hi:.4f}"])
        w.writerow([]); w.writerow(["difference_after_minus_before", f"{pa - pb:.4f}", "bootstrap_95", f"{dlo:.4f}", f"{dhi:.4f}"])
        w.writerow(["relative_fall", f"{rel:.4f}", "bootstrap_95", f"{rlo:.4f}", f"{rhi:.4f}"])
        w.writerow(["verdict", verdict, "rule", "declined if relative fall >= 0.25 and the difference interval excludes zero"])
    # months
    mon = defaultdict(Counter); other = Counter(); nolabel = Counter(); errs = Counter()
    for pid, a in art.items():
        p = period(years.get(pid)) or "other years"
        if not a["err"]: continue
        errs[p] += 1; mon[p].update(a["months"])
        ms = {k for k, v in a["months"].items() if v > 0}
        if ms - {"sep", "mar", "dec"}: other[p] += 1
        if not ms: nolabel[p] += 1
    with open(out / "gene-date-months.tsv", "w", newline="") as f:
        w = csv.writer(f, delimiter="\t")
        months = ["jan", "feb", "mar", "apr", "may", "jun", "jul", "aug", "sep", "oct", "nov", "dec"]
        w.writerow(["period", "articles_with_errors", "with_months_other_than_sep_mar_dec", "with_no_month_label"] + [f"cells_{m}" for m in months])
        for p in ("2015-2018", "2019-2023", "2024-2026", "other years"):
            w.writerow([p, errs[p], other[p], nolabel[p]] + [mon[p][m] for m in months])
    # sample of flagged files for the check by eye: 20 distinct articles, seeded
    flagged = sorted({d["pmcid"] for d in rows if d["status"] == "ok" and int(d["date_errors"] or 0) > 0})
    random.Random(SEED).shuffle(flagged)
    pick = set(flagged[:20])
    with open(out / "gene-date-check-sample.tsv", "w", newline="") as f:
        w = csv.writer(f, delimiter="\t"); w.writerow(["pmcid", "year", "file", "date_errors", "examples"])
        for d in rows:
            if d["pmcid"] in pick and d["status"] == "ok" and int(d["date_errors"] or 0) > 0:
                w.writerow([d["pmcid"], years.get(d["pmcid"]), d["file"], d["date_errors"], d["examples"]])
    print("articles with gene lists:", sum(a["gene"] for a in art.values()), "with errors:", sum(a["err"] for a in art.values()))
    for p in ("2015-2018", "2019-2023", "2024-2026"):
        g = groups[p]; print(p, len(g), sum(g), f"{sum(g) / max(1, len(g)):.3f}")
    print("relative fall", round(rel, 3), "CI", round(rlo, 3), round(rhi, 3), "diff CI", round(dlo, 4), round(dhi, 4), verdict)


if __name__ == "__main__":
    main()
