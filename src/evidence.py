"""Evidence store: load and hash the package under audit. Real files only."""
import hashlib
import json
import re
from pathlib import Path
from tempfile import NamedTemporaryFile
from zipfile import ZipFile

from lean_parser import extract_declaration_names


class EvidenceStore:
    """Loads the audited package, records hashes, exposes file texts."""

    def __init__(self, pkg_dir):
        self.pkg_dir = Path(pkg_dir)
        if not self.pkg_dir.is_dir():
            raise FileNotFoundError(f"package dir missing: {self.pkg_dir}")
        self._hashes = {}
        self._sizes = {}
        for f in sorted(self.pkg_dir.glob("*")):
            if f.is_file():
                raw = f.read_bytes()
                self._hashes[f.name] = hashlib.sha256(raw).hexdigest()
                self._sizes[f.name] = len(raw)

    def file_names(self):
        return sorted(self._hashes)

    def sha256(self, name):
        return self._hashes[name]

    def read(self, name):
        return (self.pkg_dir / name).read_text()

    def hashes_json(self):
        return json.dumps(self._hashes, indent=2, sort_keys=True)

    def inventory(self):
        inv = {}
        for name in self.file_names():
            text = self.read(name)
            lines = 0 if not text else text.count("\n") + (0 if text.endswith("\n") else 1)
            inv[name] = {
                "sha256": self._hashes[name],
                "lines": lines,
                "bytes": self._sizes[name],
            }
        return inv


def refresh_declaration_facts(root: Path, *, write: bool = False) -> bool:
    """Check the archived declaration inventory, or atomically refresh it.

    Preserve the dated session scan and all unrelated facts. Refuse to write
    when the archived inputs or either measurement disagree with the evidence.
    """
    path = root / "data/audit_facts.json"
    original = path.read_text(encoding="utf-8")
    facts = json.loads(original)
    report = json.loads((root / "data/audit_report.json").read_text(encoding="utf-8"))
    current, historical = {}, {}
    # Original scanner at 9ef5145. Only unmodified headers in column one counted.
    header = re.compile(r"^(?:theorem|def|axiom|lemma|abbrev)\s+[A-Za-z_][A-Za-z0-9_']*", re.M)
    with ZipFile(root / "MillenniumLean_ClayProof_20260901.zip") as archive:
        for name in ("Millennium.lean", "Tower.lean"):
            raw = archive.read("MillenniumLean/" + name)
            if hashlib.sha256(raw).hexdigest() != report["inventory"][name]["sha256"]:
                raise ValueError(f"Archived source differs from the recorded inventory: {name}")
            text = raw.decode("utf-8")
            current[name] = len(extract_declaration_names(text))
            historical[name] = len(header.findall(text))

    inventory = facts["package_inventory"]
    if sum(current.values()) != report["declarations"]:
        raise ValueError("Current declaration total differs from the recorded report")
    session = {
        "date": "2026-09-01",
        "counting_rule": "Column-one theorem, def, axiom, lemma and abbrev headers without modifiers (9ef5145).",
        "declaration_count": sum(historical.values()),
        "declaration_counts_by_file": historical,
    }
    if "historical_declaration_scan" not in facts:
        # Migrate the original unqualified count once. Never redate a receipt.
        if inventory["declaration_count"] != session["declaration_count"]:
            raise ValueError("Original declaration count differs from the September scan")
        facts["historical_declaration_scan"] = session
        facts["description"] = (
            "Session measurements from 2026-09-01. The archived declaration inventory follows "
            "src/lean_parser.py and includes modifier-prefixed headers. "
            "The original count and rule are in historical_declaration_scan. "
            "See data/BUILD_RECEIPT.md, data/audit_report.json and docs/audit/00_INDEX.md."
        )
    elif facts["historical_declaration_scan"] != session:
        raise ValueError("Historical declaration record differs from the September scan")
    inventory["declaration_count"] = sum(current.values())
    inventory["declaration_counts_by_file"] = current
    if facts == json.loads(original):
        return True
    if not write:
        return False

    temporary = NamedTemporaryFile(mode="w", encoding="utf-8", dir=path.parent, delete=False)
    try:
        with temporary:
            json.dump(facts, temporary, indent=2)
            temporary.write("\n")
        Path(temporary.name).replace(path)
    finally:
        Path(temporary.name).unlink(missing_ok=True)
    return True
