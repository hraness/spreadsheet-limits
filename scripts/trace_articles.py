"""Find scholarly locators for boundary files in versioned JATS; emit short public metadata."""
import argparse
from pathlib import Path
import re
import xml.etree.ElementTree as ET
from urllib.parse import unquote, urlsplit
from common import boundary_sheets, decisions, LOSS, PROV, save

HREF = "{http://www.w3.org/1999/xlink}href"


def words(node):
    return " ".join("".join(node.itertext()).split()) if node is not None else ""


def ordered(values):
    return list(dict.fromkeys(x for x in values if x))


def inspect(path, filenames):
    root = ET.parse(path).getroot()
    parent = {child: el for el in root.iter() for child in el}
    def ancestry(el):
        while el is not None:
            yield el
            el = parent.get(el)

    ids, notes, sections = [], [], []
    for el in root.iter():
        target = unquote(urlsplit(el.get(HREF, "")).path.split("/")[-1])
        if target not in filenames:
            continue
        containers = [e for e in ancestry(el) if e.tag in {"supplementary-material","media","fig","table-wrap","app"}]
        for node in containers:
            if node.get("id"):
                ids.append(node.get("id"))
            s = words(node.find("caption"))
            if s:
                notes.append(target + " " + s[:500])
    for ref in root.findall(".//body//xref"):
        if set(ref.get("rid","").split()).intersection(ids):
            paragraph = next((e for e in ancestry(ref) if e.tag=="p"),None)
            sec = next((e for e in ancestry(ref) if e.tag=="sec" and e.get("id")),None)
            if sec is not None:
                sections.append(sec.get("id"))
            if paragraph is not None:
                notes.append(words(paragraph)[:600])
    accessions, code, data = [], [], []
    for e in (el for el in root.iter() if el.tag in {"sec","notes","fn","custom-meta","data-availability"}):
        title = words(e.find("title"))
        descriptor=" ".join([title,e.get("sec-type",""),e.get("notes-type",""),e.get("fn-type",""),e.tag])
        if re.search(r"(data|code|software|resource).{0,25}(availab|accessib)|availab.{0,25}(data|code)",descriptor,re.I):
            if e.get("id"):
                data.append(e.get("id"))
            for p in e.iter("p"):
                notes.append("Availability: " + words(p)[:600])
                accessions.extend(re.findall(r"\b(?:GSE\d+|PRJ(?:NA|EB|DB)\d+|PXD\d+|E-MTAB-\d+|SRP\d+|EGAS\d+)\b",words(p),re.I))
                for link in p.iter("ext-link"):
                    url=link.get(HREF,"").strip().rstrip(".,;")
                    if re.match(r"https?://(?:www\.)?(?:github\.com|gitlab\.com|bitbucket\.org)/[^/ ]+/[^/ ]+",url,re.I):
                        code.append(url)
                code.extend(re.findall(r"https?://(?:www\.)?(?:github\.com|gitlab\.com|bitbucket\.org)/[\w.-]+/[\w.-]+",words(p)))
    for e in root.findall(".//body//ext-link") + root.findall(".//back/sec//ext-link"):
        url=e.get(HREF,"").strip().rstrip(".,;")
        if re.match(r"https?://(?:www\.)?(?:github\.com|gitlab\.com|bitbucket\.org)/[^/ ]+/[^/ ]+",url,re.I):
            code.append(url)
    return ordered(ids), ordered(sections), ordered(data), ordered(accessions), ordered(code), ordered(notes)


def main():
    ps=argparse.ArgumentParser(description=__doc__)
    ps.add_argument("cache", type=Path)
    args=ps.parse_args()
    sheets=boundary_sheets()
    cases={p for p,check in decisions()}
    public, private=[], []
    for p in sorted(cases):
        files={f for a,k,f,_ in sheets if a==p}
        source=args.cache/"xml"/(p+".xml")
        ids,sections,data,accessions,code,notes=inspect(source,files) if source.exists() else ([],[],[],[],[],[])
        public.append(dict(pmcid=p,xml_found=source.exists(),file_anchors=" | ".join(ids),citing_section_anchors=" | ".join(sections),
             availability_anchors=" | ".join(data),availability_accessions=" | ".join(accessions),body_code_links=" | ".join(code)))
        private.append(p+"\n"+"\n".join(notes)+"\n")
    save(PROV/"article-traces.tsv",public)
    (args.cache/"trace-context.txt").write_text("\n".join(private))


if __name__=="__main__":
    main()
