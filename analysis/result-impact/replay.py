"""Compare published results with their source tables. Release only aggregate measurements."""

import argparse
import csv
import hashlib
import itertools
import json
import math
import re
import tempfile
import time
import urllib.request
from collections import Counter, defaultdict
from decimal import Decimal
from pathlib import Path
from xml.etree import ElementTree as ET

import xlrd
import openpyxl

HERE = Path(__file__).resolve().parent


def source_files(cache, download):
    cache.mkdir(parents=True, exist_ok=True)
    with (HERE / "replay-sources.tsv").open() as stream:
        for row in csv.DictReader(stream, delimiter="\t"):
            path = cache / row["file"]
            if download and not path.exists():
                with tempfile.NamedTemporaryFile(dir=cache, delete=False) as out:
                    tmp = Path(out.name)
                try:
                    for attempt in range(4):
                        try:
                            urllib.request.urlretrieve(row["url"], tmp)
                            break
                        except OSError:
                            if attempt == 3:
                                raise
                            time.sleep(2**attempt)
                    if hashlib.sha256(tmp.read_bytes()).hexdigest() != row["sha256"]:
                        raise ValueError(
                            "Download differs from manifest: " + row["file"]
                        )
                    tmp.replace(path)
                finally:
                    tmp.unlink(missing_ok=True)
            if hashlib.sha256(path.read_bytes()).hexdigest() != row["sha256"]:
                raise ValueError("Unexpected source bytes: " + row["file"])


def paragraphs(doc):
    return " ".join("".join(p.itertext()) for p in doc.findall(".//body//p"))


def descriptors(cache):
    ranked = xlrd.open_workbook(
        cache / "41598_2017_6625_MOESM4_ESM.xls"
    ).sheet_by_index(0)
    companion = xlrd.open_workbook(cache / "41598_2017_6625_MOESM5_ESM.xls")
    repeated = companion.sheet_by_index(1)
    if ranked.nrows != repeated.nrows or any(
        ranked.row_values(i) != repeated.row_values(i) for i in range(1, ranked.nrows)
    ):
        raise ValueError("The two descriptor rankings differ")
    scores = ranked.col_values(1)[1:]
    if any(a < b for a, b in zip(scores, scores[1:])):
        raise ValueError("Descriptor scores are not in decreasing order")
    bins = companion.sheet_by_index(0)
    counts = [int(value) for value in bins.col_values(1)[1:]]
    tested = {
        str(limit): sum(value >= limit for value in scores)
        for limit in (0.50, 0.45, 0.40)
    }
    doc = ET.parse(cache / "PMC5524700.xml")
    text = " ".join(paragraphs(doc).replace(",", "").split())
    section = text.split("Three sets of IEDs were chosen", 1)[1]
    reported = {
        limit: int(n)
        for n, limit in re.findall(
            r"(\d+) IEDs (?:that showed|with) r value ≥ (0\.\d+)",
            section.split("(", 1)[0],
        )
    }
    if f"The remaining {sum(counts)} IEDs" not in text or reported != tested:
        raise ValueError("The published count or its association with a cutoff differs")
    return dict(
        retained=len(scores),
        lowest_score=min(scores),
        reported_score_bands=counts,
        all_descriptors=sum(counts),
        retained_by_inclusive_threshold=tested,
        retained_strictly_above_0_45=sum(v > 0.45 for v in scores),
        retained_below_0_3=sum(v < 0.3 for v in scores),
        reported_below_0_3=sum(counts[-3:]),
    )


def printed_match(value, printed):
    number = Decimal(printed)
    half_unit = Decimal(1).scaleb(number.as_tuple().exponent) / 2
    return abs(Decimal(str(value)) - number) <= half_unit


