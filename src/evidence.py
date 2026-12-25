"""Evidence store: load and hash the package under audit. Real files only."""
import hashlib
import json
from pathlib import Path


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
