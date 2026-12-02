#!/usr/bin/env python3
"""Recompute published-cohort matches and write only aggregate results to stdout."""

import argparse
import csv
import hashlib
import io
import json
import re
import urllib.request
import xml.etree.ElementTree as ET
import zipfile
from collections import Counter, defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
MODEL = "approx_posterior_by_alt.dispersion.tsv"
EXPORT = "Extended_Data_Fig_3c_d.tsv"


def load_sources(directory):
    result = {}
    with (HERE / "sources.tsv").open() as listing:
        for entry in csv.DictReader(listing, delimiter="\t"):
            if directory:
                data = (directory / entry["filename"]).read_bytes()
            else:
                req = urllib.request.Request(entry["url"], headers={"User-Agent": "spreadsheet-limits/1.0"})
                with urllib.request.urlopen(req, timeout=90) as response:
                    data = response.read()
            if hashlib.sha256(data).hexdigest() != entry["sha256"]:
                raise ValueError(f"Source hash changed for {entry['id']}")
            result[entry["id"]] = data
    return result


def worksheet(payload, sheet, header_row=1):
    """Read a named OOXML sheet, treating coordinates as sparse."""
    with zipfile.ZipFile(io.BytesIO(payload)) as book:
        manifest = ET.fromstring(book.read("xl/workbook.xml"))
        entry = next(s for s in manifest.findall(".//{*}sheet") if s.get("name") == sheet)
        relid = entry.get("{http://schemas.openxmlformats.org/officeDocument/2006/relationships}id")
        links = ET.fromstring(book.read("xl/_rels/workbook.xml.rels"))
        target = next(r.get("Target") for r in links if r.get("Id") == relid)
        member = target.lstrip("/") if target.startswith("/") else "xl/" + target
        strings = []
        if "xl/sharedStrings.xml" in book.namelist():
            strings = ["".join(n.text or "" for n in s.findall(".//{*}t"))
                       for s in ET.fromstring(book.read("xl/sharedStrings.xml"))]
        header = {}
        with book.open(member) as stream:
            for _, row in ET.iterparse(stream, events=("end",)):
                if not row.tag.endswith("}row"):
                    continue
                values = {}
                for cell in row.findall("{*}c"):
                    value = cell.findtext("{*}v")
                    if cell.get("t") == "inlineStr":
                        value = "".join(n.text or "" for n in cell.findall(".//{*}t"))
                    if value is not None:
                        col = re.sub(r"\d+$", "", cell.get("r"))
                        values[col] = strings[int(value)] if cell.get("t") == "s" else value
                number = int(row.get("r"))
                if number == header_row:
                    header = values
                elif number > header_row and values:
                    yield {name: values.get(column, "") for column, name in header.items()}
                row.clear()


def variant_key(row, fields):
    patient, chrom, position, ref, alt = (row[name].strip() for name in fields)
    return patient, chrom.lower().removeprefix("chr"), int(position), ref, alt


def edit_key(key):
    """Compare edit coordinates without a shared anchor. No fuzzy or reference search."""
    patient, chrom, position, ref, alt = key
    if ref == "-":  # An unanchored insertion lies after its recorded start base.
        position += 1
        ref = ""
    if alt == "-":
        alt = ""
    while ref and alt and ref[0] == alt[0]:
        ref, alt = ref[1:], alt[1:]
        position += 1
    while ref and alt and ref[-1] == alt[-1]:
        ref, alt = ref[:-1], alt[:-1]
    return patient, chrom, position, ref, alt


def validation_join(sources):
    panel = json.loads(sources["razavi_panel_summary"])["results"]["c_d_rows_by_chromosome"]
    panel_chromosomes = {name.removeprefix("chr") for name in panel}
    original_fields = "patient_id chromosome position reference_allele alternate_allele".split()
    later_fields = ["ID", "Chromosome", "Start position", "Reference", "Alternate"]
    originals = defaultdict(list)
    for row in worksheet(sources["razavi_fig4"], "Fig_4e"):
        key = variant_key(row, original_fields)
        originals[edit_key(key)].append((key, row["bio_source"], row["gene_id"]))
    labels = {"wbc_matched": "WBC", "biopsy_matched": "Tumor", "biopsy_subthreshold": "Tumor"}
    later = list(worksheet(sources["plasmachord_s3"], "S3", header_row=3))
    participants, keys = set(), set()
    origin_counts, matches = Counter(), Counter()
    count = Counter()
    for row in later:
        key = variant_key(row, later_fields)
        normalized = edit_key(key)
        keys.add(normalized)
        participants.add(key[0])
        label = row["Variant Origin (by matched sequencing)"]
        origin_counts[label] += 1
        candidates = originals.get(normalized, [])
        if len(candidates) != 1:
            count["ambiguous" if candidates else "unmatched"] += 1
            continue
        original_key, original_label, gene = candidates[0]
        count["matched"] += 1
        count["origins_agree"] += labels.get(original_label) == label
        count["gene_labels_agree"] += row["Gene"] == gene
        count["outside_panel_chromosomes"] += key[1] not in panel_chromosomes
        if original_key == key and len(key[3]) == len(key[4]) == 1:
            matches["exact_single_base_substitution"] += 1
        elif key[3] == "-":
            matches["normalized_insertion"] += 1
        elif key[4] == "-":
            matches["normalized_deletion"] += 1
        else:
            matches["other"] += 1
    return {"records": len(later), "participants": len(participants), "unique_edit_keys": len(keys),
            "unique_original_matches": count["matched"], "unmatched": count["unmatched"],
            "ambiguous": count["ambiguous"], "matches_by_representation": dict(matches),
            "reference_origins": dict(origin_counts), "reference_origins_agree": count["origins_agree"],
            "gene_labels_agree": count["gene_labels_agree"],
            "matches_outside_four_chromosomes_in_3cd": count["outside_panel_chromosomes"]}