def cattle(cache):
    markers = xlrd.open_workbook(cache / "srep31109-s2.xls", on_demand=True)
    keys = set()
    ends = []
    for sheet in markers.sheets()[:2]:
        keys.update(sheet.col_values(0)[2:])
        ends.append([sheet.nrows, int(sheet.cell_value(sheet.nrows - 1, 1))])
    sig = xlrd.open_workbook(cache / "srep31109-s3.xls", on_demand=True).sheet_by_index(
        0
    )
    doc = ET.parse(cache / "PMC4979022.xml")
    table = next(
        t for t in doc.findall(".//table-wrap") if t.findtext("label") == "Table 2"
    )
    typed = {}
    for row in table.iter("tr"):
        cells = ["".join(cell.itertext()).strip() for cell in row]
        if cells and re.fullmatch(r"S\d+_\d+", cells[0]):
            typed[cells[0]] = cells
    effects = defaultdict(list)
    for i in range(sig.nrows):
        marker = str(sig.cell_value(i, 0))
        if marker in typed:
            effects[marker].append(sig.row_values(i))
    by_chromosome = Counter()
    matched_results = 0
    total_results = 0
    for marker, cells in typed.items():
        rows = effects[marker]
        if not all(
            (int(r[1]), int(r[2]), r[4]) == (int(cells[1]), int(cells[2]), cells[3])
            for r in rows
        ):
            raise ValueError("Inconsistent marker, coordinate or accession")
        if rows:
            by_chromosome[cells[1]] += 1
        # Jointly match raw and adjusted P within each reported model, in either model order.
        numbers = r"\d+(?:\.\d+)?(?:[Ee][+−-]?\d+)?"
        values = [re.findall(numbers, cells[j].replace("−", "-")) for j in (7, 8)]
        for raw, adjusted in zip(*values, strict=True):
            total_results += 1
            matched_results += any(
                printed_match(r[16], raw) and printed_match(r[19], adjusted)
                for r in rows
            )
    return dict(
        marker_sheet_ends_rows_and_chromosome=ends,
        published_markers=len(typed),
        joined_markers=sum(map(bool, effects.values())),
        missing_from_marker_sheets=len(set(typed) - keys),
        chromosome_14_markers=by_chromosome["14"],
        chromosome_14_missing=sum(
            c[1] == "14" and k not in keys for k, c in typed.items()
        ),
        published_model_pairs=total_results,
        paired_raw_and_BH_at_printed_precision=matched_results,
    )


def cotton(cache):
    book = xlrd.open_workbook(cache / "PBI-19-109-s001.xls", on_demand=True)
    short, companion, traits = (
        book.sheet_by_name(n) for n in ("Table S14", "Table S15", "Table S20")
    )
    retained = ["S" + str(int(n)) for n in short.row_values(1)[3:]]
    phenotyped = set(traits.col_values(0)[3:])
    marker = 16453277
    row = short.col_values(1).index(marker)
    cut = dict(zip(retained, short.row_values(row)[3:], strict=True))
    col = companion.row_values(1).index(f"rsA05_{marker}")
    full = dict(
        zip(companion.col_values(0)[2:], companion.col_values(col)[2:], strict=True)
    )
    article = paragraphs(ET.parse(cache / "PMC7769233.xml"))
    stated = int(
        re.search(r"(\d+) accessions exhibiting the T/T homozygous allele", article)[1]
    )
    return dict(
        phenotyped=len(phenotyped),
        genotyped=len(full),
        deposited=len(cut),
        shared_calls_matching=sum(full[k] == v for k, v in cut.items()),
        phenotyped_TT_reported=stated,
        phenotyped_TT_full=sum(full[k] == "TT" for k in phenotyped),
        phenotyped_TT_short=sum(cut.get(k) == "TT" for k in phenotyped),
    )


def encode(sequence):
    # Bit sets let us compare all unambiguous sites after pairwise deletion of gaps.
    positions = [
        int("".join("1" if b == base else "0" for b in sequence), 2) for base in "ACGT"
    ]
    return (*positions, positions[0] | positions[1] | positions[2] | positions[3])


def k2p(left, right):
    a, c, g, t, mask = left
    b, d, h, u, other = right
    n = (mask & other).bit_count()
    same = ((a & b) | (c & d) | (g & h) | (t & u)).bit_count()
    transitions = ((a & h) | (g & b) | (c & u) | (t & d)).bit_count()
    p = transitions / n
    q = (n - same - transitions) / n
    return -0.5 * math.log1p(-2 * p - q) - 0.25 * math.log1p(-2 * q)


