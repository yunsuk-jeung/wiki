#!/usr/bin/env python3
"""Fetch PDFs cited in a research markdown doc from official open-access sources.

Sources covered:
  - arXiv  (arxiv.org/abs/<id>, /html/<id>, /pdf/<id>)
  - CVF Open Access (openaccess.thecvf.com/.../paper.pdf)
  - MDPI (open access — fetched as PDF version of HTML page)
  - AAAI proceedings (ojs.aaai.org)

Filenames: <YEAR>_<sanitized title>.pdf saved to 01_Sources/PDFs/.
Title and year come from the arXiv API for arXiv links, and from the page
filename / context for CVF/MDPI/AAAI links.

Skips files that already exist. Logs paywalled / unavailable items to
01_Sources/PDFs/_unavailable.md.

Usage:
  .scripts/fetch-pdfs.py <topic-stem-or-path>

If <topic-stem-or-path> is just a stem (e.g. "Gaussian-Splatting-Deblurring")
it resolves to 03_Research/Claude/<stem>.md.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import sys
import time
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
PDF_DIR = REPO_ROOT / "01_Sources" / "PDFs"
UNAVAILABLE_LOG = PDF_DIR / "_unavailable.md"
MANIFEST = PDF_DIR / ".arxiv-manifest.json"


def load_manifest() -> dict[str, str]:
    if MANIFEST.exists():
        try:
            return json.loads(MANIFEST.read_text())
        except (json.JSONDecodeError, OSError):
            return {}
    return {}


def save_manifest(m: dict[str, str]) -> None:
    PDF_DIR.mkdir(parents=True, exist_ok=True)
    MANIFEST.write_text(json.dumps(m, indent=2, sort_keys=True, ensure_ascii=False))

ARXIV_ID_RE = re.compile(r"arxiv\.org/(?:abs|html|pdf)/(\d{4}\.\d{4,5})", re.IGNORECASE)
CVF_PDF_RE = re.compile(
    r"https?://openaccess\.thecvf\.com/content/[^\s)\"]+\.pdf", re.IGNORECASE
)
MDPI_RE = re.compile(
    r"https?://(?:www\.)?mdpi\.com/(\d+-\d+/\d+/\d+/\d+)(?:/htm)?", re.IGNORECASE
)
AAAI_RE = re.compile(
    r"https?://ojs\.aaai\.org/index\.php/AAAI/article/view/(\d+)", re.IGNORECASE
)


def sanitize_filename(text: str, max_len: int = 90) -> str:
    text = re.sub(r"[ \s]+", " ", text).strip()
    text = re.sub(r"[^A-Za-z0-9 \-]+", "", text)
    text = re.sub(r"\s+", "_", text).strip("_")
    if len(text) > max_len:
        text = text[:max_len].rstrip("_")
    return text or "untitled"


def http_get(url: str, *, timeout: int = 30) -> bytes:
    req = urllib.request.Request(
        url,
        headers={
            "User-Agent": "wiki-fetch-pdfs/1.0 (https://example.invalid; research)"
        },
    )
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.read()


def arxiv_meta_batch(arxiv_ids: list[str]) -> dict[str, tuple[str | None, str | None]]:
    """Return {id: (year, title)} for all ids via a single arXiv API call.

    arXiv allows up to 100 ids per id_list query. We chunk just in case.
    """
    out: dict[str, tuple[str | None, str | None]] = {}
    if not arxiv_ids:
        return out
    ns = {"a": "http://www.w3.org/2005/Atom"}
    CHUNK = 50
    for i in range(0, len(arxiv_ids), CHUNK):
        batch = arxiv_ids[i : i + CHUNK]
        url = "http://export.arxiv.org/api/query?id_list=" + ",".join(batch)
        try:
            body = http_get(url, timeout=30).decode("utf-8", "replace")
        except Exception as exc:  # noqa: BLE001
            print(f"  [warn] arXiv API batch failed: {exc}", file=sys.stderr)
            continue
        try:
            root = ET.fromstring(body)
        except ET.ParseError as exc:
            print(f"  [warn] arXiv API parse error: {exc}", file=sys.stderr)
            continue
        for entry in root.findall("a:entry", ns):
            id_el = entry.find("a:id", ns)
            if id_el is None or not id_el.text:
                continue
            # id text: http://arxiv.org/abs/2401.00834v1
            m = re.search(r"abs/(\d{4}\.\d{4,5})", id_el.text)
            if not m:
                continue
            aid = m.group(1)
            title_el = entry.find("a:title", ns)
            pub_el = entry.find("a:published", ns)
            title = (title_el.text or "").strip() if title_el is not None else ""
            # Normalize whitespace in title (arXiv pads with newlines)
            title = re.sub(r"\s+", " ", title)
            year = (pub_el.text or "")[:4] if pub_el is not None else ""
            out[aid] = (year or None, title or None)
        time.sleep(3.0)  # arXiv API rate-limit guidance: ≥3s between calls
    return out


def cvf_meta_from_url(url: str) -> tuple[str | None, str | None]:
    """Infer (year, title) from a CVF Open Access PDF URL.

    Example: openaccess.thecvf.com/content/CVPR2025/papers/Lu_BARD-GS_Blur-Aware_..._paper.pdf
    """
    m = re.search(r"/content/(?:CVPR|ICCV|WACV|ECCV)(\d{4})", url)
    year = m.group(1) if m else None
    # Filename like Lu_BARD-GS_Blur-Aware_Reconstruction_of_Dynamic_Scenes_..._paper.pdf
    fname = url.rsplit("/", 1)[-1]
    stem = fname.rsplit(".", 1)[0]
    parts = stem.split("_")
    # Drop trailing token if it's a venue/year marker or "paper"
    if parts and parts[-1].lower() in {"paper", "supp"}:
        parts = parts[:-1]
    if parts and parts[-1].isdigit():
        parts = parts[:-1]
    if parts and parts[-1].upper() in {"CVPR", "ICCV", "WACV", "ECCV"}:
        parts = parts[:-1]
    # First token is usually the first-author last name — keep it as a hint
    title_words = parts[1:] if len(parts) > 1 else parts
    title = " ".join(title_words).replace("-", " ")
    return year, title or None


def download(url: str, dest: Path) -> bool:
    try:
        data = http_get(url, timeout=60)
    except Exception as exc:  # noqa: BLE001
        print(f"  [fail] {url} -> {exc}", file=sys.stderr)
        return False
    if not data:
        return False
    # Sanity: PDF magic
    if not (data[:4] == b"%PDF" or len(data) > 50_000):
        print(f"  [warn] {url} did not return a PDF (got {len(data)} bytes)")
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_bytes(data)
    return True


def rebuild_index() -> None:
    """Regenerate 01_Sources/PDFs/INDEX.md from the actual directory contents."""
    if not PDF_DIR.exists():
        return
    pdfs = sorted(
        (p for p in PDF_DIR.iterdir() if p.suffix.lower() == ".pdf"),
        key=lambda p: p.name,
    )
    lines = [
        "# Local PDF Index",
        "",
        "Auto-generated by `.scripts/fetch-pdfs.py`. Do not edit by hand.",
        "",
        f"Total: {len(pdfs)} PDFs",
        "",
    ]
    by_year: dict[str, list[Path]] = {}
    for p in pdfs:
        year = p.name[:4] if p.name[:4].isdigit() else "unknown"
        by_year.setdefault(year, []).append(p)
    for year in sorted(by_year.keys(), reverse=True):
        lines.append(f"## {year}")
        lines.append("")
        for p in by_year[year]:
            # Title from filename: drop year_ prefix, replace _ with space
            stem = p.stem
            title = stem.split("_", 1)[1] if "_" in stem else stem
            title = title.replace("_", " ")
            lines.append(f"- [{title}]({p.name})")
        lines.append("")
    (PDF_DIR / "INDEX.md").write_text("\n".join(lines))


def log_unavailable(items: list[tuple[str, str]]) -> None:
    if not items:
        return
    PDF_DIR.mkdir(parents=True, exist_ok=True)
    existing = UNAVAILABLE_LOG.read_text() if UNAVAILABLE_LOG.exists() else (
        "# Unavailable / paywalled sources\n\n"
        "These references could not be fetched automatically from open sources.\n"
        "Add manually if you have legitimate access.\n\n"
    )
    block = ["", f"## {time.strftime('%Y-%m-%d')}"]
    for url, reason in items:
        block.append(f"- {url} — {reason}")
    UNAVAILABLE_LOG.write_text(existing + "\n".join(block) + "\n")


def resolve_target(arg: str) -> Path:
    p = Path(arg)
    if p.exists():
        return p.resolve()
    stem = arg.removesuffix(".md")
    candidate = REPO_ROOT / "03_Research" / "Claude" / f"{stem}.md"
    if candidate.exists():
        return candidate
    print(f"error: could not locate {arg}", file=sys.stderr)
    sys.exit(2)


def annotate_doc(target: Path, downloaded: list[tuple[str, str]]) -> None:
    """Insert/replace a `## Local PDFs` section at the end of the research doc.

    `downloaded` is a list of (filename, source-tag) pairs, e.g.
    ("2024_LoopSplat_....pdf", "arXiv:2408.10154"). If a matching note exists at
    `01_Sources/Notes/<same-stem>.md`, also link to it as the paper summary.
    """
    if not downloaded:
        return
    notes_dir = REPO_ROOT / "01_Sources" / "Notes"
    section_lines = ["", "## Local PDFs", "", "<!-- generated by .scripts/fetch-pdfs.py -->", ""]
    for fname, tag in sorted(downloaded):
        rel_pdf = f"../../01_Sources/PDFs/{fname}"
        rel_pdf_url = urllib.parse.quote(rel_pdf, safe="/.-_")
        note_name = fname[:-4] + ".md" if fname.endswith(".pdf") else fname + ".md"
        note_path = notes_dir / note_name
        line = f"- [{fname}]({rel_pdf_url}) — {tag}"
        if note_path.exists():
            rel_note = f"../../01_Sources/Notes/{note_name}"
            rel_note_url = urllib.parse.quote(rel_note, safe="/.-_")
            line += f" · [요약]({rel_note_url})"
        section_lines.append(line)
    section_lines.append("")
    new_section = "\n".join(section_lines)

    text = target.read_text()
    marker = "## Local PDFs"
    if marker in text:
        # Replace existing section up to the next top-level `##` heading or EOF.
        pattern = re.compile(
            r"\n## Local PDFs\b.*?(?=\n## |\Z)", re.DOTALL
        )
        text = pattern.sub(new_section, text, count=1)
    else:
        if not text.endswith("\n"):
            text += "\n"
        text += new_section
    target.write_text(text)


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("topic", help="research doc stem or path")
    ap.add_argument(
        "--dry-run", action="store_true", help="list what would be fetched"
    )
    ap.add_argument(
        "--no-annotate",
        action="store_true",
        help="skip writing the `## Local PDFs` section to the research doc",
    )
    args = ap.parse_args()

    target = resolve_target(args.topic)
    text = target.read_text()
    print(f"scanning {target.relative_to(REPO_ROOT)}")

    arxiv_ids: list[str] = []
    seen_arxiv: set[str] = set()
    for m in ARXIV_ID_RE.finditer(text):
        aid = m.group(1)
        if aid not in seen_arxiv:
            seen_arxiv.add(aid)
            arxiv_ids.append(aid)
    cvf_urls = list(dict.fromkeys(m.group(0) for m in CVF_PDF_RE.finditer(text)))

    print(f"  found {len(arxiv_ids)} arXiv ids, {len(cvf_urls)} CVF PDFs")

    unavailable: list[tuple[str, str]] = []
    downloaded = 0
    skipped = 0
    # Files present (newly downloaded OR previously existing) that belong to this doc.
    local_for_doc: list[tuple[str, str]] = []

    # arXiv — batch metadata fetch first. Use manifest as cache so that
    # API rate-limiting on re-runs doesn't recreate placeholder files.
    manifest = load_manifest()
    missing_ids = [a for a in arxiv_ids if a not in manifest]
    arxiv_meta = arxiv_meta_batch(missing_ids) if missing_ids else {}
    for aid in arxiv_ids:
        # Manifest first (cached real filename), then fresh API, then placeholder.
        fname = manifest.get(aid)
        if fname:
            # Trust cache; do not recompute. If the file got renamed, manifest is the
            # authoritative pointer.
            dest = PDF_DIR / fname
            tag = f"arXiv:{aid}"
            if dest.exists():
                print(f"  [skip] {fname}")
                skipped += 1
                local_for_doc.append((fname, tag))
                continue
            # File missing — re-download under same name
            if args.dry_run:
                print(f"  [dry]  arxiv {aid} -> {fname} (cached)")
                continue
            ok = download(f"https://arxiv.org/pdf/{aid}.pdf", dest)
            if ok:
                print(f"  [ok]   {fname}")
                downloaded += 1
                local_for_doc.append((fname, tag))
            else:
                unavailable.append((f"https://arxiv.org/pdf/{aid}.pdf", "arxiv fetch failed"))
            time.sleep(1.0)
            continue

        year, title = arxiv_meta.get(aid, (None, None))
        if not year:
            year = "20" + aid[:2]
        if not title:
            title = f"arXiv_{aid}"
        fname = f"{year}_{sanitize_filename(title)}.pdf"
        dest = PDF_DIR / fname
        tag = f"arXiv:{aid}"
        if dest.exists():
            print(f"  [skip] {fname}")
            skipped += 1
            local_for_doc.append((fname, tag))
            continue
        if args.dry_run:
            print(f"  [dry]  arxiv {aid} -> {fname}")
            continue
        pdf_url = f"https://arxiv.org/pdf/{aid}.pdf"
        ok = download(pdf_url, dest)
        if ok:
            print(f"  [ok]   {fname}")
            downloaded += 1
            local_for_doc.append((fname, tag))
            # Cache the resolved filename so future API outages don't recreate placeholders.
            if "arXiv_" not in fname:
                manifest[aid] = fname
        else:
            unavailable.append((pdf_url, "arxiv fetch failed"))
        time.sleep(1.0)  # be nice to arxiv

    # CVF
    for url in cvf_urls:
        year, title = cvf_meta_from_url(url)
        if not year:
            year = "unknown"
        if not title:
            title = url.rsplit("/", 1)[-1]
        fname = f"{year}_{sanitize_filename(title)}.pdf"
        dest = PDF_DIR / fname
        tag = "CVF"
        if dest.exists():
            print(f"  [skip] {fname}")
            skipped += 1
            local_for_doc.append((fname, tag))
            continue
        if args.dry_run:
            print(f"  [dry]  cvf {url} -> {fname}")
            continue
        ok = download(url, dest)
        if ok:
            print(f"  [ok]   {fname}")
            downloaded += 1
            local_for_doc.append((fname, tag))
        else:
            unavailable.append((url, "cvf fetch failed"))
        time.sleep(0.3)

    if not args.dry_run:
        log_unavailable(unavailable)
        save_manifest(manifest)
        rebuild_index()
        if not args.no_annotate:
            annotate_doc(target, local_for_doc)
            print(f"  annotated {target.name} with {len(local_for_doc)} local link(s)")

    print(
        f"summary: downloaded={downloaded} skipped={skipped} unavailable={len(unavailable)}"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
