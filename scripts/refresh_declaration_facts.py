#!/usr/bin/env python3
"""Check the declaration inventory in data/audit_facts.json against the published ZIP."""

import argparse
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from evidence import refresh_declaration_facts  # noqa: E402


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true", help="Refresh stale declaration counts.")
    args = parser.parse_args()
    if not refresh_declaration_facts(ROOT, write=args.write):
        print("Declaration inventory is stale. Run with --write to refresh it.", file=sys.stderr)
        return 1
    print("Declaration inventory matches the archived sources.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