def midges(cache):
    text = (cache / "pone.0138993.s002.fas").read_text()
    labels, seqs = [], []
    for record in text.split(">")[1:]:
        name, *lines = record.strip().splitlines()
        labels.append(name.strip())
        seqs.append("".join(lines).upper())
    if {len(s) for s in seqs} != {660} or any(s[:2] != "--" for s in seqs):
        raise ValueError("Expected 658 alignment positions after two all-gap columns")
    data = list(map(encode, seqs))
    sheet = xlrd.open_workbook(
        cache / "pone.0138993.s004.xls", on_demand=True
    ).sheet_by_index(0)

    def specimen_key(label):
        # Nine labels in the matrix add a barcode-cluster label to the specimen ID.
        return re.sub(
            r"[^a-z0-9]", "", re.sub(r"_BOLD[A-Z]{3}\d{4}_", "_", label).lower()
        )

    ordered = [specimen_key(label) for label in labels]
    if (
        len(set(ordered)) != len(labels)
        or list(map(specimen_key, sheet.col_values(0)[: len(labels)])) != ordered
    ):
        raise ValueError("Alignment and worksheet order differ")
    present = agreement = 0
    for i, seq in enumerate(data):
        for j, v in enumerate(sheet.row_values(i, 1, min(i + 1, sheet.ncols))):
            if isinstance(v, float):
                present += 1
                agreement += abs(k2p(seq, data[j]) - v) <= 0.000500001
    within = xlrd.open_workbook(
        cache / "pone.0138993.s005.xls", on_demand=True
    ).sheet_by_index(0)
    matches, unavailable, tested = [], [], 0
    for name, published in zip(
        within.col_values(0)[1:], within.col_values(1)[1:], strict=True
    ):
        if (
            not re.fullmatch(r"Tanytarsus [a-z]+", name)
            or not isinstance(published, float)
            or published <= 0
        ):
            continue
        prefix = name.replace(" ", "_") + "_"
        indices = [i for i, label in enumerate(labels) if label.startswith(prefix)]
        if len(indices) < 2:
            continue
        tested += 1
        distances = [
            k2p(data[a], data[b]) for a, b in itertools.combinations(indices, 2)
        ]
        if abs(math.fsum(distances) / len(distances) - published) < 1e-12:
            matches.append(name)
            if min(indices) >= sheet.ncols - 1:
                unavailable.append(name)
    return dict(
        specimens=len(labels),
        possible_pairs=math.comb(len(labels), 2),
        deposited_pairs=present,
        deposited_agree_at_three_decimals=agreement,
        named_positive_means_tested=tested,
        positive_means_matching=matches,
        matching_means_without_a_retained_within_group_pair=unavailable,
    )


def isomers(cache):
    sheet = xlrd.open_workbook(cache / "10886_2015_631_MOESM1_ESM.xls").sheet_by_index(
        0
    )
    headers = sheet.row_values(0)
    prefixes = ("AE", "DE", "MM", "DM", "TM", "TEM")
    counts = [
        sum(bool(re.fullmatch(prefix + r"\d+(?:\.\d+)*", h)) for h in headers)
        for prefix in prefixes
    ]
    body = paragraphs(ET.parse(cache / "PMC4619461.xml"))
    stated = re.search(
        r"(\d+) different structural isomers, which could be further classified into ([^.]+?) isomers",
        body,
    )
    reported = [int(n) for n in re.findall(r"\b\d+\b", stated[2])]
    return dict(
        columns=sheet.ncols,
        terminal_class=headers[-1],
        identified_isomers_per_class=counts,
        reported_counts=reported,
        reported_total=int(stated[1]),
        species_with_terminal_class=sum(
            v == "1" or v == 1 for v in sheet.col_values(sheet.ncols - 1)[1:]
        ),
    )


