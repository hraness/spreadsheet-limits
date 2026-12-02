"""Distinguish populated CSV records from physical lines in the legacy controls."""
import argparse
from concurrent.futures import ThreadPoolExecutor
import csv
import hashlib
import io
from pathlib import Path
from common import PROV, rows, save
from fetch_evidence import fetch


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("cache",type=Path)
    opt=parser.parse_args()
    targets=[r for r in rows(PROV/"legacy-window.tsv") if r["file"].lower().endswith(".csv")]
    def inspect(row):
        body=fetch(row["url"],opt.cache/"files"/row["pmcid"]/row["file"])
        assert hashlib.sha256(body).hexdigest()==row["sha256"]
        try:
            text=body.decode("utf-8-sig")
            encoding="utf-8-sig"
        except UnicodeDecodeError:
            text=body.decode("latin1")
            encoding="latin1"
        try:
            delimiter=csv.Sniffer().sniff(text[:8192],delimiters=",;\t").delimiter
        except csv.Error:
            delimiter=","
        records=csv.reader(io.StringIO(text,newline=""),delimiter=delimiter)
        last_line=last_record=nonempty=0
        for i,cells in enumerate(records,1):
            if any(value.strip() for value in cells):
                last_line,last_record=records.line_num,i
                nonempty+=1
        return dict(pmcid=row["pmcid"],file=row["file"],delimiter=repr(delimiter),encoding=encoding,
                    physical_lines=row["last_row"],nonempty_records=nonempty,last_content_line=last_line,
                    last_content_record=last_record,sha256=row["sha256"])
    with ThreadPoolExecutor(4) as pool:
        save(PROV/"legacy-text.tsv",pool.map(inspect,targets))


if __name__=="__main__":
    main()