def article_text(data):
    paragraphs = ET.fromstring(data).findall(".//p")
    return " ".join(" ".join("".join(p.itertext()).split()) for p in paragraphs)


def analyze(sources):
    original = article_text(sources["razavi_paper"])
    later = article_text(sources["metach_paper"])
    reported = re.search(r"\(([\d.]+)%,\s*(\d+)/(\d+)\) of the mutations", original)
    patient_rate = re.search(r"([\d.]+)% of cancer patients and [\d.]+% of non-cancer controls", original)
    later_rate = re.search(r"([\d.]+)% of the patients harbored variants", later)
    fig = next(r for r in worksheet(sources["razavi_fig4"], "Fig_4a")
               if (r["cohort"], r["category"]) == ("Cancer", "non_hypermutated"))
    categories = ["biopsy_matched", "biopsy_subthreshold", "wbc_matched", "vuso"]
    tree = json.loads(sources["razavi_tree"])
    if tree["truncated"]:
        raise ValueError("Incomplete GitHub source tree")
    paths = {i["path"].rsplit("/", 1)[-1] for i in tree["tree"]}
    script = sources["razavi_plot"].decode()
    notebook = json.loads(sources["metach_notebook"])
    cells = ["".join(c["source"]) for c in notebook["cells"] if c["cell_type"] == "code"]
    train = next(c for c in cells if "Razavi.CHIP.tsv" in c)
    named = ["Razavi.CHIP.tsv", "41591_2019_652_MOESM8_ESM.xlsx"]
    model = sources["plasmachord_model"].decode()
    methods = article_text(sources["plasmachord_paper"])
    helzer = article_text(sources["helzer_paper"])
    dataset = "EGAD00001005302"
    return {
        "plasmachord_validation": validation_join(sources),
        "plasmachord_provenance": {
            "methods_name_original_study": "EGAS00001003755" in methods,
            "model_code_names_figure_4c": all(s in model for s in ("Razavi Fig 4 source data.xlsx", "Fig_4c")),
            "summary_input_to_model": "allSumStats_EGA.rds" in model,
            "preprocessing_names_annotated_cohort": b"CHIP_EGAcohort_8_20_22.rds" in sources["plasmachord_preprocess"],
            "publisher_and_archived_figure4_bytes_identical": sources["razavi_fig4"] == sources["razavi_fig4_publisher"]},
        "original_panel_code": {"named_input": MODEL, "named_export": EXPORT,
                                "code_names_both": all(n in script for n in (MODEL, EXPORT)),
                                "either_file_in_original_repository": bool(paths & {MODEL, EXPORT})},
        "metach_training": {"named_files": [n for n in named if n in train],
                            "code_mentions_original_panel_files": any(n in c for c in cells for n in (MODEL, EXPORT)),
                            "uses_wbc_and_biopsy_matched_labels": all(n in train for n in
                                                                      ("Razavi_2019_wbc_matched", "Razavi_2019_biopsy_matched"))},
        "separate_citation_of_figure_4": {"razavi_text_matched_mutations": int(reported[2]),
             "razavi_text_total_mutations": int(reported[3]), "razavi_text_mutation_percent": float(reported[1]),
             "figure_4a_matched_mutations": int(fig["wbc_matched"]),
             "figure_4a_sum_of_cfdna_categories": sum(int(fig[c]) for c in categories),
             "razavi_text_percent_of_patients_with_evidence": float(patient_rate[1]),
             "metach_text_percent_described_as_patients": float(later_rate[1])},
        "poon_table_2": {"populated_variant_rows": sum(bool(r["VAF"]) for r in
                                                       worksheet(sources["poon_s2"], "Table 2", header_row=2))},
        "helzer_fragmentomics": {"paper_names_ega_dataset": dataset in helzer,
             "paper_reports_198_samples": "198 samples" in helzer,
             "distinct_entries_in_published_sample_list": len(set(sources["helzer_list"].decode().split())),
             "workflow_reads_alignment_files": b'raw.bam' in sources["helzer_bam_workflow"]}
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--inputs", type=Path, help="Read the filenames in sources.tsv from this local directory")
    parser.add_argument("--check", action="store_true", help="Compare the result with the frozen aggregate.json")
    args = parser.parse_args()
    result = analyze(load_sources(args.inputs))
    if args.check and result != json.loads((HERE / "aggregate.json").read_text()):
        raise SystemExit("Aggregate results differ from aggregate.json")
    print(json.dumps(result, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