def sparrows(cache):
    sheet = xlrd.open_workbook(
        cache / "41467_2023_42786_MOESM6_ESM.xls", on_demand=True
    ).sheet_by_name("Fig2")
    # chr_ordered is the plotting variable. A single contig can have other alignment labels.
    groups = sheet.col_values(7)[1:]
    chr_names = {str(int(v)) if isinstance(v, float) else v for v in groups}
    figure = ET.parse(cache / "PMC10630373.xml").find('.//fig[@id="Fig2"]')
    loci = re.findall(
        r"(\d+) \(chr (\d+)\)", "".join(figure.find("caption").itertext())
    )
    return dict(
        deposited_rows=sheet.nrows - 1,
        last_plot_index=int(sheet.cell_value(sheet.nrows - 1, 9)),
        deposited_chromosome_labels=sorted(chr_names),
        last_plot_group=groups[-1],
        highlighted_chromosomes=[chrom for _, chrom in loci],
        highlighted_chromosomes_missing=[
            chrom for _, chrom in loci if chrom not in chr_names
        ],
        retained_rows_for_highlighted_contigs={
            c: sheet.col_values(0).count("Contig" + c + "_pilon") for c, _ in loci
        },
    )


def pears(cache):
    short = xlrd.open_workbook(cache / "1471-2164-13-700-S3.xls").sheet_by_name(
        "annotation"
    )
    retained = set(short.col_values(0)[1:])
    last = short.cell_value(short.nrows - 1, 0)
    doc = ET.parse(cache / "PMC3562153.xml")
    body = next(
        " ".join("".join(p.itertext()).split())
        for p in doc.findall(".//body//p")
        if "Of these, 1,228 were down-regulated" in "".join(p.itertext())
    ).replace(",", "")
    prose = re.findall(
        r"(\d+) (?:genes were significantly differentially expressed|DEGs).*?(\d+) (?:were )?down-regulated and (\d+) (?:were )?up-regulated",
        body,
    )
    if len(prose) != 3:
        raise ValueError("Unexpected Figure 5 comparison paragraph")
    result = {}
    for file_no, reported_counts in zip([7, 10, 12], prose, strict=True):
        reported, down, up = map(int, reported_counts)
        # The three .xls result files are tab-delimited text, irrespective of extension.
        with (cache / f"1471-2164-13-700-S{file_no}.xls").open(
            encoding="latin1"
        ) as src:
            records = list(csv.DictReader(src, delimiter="\t"))
        direction = next(k for k in records[0] if k.startswith("Up-Down-Regulation"))
        counts = Counter(row[direction] for row in records)
        if len(records) != reported or counts != {"Down": down, "Up": up}:
            raise ValueError("Published gene counts differ from the result table")
        named = {
            r["GeneID"]
            for r in records
            if re.fullmatch(r"Unigene\d+_Mpfb2", r["GeneID"])
        }
        absent = named - retained
        result[str(file_no)] = dict(
            reported=reported,
            companion_rows=len(records),
            directions=dict(counts),
            unique_unigene_ids=len(named),
            missing_after_last=sum(v > last for v in absent),
            missing_before_last=sum(v <= last for v in absent),
        )
    return result


def rna_stability(cache):
    book = openpyxl.load_workbook(
        cache / "41594_2023_997_MOESM5_ESM.xlsx", read_only=True, data_only=True
    )
    sheet = book["Extended Data Figure 2C"]
    values = sheet.values
    header = next(values)
    column = header.index("Replicate and condition")
    counts = Counter(row[column] for row in values if row[column])
    book.close()
    # Transcribed from Extended Data Figure 2c in the hashed figure image.
    plotted = [
        t + "_" + group
        for t in ["no4SU", *(f"T{i}" for i in range(8))]
        for group in ("DMSO", "STM2457")
    ]
    if not set(counts).issubset(plotted):
        raise ValueError("Unrecognized condition label")
    return dict(
        deposited_records=sum(counts.values()),
        counts_by_condition=dict(counts),
        plotted_groups=len(plotted),
        absent_plotted_groups=[g for g in plotted if g not in counts],
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("cache", type=Path)
    parser.add_argument("--download", action="store_true")
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    source_files(args.cache, args.download)
    result = {
        pid: test(args.cache)
        for pid, test in [
            ("PMC4583400", midges),
            ("PMC4619461", isomers),
            ("PMC4979022", cattle),
            ("PMC5524700", descriptors),
            ("PMC7769233", cotton),
            ("PMC10630373", sparrows),
            ("PMC3562153", pears),
            ("PMC10442230", rna_stability),
        ]
    }
    if args.check:
        if json.loads((HERE / "replays.json").read_text()) != result:
            raise ValueError("Source measurements differ from the release")
        print(f"All {len(result)} source comparisons reproduced.")
    else:
        print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
