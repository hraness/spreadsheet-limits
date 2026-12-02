"""Download verified cluster and annotation controls into a local working directory.

Copies the one requested SQLite member of each verified Bioconductor archive.
Pass the expression matrix separately as documented in the README.
"""

import argparse
import csv
import hashlib
from pathlib import Path
import shutil
import subprocess
import tarfile


def fetch(url, dest, expected):
    if not dest.exists():
        subprocess.run(
            [
                "curl",
                "--fail",
                "--location",
                "--silent",
                "--show-error",
                "--retry",
                "3",
                "--output",
                str(dest),
                url,
            ],
            check=True,
        )
    with dest.open("rb") as f:
        if hashlib.file_digest(f, "sha256").hexdigest() != expected:
            raise ValueError(f"Source digest mismatch for {dest}")


def main(out):
    out.mkdir(parents=True, exist_ok=True)
    here = Path(__file__).resolve().parent
    with (here / "sources.tsv").open() as stream:
        for row in csv.DictReader(stream, delimiter="\t"):
            if row["local_name"] in ("S7.csv", "S8.csv"):
                fetch(row["url"], out / row["local_name"], row["sha256"])
    with (here / "annotation-sources.tsv").open() as stream:
        for row in csv.DictReader(stream, delimiter="\t"):
            label = row["label"]
            if row["archive_member"]:
                archive = out / row["download_name"]
                fetch(row["source_url"], archive, row["download_sha256"])
                dest = out / ("DB" + label + ".sqlite")
                with tarfile.open(archive, "r:gz") as tar, dest.open("wb") as f:
                    with tar.extractfile(row["archive_member"]) as src:
                        shutil.copyfileobj(src, f)
                with dest.open("rb") as f:
                    assert (
                        hashlib.file_digest(f, "sha256").hexdigest()
                        == row["extracted_sqlite_sha256"]
                    )
            elif label in ("TCGA S3", "TCGA S4"):
                fetch(
                    row["source_url"],
                    out / (label.replace(" ", "-") + ".xls"),
                    row["download_sha256"],
                )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("destination", type=Path)
    main(parser.parse_args().destination)
