"""Recompute aggregate case evidence from pinned public inputs. Python 3.11+."""

import argparse
import csv
import hashlib
import io
import json
import os
import re
import shutil
import tempfile
import urllib.request
from collections import Counter, defaultdict
from pathlib import Path
from xml.etree import ElementTree as ET

import openpyxl
import xlrd


HERE = Path(__file__).resolve().parent


def text(node):
    return " ".join(" ".join(node.itertext()).split())


def xls(path):
    return xlrd.open_workbook(path, on_demand=True, logfile=io.StringIO())


def digest(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def sorted_ena_hash(path):
    with path.open(newline="") as stream:
        records = csv.DictReader(stream, delimiter="\t")
        lines = ["\t".join(rec[k] for k in ("run_accession", "sample_accession", "sample_alias")) for rec in records]
    return hashlib.sha256(("\n".join(sorted(lines)) + "\n").encode()).hexdigest()


def verify(path, record):
    if digest(path) == record["sha256"]:
        return
    if "sorted_rows_sha256" in record and sorted_ena_hash(path) == record["sorted_rows_sha256"]:
        return
    raise ValueError(f"Source has changed: {path.name}. The release retains its original hash.")


def prepare(cache, record, download):
    path = cache / record["file"]
    if path.is_file():
        verify(path, record)
        return
    if not download:
        raise FileNotFoundError(f"Missing {path.name}. Use --download to retrieve it.")
    request = urllib.request.Request(record["url"], headers={"User-Agent": "spreadsheet-limits-exhibit-replay/1.0"})
    cache.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(dir=cache, delete=False) as stream:
        part = Path(stream.name)
    try:
        with urllib.request.urlopen(request, timeout=120) as response, part.open("wb") as target:
            shutil.copyfileobj(response, target)
        verify(part, record)
        os.replace(part, path)
    finally:
        part.unlink(missing_ok=True)


def methylation(cache):
    """Compare the stored pooled adjustment with one using only exported, valid p-values."""
    valid_p = []
    significant = []
    ranks = {}
    invalid = 0
    contrasts = set()
    with (cache / "12933_2026_3101_MOESM9_ESM.csv").open(newline="") as stream:
        for file_rank, row in enumerate(csv.DictReader(stream), 1):
            p = float(row["P.Value"])
            q = float(row["fdr_global*"])
            contrasts.add(row["comparison"])
            if 0 <= p <= 1:
                valid_p.append(p)
            else:
                invalid += 1
            if file_rank in (10, 100):
                ranks[file_rank] = (p, q)
            if q < 0.05:
                significant.append((row["Name"], row["comparison"]))

    valid_p.sort()
    ratios = {}
    for rank, (p, q) in ranks.items():
        if valid_p[rank - 1] != p:
            raise ValueError(f"Exported rank {rank} differs after sorting valid p-values.")
        ratios[str(rank)] = round(q * rank / p)

    control = {site for site, contrast in significant if contrast == "within_g1"}
    survivors = [(site, contrast) for site, contrast in significant if site not in control and contrast != "within_g1"]
    # Benjamini-Hochberg step-up with the reuser's truncated family and a level of 0.05.
    cutoff_rank = max((i for i, p in enumerate(valid_p, 1) if p <= 0.05 * i / len(valid_p)), default=0)
    return {
        "data_records": len(valid_p) + invalid,
        "contrasts": len(contrasts),
        "valid_p_values": len(valid_p),
        "out_of_range_p_values": invalid,
        "q_times_rank_over_p_rounded": ratios,
        "stored_q_below_0_05_associations": len(significant),
        "distinct_control_significant_sites": len(control),
        "remaining_distinct_sites_after_authors_control_rule": len({site for site, _ in survivors}),
        "truncated_family_bh_rejections_before_control_filter": cutoff_rank,
    }


def apple(cache):
    illustrative = xls(cache / "hortres201657-s9.xls")
    groups = [name for name in illustrative.sheet_names() if name.startswith("LG")]
    headers = [illustrative.sheet_by_name(name).row_values(0)[2:] for name in groups]
    if not all(header == headers[0] for header in headers):
        raise ValueError("The integrated map sheets have different specimen headings.")
    # e.g. m12_B001 identifies a maternal contribution in family 12_B.
    families = {re.fullmatch(r"m(.+?)[0-9]+[a-z]?", token)[1] for token in headers[0]}

    root = ET.parse(cache / "PMC5120355.1.xml")
    table = root.find(".//table-wrap[@id='tbl2']")
    rows = [[text(cell) for cell in row] for row in table.findall(".//tr")]
    family_columns = rows[0][1:22]
    panel_b = rows[rows.index(["(b)"]):]
    totals = next(row for row in panel_b if row and row[0] == "Total")
    maps = xls(cache / "hortres201657-s5.xls")
    differing = {}
    matched_omitted = 0
    for family, reported in zip(family_columns, totals[1:22]):
        # Table 2 abbreviates the sheet name PiRea to PiRe. Footnote letters follow several totals.
        name = "PiRea" if family == "PiRe" else family
        sheet = maps.sheet_by_name(name)
        observed = sum(value != "" for value in sheet.col_values(2, 1))
        expected = int(re.match(r"[0-9]+", reported.replace(" ", ""))[0])
        if observed != expected:
            differing[family] = {"companion_file": observed, "article": expected}
        elif family not in families:
            matched_omitted += 1
        if family == "TeBr":
            tebr_count = observed
        maps.unload_sheet(name)

    positions = xls(cache / "hortres201657-s10.xls").sheet_by_name("LG15")
    visible_counts = [sum(value for value in positions.row_values(i, 4) if isinstance(value, (float, int)))
                      for i in range(1, positions.nrows)]
    return {
        "integrated_map_sheets": len(headers),
        "maternal_columns_in_each": len(headers[0]),
        "families_visible_in_each": len(families),
        "families_in_table_2b": len(family_columns),
        "companion_family_totals_matching_table_2b": len(family_columns) - len(differing),
        "matches_among_families_missing_from_integrated_file": matched_omitted,
        "companion_marker_counts_differing_from_table_2b": differing,
        "tebr_companion_markers": tebr_count,
        "lg15_expected_position_rows": len(visible_counts),
        "lg15_observed_position_columns": positions.ncols - 4,
        "lg15_rows_with_visible_counts_below_1000": sum(n < 1000 for n in visible_counts),
    }


def pisa(cache):
    counts = {}
    for cohort, file in [("students", "s001"), ("schools", "s002")]:
        workbook = xls(cache / f"pone.0329770.{file}.xls")
        sheet = workbook.sheet_by_index(0)
        if sheet.cell_value(0, 0) != "CNT":
            raise ValueError("Country field missing.")
        labels = Counter(sheet.col_values(0, 1))
        counts[cohort] = {"records": sum(labels.values()), "width": sheet.ncols, "country_codes": len(labels)}
        if cohort == "students":
            counts[cohort]["records_per_country_code"] = dict(sorted(labels.items()))
        del workbook, sheet
    root = ET.parse(cache / "PMC12574892.1.xml")
    rows = root.findall(".//table-wrap[@id='pone.0329770.t002']//tr")
    row = next([text(cell) for cell in tr] for tr in rows if text(tr[0]) == "Student cognitive performance")
    counts["table_2_cognitive_performance_n"] = {"OECD": int(row[1].replace(",", "")), "non_OECD": int(row[5].replace(",", ""))}
    return counts


def diet(cache):
    sheet = xls(cache / "41598_2019_41837_MOESM2_ESM.xls").sheet_by_index(0)
    workbook_visits = set()
    for heading in sheet.row_values(2)[1:]:
        match = re.fullmatch(r"TP(\d+)_.*_(\d+)", heading)
        workbook_visits.add(tuple(map(int, match.groups())))
    reported_visits = defaultdict(set)
    with (cache / "PRJEB28572-metadata.tsv").open(newline="") as stream:
        records = list(csv.DictReader(stream, delimiter="\t"))
    for record in records:
        match = re.search(r"Visit(\d+)_(\d+)$", record["sample_alias"], re.I)
        visit, person = map(int, match.groups())
        reported_visits[person].add(visit)
    workbook_people = {person for _, person in workbook_visits}
    return {
        "sample_columns": len(workbook_visits),
        "people_in_workbook": len(workbook_people),
        "samples_by_timepoint": {str(k): v for k, v in sorted(Counter(v for v, _ in workbook_visits).items())},
        "ena_distinct_samples": len({r["sample_accession"] for r in records}),
        "ena_distinct_runs": len({r["run_accession"] for r in records}),
        "ena_people_with_nine_labelled_visits": sum(set(range(1, 10)) <= dates for dates in reported_visits.values()),
        "workbook_pairs_matching_ena_aliases": sum(v in reported_visits[p] for v, p in workbook_visits),
        "workbook_people_with_nine_ena_aliases": sum(set(range(1, 10)) <= reported_visits[p] for p in workbook_people),
    }


def expression(cache):
    workbook = openpyxl.load_workbook(cache / "43856_2025_934_MOESM4_ESM.xlsx", read_only=True, data_only=True)
    try:
        header = next(workbook["Figure2_a"].iter_rows(values_only=True, max_row=1))
        genes = {gene for gene in header[1:] if gene}
        references = []
        for name in ("Figure1_e", "Figure2_f", "Figure2_i", "Figure2_j"):
            sheet = workbook[name]
            references.append({row[0] for row in sheet.iter_rows(min_row=2, max_col=1, values_only=True) if row[0]})
        if not all(s == references[0] for s in references) or not genes <= references[0]:
            raise ValueError("Companion gene sets differ.")
        omitted = references[0] - genes
        return {
            "last_column": len(header), "distinct_genes": len(genes), "companion_sheets": len(references),
            "distinct_companion_genes": len(references[0]), "missing_distinct_genes": len(omitted),
            "all_missing_symbols_sort_after_last_exported_symbol": all(g > header[-1] for g in omitted),
        }
    finally:
        workbook.close()


def melanoma(cache):
    book = openpyxl.load_workbook(cache / "41467_2022_30446_MOESM1_ESM.xlsx", read_only=True, data_only=True)
    try:
        sheet = book["MAF Sun-Exposed Melanoma"]
        filled = sum(row[0] is not None for row in sheet.iter_rows(values_only=True, min_col=1, max_col=1))
        return {"corrected_sheet_rows_with_a_first_column_value_including_heading": filled}
    finally:
        book.close()


def skin(cache):
    old = xls(cache / "srep11845-s6.xls")
    new = openpyxl.load_workbook(cache / "41598_2015_BFsrep11845_MOESM6_ESM.xlsx", read_only=True, data_only=True)
    counts = {}
    try:
        for sheet in new:
            previous = old.sheet_by_name(sheet.title)
            first = sum(isinstance(cell, (int, float)) for cell in previous.col_values(2))
            second = sum(isinstance(row[0], (int, float)) for row in
                         sheet.iter_rows(values_only=True, min_col=3, max_col=3))
            counts[sheet.title] = {"archived_numeric_records": first, "publisher_numeric_records": second}
        return {"per_sheet": counts, "archive_total": sum(v["archived_numeric_records"] for v in counts.values()),
                "publisher_total": sum(v["publisher_numeric_records"] for v in counts.values())}
    finally:
        new.close()


AUDITS = {"PMC13041278": methylation, "PMC5120355": apple, "PMC12574892": pisa, "PMC6445088": diet,
          "PMC12170858": expression, "PMC9090916": melanoma, "PMC4767136": skin}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("cache", type=Path, help="local directory for source files")
    parser.add_argument("--case", choices=AUDITS, action="append", help="restrict the replay to an article (repeatable)")
    parser.add_argument("--download", action="store_true", help="download missing sources after checking local cache")
    parser.add_argument("--check", action="store_true", help="compare output against the archived aggregate results")
    options = parser.parse_args()
    manifest = json.loads((HERE / "exhibit-sources.json").read_text())["cases"]
    selected = options.case or list(AUDITS)
    results = {}
    for case in selected:
        for record in manifest[case]:
            prepare(options.cache, record, options.download)
        results[case] = AUDITS[case](options.cache)
    if options.check:
        saved = json.loads((HERE / "exhibit-results.json").read_text())
        for case in selected:
            if results[case] != saved[case]:
                raise SystemExit(f"Result changed for {case}.")
    print(json.dumps(results, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
