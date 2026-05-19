#!/usr/bin/env python3
"""Inventory a case folder and print readable source text as Markdown.

The script writes nothing to disk. It is meant to help the skill quickly see
what files exist in a user-provided folder and extract lightweight text from
common formats without storing private case data inside the skill.
"""

from __future__ import annotations

import argparse
import csv
import html
import json
import sys
import zipfile
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
from xml.etree import ElementTree


TEXT_EXTENSIONS = {".md", ".txt", ".csv", ".tsv", ".json"}
SKIP_DIRS = {"node_modules", ".git", "__pycache__", "$recycle.bin"}
WORD_NS = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"


@dataclass
class FileResult:
    path: Path
    rel_path: str
    suffix: str
    size: int
    modified: str
    status: str
    text: str = ""


def decode_bytes(raw: bytes) -> str:
    for encoding in ("utf-8-sig", "utf-8", "utf-16", "cp950", "big5"):
        try:
            return raw.decode(encoding)
        except UnicodeDecodeError:
            continue
    return raw.decode("utf-8", errors="replace")


def read_plain_text(path: Path) -> str:
    text = decode_bytes(path.read_bytes())
    if path.suffix.lower() == ".json":
        try:
            return json.dumps(json.loads(text), ensure_ascii=False, indent=2)
        except json.JSONDecodeError:
            return text
    if path.suffix.lower() in {".csv", ".tsv"}:
        delimiter = "\t" if path.suffix.lower() == ".tsv" else ","
        rows = list(csv.reader(text.splitlines(), delimiter=delimiter))
        return "\n".join(" | ".join(cell.strip() for cell in row) for row in rows)
    return text


def read_docx(path: Path) -> str:
    paragraphs: list[str] = []
    try:
        with zipfile.ZipFile(path) as archive:
            document_names = [
                name
                for name in archive.namelist()
                if name == "word/document.xml"
                or name.startswith("word/header")
                or name.startswith("word/footer")
            ]
            for name in document_names:
                root = ElementTree.fromstring(archive.read(name))
                for para in root.iter(f"{WORD_NS}p"):
                    parts = [node.text or "" for node in para.iter(f"{WORD_NS}t")]
                    line = html.unescape("".join(parts)).strip()
                    if line:
                        paragraphs.append(line)
    except Exception as exc:  # noqa: BLE001 - report extraction failure to the agent.
        raise RuntimeError(f"docx extraction failed: {exc}") from exc
    return "\n".join(paragraphs)


def iter_files(folder: Path) -> list[Path]:
    results: list[Path] = []
    for path in folder.rglob("*"):
        if path.is_dir():
            continue
        lowered_parts = {part.lower() for part in path.parts}
        if lowered_parts & SKIP_DIRS:
            continue
        if path.name.startswith("~$"):
            continue
        results.append(path)
    return sorted(results, key=lambda item: str(item).lower())


def collect(folder: Path, max_file_chars: int, max_total_chars: int) -> list[FileResult]:
    collected: list[FileResult] = []
    total_chars = 0
    for path in iter_files(folder):
        suffix = path.suffix.lower()
        stat = path.stat()
        modified = datetime.fromtimestamp(stat.st_mtime).strftime("%Y-%m-%d %H:%M")
        rel_path = str(path.relative_to(folder))
        status = "listed"
        text = ""

        if suffix in TEXT_EXTENSIONS or path.name.lower().endswith(".pdf.txt"):
            try:
                text = read_plain_text(path)
                status = "text extracted"
            except Exception as exc:  # noqa: BLE001
                status = f"read failed: {exc}"
        elif suffix == ".docx":
            try:
                text = read_docx(path)
                status = "docx text extracted"
            except Exception as exc:  # noqa: BLE001
                status = str(exc)
        elif suffix == ".pdf":
            status = "pdf listed only; use an extracted .pdf.txt or PDF/OCR tool if needed"
        else:
            status = "unsupported extension listed only"

        if text:
            remaining = max(0, max_total_chars - total_chars)
            text = text[: min(max_file_chars, remaining)]
            total_chars += len(text)
            if total_chars >= max_total_chars:
                status += "; total text limit reached"

        collected.append(
            FileResult(
                path=path,
                rel_path=rel_path,
                suffix=suffix,
                size=stat.st_size,
                modified=modified,
                status=status,
                text=text,
            )
        )
    return collected


def print_markdown(folder: Path, results: list[FileResult]) -> None:
    print(f"# Case Source Inventory\n")
    print(f"- Source folder: `{folder}`")
    print(f"- Files found: {len(results)}\n")
    print("## Files\n")
    for item in results:
        print(
            f"- `{item.rel_path}` ({item.suffix or 'no extension'}, "
            f"{item.size} bytes, modified {item.modified}) - {item.status}"
        )

    print("\n## Extracted Text\n")
    any_text = False
    for item in results:
        if not item.text.strip():
            continue
        any_text = True
        print(f"### {item.rel_path}\n")
        print("```text")
        print(item.text.strip())
        print("```\n")
    if not any_text:
        print("_No readable text was extracted from supported files._")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", help="Case source folder to inspect")
    parser.add_argument("--max-file-chars", type=int, default=6000)
    parser.add_argument("--max-total-chars", type=int, default=50000)
    args = parser.parse_args()

    folder = Path(args.folder).expanduser().resolve()
    if not folder.exists() or not folder.is_dir():
        print(f"[ERROR] Folder not found: {folder}", file=sys.stderr)
        return 2

    results = collect(folder, args.max_file_chars, args.max_total_chars)
    print_markdown(folder, results)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
