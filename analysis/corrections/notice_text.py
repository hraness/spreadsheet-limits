"""Locate the published correction body across the publisher sites in the search."""

import gzip
import hashlib
import json
import re

from lxml import html

# Publisher markup for the article body. Exclude bibliographies, licensing text,
# author details, and navigation surrounding the notice.
BODY = (
    "//*[@id='artText']//*[contains(concat(' ',normalize-space(@class),' '),' body-section ')]//p",
    "//*[@id='article-level-0-body' or @id='article-body' or @id='articleBody']//p",
    "//*[contains(concat(' ',normalize-space(@class),' '),' c-article-section__content ')"
    " and (not(@id) or starts-with(@id,'Sec') or starts-with(@id,'Abs'))]//p"
    "[not(ancestor::figure) and not(ancestor::table) and not(ancestor::li)]",
    "//*[contains(concat(' ',normalize-space(@class),' '),' JournalFullText ') or "
    "contains(concat(' ',normalize-space(@class),' '),' article-section__content ') or "
    "contains(concat(' ',normalize-space(@class),' '),' ArticleContent ') or "
    "contains(concat(' ',normalize-space(@class),' '),' article__body ') or "
    "contains(concat(' ',normalize-space(@class),' '),' article-body ')]//p",
)
METADATA = re.compile(
    r"^(?:citation\s*:|copyright\s*:|open access\b|the original article was published on\b|"
    r"(?:correction|corrigendum|erratum|addendum)\s+(?:to|of)\s*:|"
    r"this (?:is an open access article|article is (?:licensed|distributed))|"
    r"the online version of the original article can be found|"
    r"the original article (?:has been|was) (?:updated|corrected)[.\s]*$)",
    re.I,
)


def publisher_text(cache, doi, url, get):
    store = cache / "publisher-html"
    store.mkdir(exist_ok=True)
    token = hashlib.sha256(doi.encode()).hexdigest()[:20]
    file = store / (token + ".json.gz")
    if file.exists():
        saved = json.loads(gzip.decompress(file.read_bytes()))
    else:
        data, final = get(url)
        saved = dict(
            url=final, body=data.hex(), sha256=hashlib.sha256(data).hexdigest()
        )
        file.write_bytes(gzip.compress(json.dumps(saved).encode(), mtime=0))
    blank = dict(
        origin="publisher page without notice body",
        url=url,
        sha=saved.get("sha256", ""),
        article_type="",
        paragraphs=[],
    )
    if "body" not in saved:
        return blank
    raw = bytes.fromhex(saved["body"])
    if hashlib.sha256(raw).hexdigest() != saved["sha256"]:
        raise ValueError("Publisher page differs from its receipt")
    if b"<html" not in raw[:65536].lower():
        return blank
    document = html.fromstring(raw.decode("utf-8", errors="replace"))
    for selector in BODY:
        nodes = document.xpath(selector)
        if not nodes:
            continue
        paragraphs = list(
            dict.fromkeys(" ".join(node.text_content().split()) for node in nodes)
        )
        text = [p for p in paragraphs if len(p) >= 15 and not METADATA.search(p)]
        if text:
            return dict(
                origin="publisher body",
                url=saved["url"],
                sha=saved["sha256"],
                article_type="",
                paragraphs=text,
            )
    return blank
