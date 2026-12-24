#!/usr/bin/env python3
"""Quotation gate: verify every line-anchored quote in docs/audit/*.md byte-exact.

Layer 5 of the audit verification chain (docs/approach/audit-doctrine.md).
Parses each "> N: text" quote (and bare long quotes) in the audit findings
and checks line number and text against the original published package bytes.

Usage: python3 scripts/check_quotations.py [docs/audit] [archive.zip or directory]
Exit 0 iff all quotes verify.
"""
import re
import sys
from pathlib import Path
from zipfile import ZipFile

HERE = Path(__file__).resolve().parent
AUDIT_DIR = Path(sys.argv[1]) if len(sys.argv) > 1 else HERE.parent / "docs" / "audit"
PACKAGE = Path(sys.argv[2]) if len(sys.argv) > 2 else HERE.parent / "MillenniumLean_ClayProof_20260901.zip"


def read_sources(package: Path) -> dict[str, str]:
    """Package source texts keyed by file name."""
    if package.is_dir():
        return {
            path.name: path.read_text(encoding="utf-8")
            for path in sorted(package.iterdir())
            if path.is_file()
        }
    with ZipFile(package) as archive:
        return {
            Path(member.filename).name: archive.read(member).decode("utf-8")
            for member in archive.infolist()
            if not member.is_dir()
        }


FILE_TOKEN = re.compile(r"[A-Za-z0-9_][A-Za-z0-9_.\-]*")


def _source_on_line(line: str, source_names: set[str]) -> str | None:
    for match in FILE_TOKEN.finditer(line):
        if match.group(0) in source_names:
            return match.group(0)
    return None


def attributed_source(
    lines: list[str], start: int, end: int, source_names: set[str]
) -> str | None:
    """Source file cited for the quote block lines[start:end]."""
    for k in range(start - 1, max(-1, start - 8), -1):
        if lines[k].startswith("#") or lines[k].startswith("> "):
            break
        found = _source_on_line(lines[k], source_names)
        if found:
            return found
    for k in range(end, min(len(lines), end + 8)):
        if lines[k].startswith("#"):
            break
        if lines[k].startswith("> "):
            continue
        found = _source_on_line(lines[k], source_names)
        if found:
            return found
    return None


def main() -> int:
    sources = read_sources(PACKAGE)
    source_names = set(sources)
    source_lines = {name: text.splitlines() for name, text in sources.items()}
    failures: list = []
    total = 0
    for md in sorted(AUDIT_DIR.glob("*.md")):
        lines = md.read_text().splitlines()
        i = 0
        while i < len(lines):
            if not lines[i].startswith("> "):
                i += 1
                continue
            start = i
            while i < len(lines) and lines[i].startswith("> "):
                i += 1
            source = attributed_source(lines, start, i, source_names)
            for j in range(start, i):
                q = lines[j][2:].strip()
                m = re.match(r"^(\d+): (.*)$", q)
                if m:  # line-anchored quote: verify line number AND text
                    total += 1
                    ln, txt = int(m.group(1)), m.group(2)
                    ok = (
                        source is not None
                        and 0 < ln <= len(source_lines[source])
                        and source_lines[source][ln - 1] == txt
                    )
                    if not ok:
                        failures.append((md.name, j + 1, ln, txt[:80], source))
                elif len(q) >= 15 and "..." not in q:  # bare quote: substring match
                    total += 1
                    if source is None or q not in sources[source]:
                        failures.append((md.name, j + 1, "-", q[:80], source))
    print(f"checked {total} quoted lines; failures: {len(failures)}")
    for f in failures:
        print("  FAIL:", f)
    return 0 if not failures else 1


if __name__ == "__main__":
    raise SystemExit(main())
