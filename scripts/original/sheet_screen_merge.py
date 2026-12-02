"""Merge the two screen processes into one work folder (design addition after the development classification).

Usage: python -I sheet_screen_merge.py INVENTORY_DIR OUT_DIR --part DIR FIRST LAST [--part ...] [--extra DIR ...]
Rows for sampled positions FIRST to LAST-1 come from that part's DIR. A part stopped by a signal can end with a
partial line, which is dropped, and its last rows can be missing from one of the three files; an article counts as
complete only when its file rows match the number of tables listed and every measured file has one row per sheet.
Rows from each --extra
folder (repeat screens made with sheet_screen.py --positions) replace that article's rows. Hit files are linked into
OUT_DIR/hits. OUT_DIR/merge-report.txt lists articles whose listed tables were not all measured, and sampled
positions with no record; OUT_DIR/rescreen-positions.txt lists both for a repeat screen.
"""
import argparse, collections, csv, os, sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from sheet_screen import sample  # noqa: E402

csv.field_size_limit(10**9)


def read(path, n):
    text = Path(path).read_text(newline="")
    if text and not text.endswith("\n"): text = text[:text.rstrip("\r\n").rfind("\n") + 1]
    r = csv.reader(text.splitlines(keepends=True), delimiter="\t"); head = next(r)
    return head, [row for row in r if len(row) == n]


def main():
    a = argparse.ArgumentParser(description=__doc__)
    a.add_argument("inventory"); a.add_argument("out", type=Path)
    a.add_argument("--part", nargs=3, action="append", required=True, metavar=("DIR", "FIRST", "LAST"))
    a.add_argument("--extra", type=Path, nargs="*", default=[])
    o = a.parse_args()
    total, picks = sample(o.inventory, 1000000, 20261201)
    pos = {p: i for i, (p, v) in enumerate(picks)}
    tables = {"articles.tsv": 7, "files.tsv": 6, "sheets.tsv": 5}
    heads, chosen = {}, {k: collections.defaultdict(list) for k in tables}
    sources = [(Path(d), (lambda lo, hi: (lambda i: lo <= i < hi))(int(f), int(l))) for d, f, l in o.part]
    for src, keep in sources:
        for name, n in tables.items():
            heads[name], rows = read(src / name, n)
            for row in rows:
                i = pos.get(row[0])
                if i is not None and keep(i): chosen[name][row[0]].append((src, row))
    for src in o.extra:
        got = {name: read(src / name, n)[1] for name, n in tables.items()}
        redo = {row[0] for row in got["articles.tsv"]}
        for name in tables:
            for p in redo: chosen[name].pop(p, None)
            for row in got[name]: chosen[name][row[0]].append((src, row))
    o.out.mkdir(parents=True, exist_ok=True); (o.out / "hits").mkdir(exist_ok=True)
    incomplete, seen = [], set()
    for p, recs in chosen["articles.tsv"].items():
        seen.add(p)
        src, row = recs[-1]
        frows = [r for _, r in chosen["files.tsv"].get(p, [])]
        scount = collections.Counter(r[1] for _, r in chosen["sheets.tsv"].get(p, []))
        short = [r[1] for r in frows if r[3] == "ok" and scount[r[1]] != int(r[4] or 0)]
        if row[2] == "ok" and (len(frows) != int(row[6] or 0) or short):
            incomplete.append((pos[p], p, int(row[6] or 0), len(frows) - len(short)))
    missing = sorted(i for i, (p, v) in enumerate(picks) if p not in seen)
    bad = {p for _, p, _, _ in incomplete}
    for name in tables:
        with open(o.out / name, "w", newline="") as f:
            w = csv.writer(f, delimiter="\t"); w.writerow(heads[name])
            for p in sorted(chosen[name], key=lambda q: pos[q]):
                recs = chosen[name][p][-1:] if name == "articles.tsv" else chosen[name][p]
                for src, row in recs: w.writerow(row)
    links, hit_index = 0, {}
    for p, recs in chosen["articles.tsv"].items():
        src = recs[-1][0]
        if src not in hit_index:  # list each part's hits once instead of once per article
            hit_index[src] = collections.defaultdict(list)
            for h in (src / "hits").iterdir(): hit_index[src][h.name.split("__", 1)[0]].append(h)
        for h in hit_index[src].get(p, []):
            dst = o.out / "hits" / h.name
            if not dst.exists(): os.symlink(h.resolve(), dst); links += 1
    with open(o.out / "merge-report.txt", "w") as f:
        f.write(f"inventory {total} articles; sample {len(picks)}; parts {[(d, int(a_), int(b_), picks[int(a_)][0]) for d, a_, b_ in o.part]}\n")
        f.write(f"articles recorded {len(seen)}; positions with no record {len(missing)}; articles with tables not all measured {len(incomplete)}; hit files linked {links}\n")
        for i, p, want, got in sorted(incomplete): f.write(f"incomplete position {i} {p}: {got} of {want} listed tables recorded\n")
        for i in missing[:200]: f.write(f"missing position {i} {picks[i][0]}\n")
    (o.out / "rescreen-positions.txt").write_text("".join(f"{i}\n" for i in sorted({i for i, *_ in incomplete} | set(missing))))
    print(open(o.out / "merge-report.txt").read()[:3000])


if __name__ == "__main__":
    main()
