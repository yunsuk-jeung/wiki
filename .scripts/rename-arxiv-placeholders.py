#!/usr/bin/env python3
"""Rename placeholder PDFs (YYYY_arXivNNNNNNNNN.pdf) to use the real arXiv title.

These placeholders appear when the arXiv API call in fetch-pdfs.py timed out
for an individual entry within a batch. Run this after fetch-pdfs.py if you
see placeholders in 01_Sources/PDFs/.
"""

from __future__ import annotations

import re
import sys
import time
import urllib.request
import xml.etree.ElementTree as ET
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
PDF_DIR = REPO_ROOT / "01_Sources" / "PDFs"

PLACEHOLDER_RE = re.compile(r"^(\d{4})_arXiv(\d{9,10})\.pdf$")


def sanitize_filename(text: str, max_len: int = 90) -> str:
    text = re.sub(r"\s+", " ", text).strip()
    text = re.sub(r"[^A-Za-z0-9 \-]+", "", text)
    text = re.sub(r"\s+", "_", text).strip("_")
    if len(text) > max_len:
        text = text[:max_len].rstrip("_")
    return text or "untitled"


def to_arxiv_id(digits: str) -> str:
    return f"{digits[:4]}.{digits[4:]}"


def fetch_meta(arxiv_id: str) -> tuple[str | None, str | None]:
    url = "http://export.arxiv.org/api/query?id_list=" + arxiv_id
    req = urllib.request.Request(
        url, headers={"User-Agent": "wiki-rename/1.0"}
    )
    with urllib.request.urlopen(req, timeout=30) as r:
        body = r.read().decode("utf-8", "replace")
    root = ET.fromstring(body)
    ns = {"a": "http://www.w3.org/2005/Atom"}
    entry = root.find("a:entry", ns)
    if entry is None:
        return None, None
    title_el = entry.find("a:title", ns)
    pub_el = entry.find("a:published", ns)
    title = (title_el.text or "").strip() if title_el is not None else ""
    title = re.sub(r"\s+", " ", title)
    year = (pub_el.text or "")[:4] if pub_el is not None else ""
    return (year or None), (title or None)


def main() -> int:
    if not PDF_DIR.exists():
        print(f"no PDF dir at {PDF_DIR}", file=sys.stderr)
        return 1
    placeholders = sorted(
        p for p in PDF_DIR.iterdir() if PLACEHOLDER_RE.match(p.name)
    )
    if not placeholders:
        print("no placeholders to rename")
        return 0
    print(f"found {len(placeholders)} placeholders")
    for p in placeholders:
        m = PLACEHOLDER_RE.match(p.name)
        assert m
        digits = m.group(2)
        aid = to_arxiv_id(digits)
        try:
            year, title = fetch_meta(aid)
        except Exception as exc:  # noqa: BLE001
            print(f"  [fail] {aid}: {exc}", file=sys.stderr)
            time.sleep(3.0)
            continue
        if not title:
            print(f"  [skip] {aid}: no title from API")
            time.sleep(3.0)
            continue
        if not year:
            year = m.group(1)
        new_name = f"{year}_{sanitize_filename(title)}.pdf"
        new_path = p.with_name(new_name)
        if new_path.exists():
            print(f"  [skip] {p.name}: target {new_name} exists")
        else:
            p.rename(new_path)
            print(f"  [ok]   {p.name} -> {new_name}")
        time.sleep(3.0)
    return 0


if __name__ == "__main__":
    sys.exit(main())
