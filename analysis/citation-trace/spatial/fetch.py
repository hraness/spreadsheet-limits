"""Recover verified published artifacts for the mouse HDST downstream checks.

Usage: python fetch.py INPUT_DIRECTORY
The public manifest contains SHA-256 digests and pinned archival members.
"""
import argparse
from hashlib import sha256
import io
import json
from pathlib import Path
import struct
import time
from urllib.request import Request, urlopen
import zipfile
import zlib


def request(url, start=None, end=None):
    headers = {"User-Agent": "HDST scholarly provenance audit"}
    if start is not None:
        headers["Range"] = f"bytes={start}-{end}"
        url += ("&" if "?" in url else "?") + f"audit_start={start}"
    for attempt in range(3):
        try:
            with urlopen(Request(url, headers=headers), timeout=90) as response:
                if start is not None:
                    span = response.headers.get("Content-Range", "")
                    if response.status != 206 or not span.startswith(f"bytes {start}-"):
                        raise OSError("Archive server did not return the requested byte range")
                return response.read()
        except OSError:
            if attempt == 2:
                raise
            time.sleep(2 ** attempt)


def archive_member(record, archives):
    url, total, member = record["url"], record["archive_bytes"], record["member"]
    if total < 2_000_000:
        if url not in archives:
            archives[url] = request(url)
        with zipfile.ZipFile(io.BytesIO(archives[url])) as archive:
            return archive.read(member)
    if url not in archives:
        archives[url] = request(url, total - 65536, total - 1)
    tail = archives[url]
    with zipfile.ZipFile(io.BytesIO(tail)) as archive:
        entry = archive.getinfo(member)
    start = total - len(tail) + entry.header_offset
    segment = request(url, start, min(total - 1, start + entry.compress_size + 599))
    if segment[:4] != b"PK\x03\x04":
        raise ValueError("Invalid entry header")
    name_size, extra_size = struct.unpack_from("<HH", segment, 26)
    offset = 30 + name_size + extra_size
    compressed = segment[offset:offset + entry.compress_size]
    if entry.compress_type == zipfile.ZIP_DEFLATED:
        raw = zlib.decompress(compressed, -15)
    elif entry.compress_type == zipfile.ZIP_STORED:
        raw = compressed
    else:
        raise ValueError("Unexpected ZIP compression method")
    if zlib.crc32(raw) != entry.CRC:
        raise ValueError("Archive member CRC mismatch")
    return raw


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path)
    args = parser.parse_args()
    args.directory.mkdir(parents=True, exist_ok=True)
    manifest = json.loads(Path(__file__).with_name("sources.json").read_text())
    archives = {}
    for record in manifest["artifacts"]:
        destination = args.directory / record["name"]
        if destination.is_file() and sha256(destination.read_bytes()).hexdigest() == record["sha256"]:
            continue
        data = archive_member(record, archives) if "member" in record else request(record["url"])
        if sha256(data).hexdigest() != record["sha256"]:
            raise ValueError(f"Digest mismatch for {destination.name}")
        destination.write_bytes(data)


if __name__ == "__main__":
    main()
