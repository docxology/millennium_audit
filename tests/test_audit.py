"""Real-data tests: assert audit facts against the extracted package files.

No mocks - every test reads the actual MillenniumLean package under audit.
"""
import hashlib
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path
from zipfile import ZipFile

import pytest

HERE = Path(__file__).resolve().parent
PKG = HERE.parent / "package" / "MillenniumLean"
ARCHIVE = HERE.parent / "MillenniumLean_ClayProof_20260901.zip"
sys.path.insert(0, str(HERE.parent / "src"))

from evidence import EvidenceStore, refresh_declaration_facts  # noqa: E402
from lean_parser import (
    extract_declaration_names, extract_axioms, extract_sorries,
    parse_declaration_binder_names,
)
from statement_audit import StatementAuditor
from clay_statements import CLAY_STATEMENTS
from verdicts import VERDICTS


@pytest.fixture(scope="module")
def store():
    return EvidenceStore(PKG)


@pytest.fixture(scope="module")
def mtext(store):
    return store.read("Millennium.lean")


@pytest.fixture(scope="module")
def ttext(store):
    return store.read("Tower.lean")


# ---------- package integrity ----------

def test_package_files_present(store):
    names = set(store.file_names())
    for required in ("Millennium.lean", "Tower.lean", "audit.py",
                     "PROOF_CERTIFICATE.md", "lakefile.toml"):
        assert required in names, f"missing {required}"


def test_toolchain_pinned(store):
    assert store.read("lean-toolchain").strip() == "leanprover/lean4:v4.35.0"


# ---------- kernel hygiene (their claims, independently re-derived) ----------

def test_no_live_sorry(mtext, ttext):
    assert extract_sorries(mtext) == []
    assert extract_sorries(ttext) == []


def test_no_project_axioms(mtext, ttext):
    assert extract_axioms(mtext) == []
    assert extract_axioms(ttext) == []


def _number_claims(manuscript):
    # The locked test environment has no YAML dependency. Read the flat
    # claim mappings without relying on their indentation or field order.
    text = (manuscript / "claim_ledger.yaml").read_text(encoding="utf-8")
    claims = {}
    for block in re.split(r"(?m)^[ \t]*-[ \t]+", text)[1:]:
        fields = {}
        for line in block.splitlines():
            key, sep, value = line.strip().partition(":")
            if sep and key in {"claim_id", "kind", "value", "artifact_path"}:
                assert key not in fields, f"Duplicate claim field {key}"
                fields[key] = value.partition("#")[0].strip().strip("'\"")
        ident = fields["claim_id"]
        assert ident not in claims, f"Duplicate claim {ident}"
        claims[ident] = fields
    return claims


def test_declaration_counts(mtext, ttext):
    root = HERE.parent
    report = json.loads((root / "data/audit_report.json").read_text(encoding="utf-8"))
    facts = json.loads((root / "data/audit_facts.json").read_text(encoding="utf-8"))
    inventory = facts["package_inventory"]
    counts = {}
    with ZipFile(ARCHIVE) as archive:
        for name, working_text in (("Millennium.lean", mtext), ("Tower.lean", ttext)):
            archived = archive.read("MillenniumLean/" + name)
            assert hashlib.sha256(archived).hexdigest() == report["inventory"][name]["sha256"]
            names = extract_declaration_names(archived.decode("utf-8"))
            assert extract_declaration_names(working_text) == names
            counts[name] = len(names)
    assert counts == inventory["declaration_counts_by_file"] == {"Millennium.lean": 38, "Tower.lean": 9}
    total = sum(counts.values())
    assert total == inventory["declaration_count"] == report["declarations"] == 47
    assert refresh_declaration_facts(root)

    manuscript = root / "docs/manuscript"
    methodology = (manuscript / "02_methodology.md").read_text(encoding="utf-8")
    claims = _number_claims(manuscript)
    expected = {"total-lean-declarations": total}
    for name, count in counts.items():
        line = next(line for line in methodology.splitlines() if f"`{name}` (" in line)
        assert f"recognizes {count} declarations" in line
        assert f"({report['inventory'][name]['lines']} lines)" in line
        expected[name.lower().replace(".", "-") + "-declarations"] = count
    assert f"recognizes {total} declarations across" in " ".join(methodology.split())
    for claim_id, count in expected.items():
        claim = claims[claim_id]
        assert claim["kind"] == "number"
        assert int(claim["value"]) == count
        assert claim["artifact_path"] == "data/audit_facts.json"


def test_original_session_count_uses_the_original_header_pattern():
    facts = json.loads((HERE.parent / "data/audit_facts.json").read_text(encoding="utf-8"))
    session = facts["historical_declaration_scan"]
    assert session["date"] == "2026-09-01"
    assert "9ef5145" in session["counting_rule"]
    # The September session scanned only unmodified declaration headers.
    header = re.compile(r"^(?:theorem|def|axiom|lemma|abbrev)\s+[A-Za-z_][A-Za-z0-9_']*", re.M)
    with ZipFile(ARCHIVE) as archive:
        original = {
            name: len(header.findall(archive.read("MillenniumLean/" + name).decode("utf-8")))
            for name in ("Millennium.lean", "Tower.lean")
        }
    assert original == session["declaration_counts_by_file"] == {"Millennium.lean": 32, "Tower.lean": 9}
    assert session["declaration_count"] == sum(original.values()) == 41


def test_declaration_refresh_preserves_session_and_checks_input_identity(tmp_path):
    data = tmp_path / "data"
    data.mkdir()
    shutil.copyfile(ARCHIVE, tmp_path / ARCHIVE.name)
    shutil.copyfile(HERE.parent / "data/audit_report.json", data / "audit_report.json")
    path = data / "audit_facts.json"
    expected = (HERE.parent / "data/audit_facts.json").read_text(encoding="utf-8")
    previous = json.loads(expected)
    history = previous.pop("historical_declaration_scan")
    inventory = previous["package_inventory"]
    inventory.pop("declaration_counts_by_file")
    inventory["declaration_count"] = history["declaration_count"]
    path.write_text(json.dumps(previous), encoding="utf-8")
    before = path.read_bytes()
    assert not refresh_declaration_facts(tmp_path)
    assert path.read_bytes() == before
    assert refresh_declaration_facts(tmp_path, write=True)
    assert path.read_text(encoding="utf-8") == expected
    assert refresh_declaration_facts(tmp_path)

    stale = json.loads(expected)
    stale["package_inventory"]["declaration_count"] = history["declaration_count"]
    path.write_text(json.dumps(stale), encoding="utf-8")
    assert not refresh_declaration_facts(tmp_path)
    assert refresh_declaration_facts(tmp_path, write=True)
    assert path.read_text(encoding="utf-8") == expected

    altered = json.loads(expected)
    altered["historical_declaration_scan"]["declaration_count"] += 1
    path.write_text(json.dumps(altered), encoding="utf-8")
    with pytest.raises(ValueError, match="September scan"):
        refresh_declaration_facts(tmp_path, write=True)
    assert json.loads(path.read_text(encoding="utf-8")) == altered

    path.write_text(expected, encoding="utf-8")
    with ZipFile(ARCHIVE) as source, ZipFile(tmp_path / ARCHIVE.name, "w") as changed:
        member = "MillenniumLean/Millennium.lean"
        changed.writestr(member, source.read(member) + b"\n")
    with pytest.raises(ValueError, match="Millennium.lean"):
        refresh_declaration_facts(tmp_path, write=True)
    assert path.read_text(encoding="utf-8") == expected


# ---------- statement-level verdicts (the substance of the audit) ----------

@pytest.fixture(scope="module")
def verdicts(mtext):
    return StatementAuditor(CLAY_STATEMENTS, sys.modules['lean_parser']).audit(mtext)


def test_all_six_problems_audited(verdicts):
    assert len(verdicts) == 6
    assert {v.problem for v in verdicts} == set(CLAY_STATEMENTS)


def test_no_problem_resolved(verdicts):
    for v in verdicts:
        assert not v.resolves_official_statement, f"{v.problem} flagged resolved"


def test_riemann_conditional(verdicts):
    v = next(v for v in verdicts if v.problem == "Riemann")
    assert v.verdict == "CONDITIONAL_IMPLICATION"
    assert set(v.explicit_premises) == {"hD", "corr"}


def test_yang_mills_is_substitution(verdicts):
    v = next(v for v in verdicts if v.problem == "Yang-Mills")
    assert v.verdict == "CONDITIONAL_IMPLICATION"
    assert set(v.explicit_premises) == {"hc", "hid"}
    # the type is literally 0 < c -> m = c -> 0 < m
    assert "forall c m : Real, 0 < c -> m = c -> 0 < m" in CLAY_STATEMENTS["Yang-Mills"].claimed_type_summary


@pytest.mark.parametrize("problem", ("Navier-Stokes", "BSD"))
def test_ns_and_bsd_are_defs(verdicts, problem):
    verdict = next(v for v in verdicts if v.problem == problem)
    assert verdict.theorem_kind == "def"


def test_hodge_is_list_arithmetic(mtext):
    # hodge_kunneth's type must be the conv-identity, not cohomology
    assert "theorem hodge_kunneth : conv [1,1,1,1] [1,1,1] = [1,2,3,3,2,1]" in mtext


def test_tower_smoking_gun_literal(mtext, ttext):
    # the tower invariant is literally 0 < n + 1
    assert "def declInv (n : Nat) : Prop := 0 < n + 1" in ttext
    # Millennium.lean: the "Millennium theorems" take an explicit step premise
    # and reduce to Tower.universal over the 0 < n + 1 invariant
    for nm in ("hodge", "bsd", "navier_stokes"):
        assert f"theorem {nm} (step : ∀ n, Tower.declInv n → Tower.declInv (n+1))" in mtext
    # Tower.lean: the *_universal wrappers and the Poincare "control" all equal
    # Tower.universal over the same invariant
    for nm in ("hodge_universal", "bsd_universal", "ns_alldata",
               "riemann_allheights", "ym_alllevels", "poincare_control"):
        assert f"theorem {nm}" in ttext
        assert "universal " in ttext


def test_universal_is_succ_pos(ttext):
    # base case is Nat.succ_pos - i.e., 'n+1 > 0'
    assert "Nat.succ_pos" in ttext


def test_pvsnp_premises(verdicts):
    v = next(v for v in verdicts if v.problem == "P-vs-NP")
    assert set(v.explicit_premises) == {"hq", "hlb", "bridge"}


def test_report_json_written():
    report = HERE.parent / "data" / "audit_report.json"
    data = json.loads(report.read_text())
    assert {v["problem"] for v in data["verdicts"]} == set(CLAY_STATEMENTS)
    assert all(not v["resolves_clay"] for v in data["verdicts"])


def test_alternate_report_preserves_recorded_audit(tmp_path):
    script = HERE.parent / "scripts" / "run_audit.py"
    reference = HERE.parent / "data" / "audit_report.json"
    recorded = reference.read_bytes()
    package = shutil.copytree(PKG, tmp_path / "input")
    output = tmp_path / "alternate.json"
    command = [sys.executable, str(script), str(package), "--output"]

    subprocess.run([*command, str(output)], check=True, capture_output=True)
    audit = json.loads(output.read_text())
    assert {v["problem"] for v in audit["verdicts"]} == set(CLAY_STATEMENTS)
    attempt = subprocess.run([*command, str(reference)], capture_output=True)
    assert attempt.returncode == 2
    assert reference.read_bytes() == recorded


def test_quotations_validate_against_the_published_archive():
    script = HERE.parent / "scripts" / "check_quotations.py"
    result = subprocess.run([sys.executable, str(script)], check=True, capture_output=True, text=True)
    assert "failures: 0" in result.stdout


# ---------- regressions for the 2026-12-23 audit remediation ----------

def test_missing_final_reports_not_found(mtext):
    renamed = mtext.replace("hodge_kunneth", "hodge_kunneth_renamed")
    verdicts = StatementAuditor(CLAY_STATEMENTS, sys.modules["lean_parser"]).audit(renamed)
    hodge = next(v for v in verdicts if v.problem == "Hodge")
    assert hodge.verdict == "NOT_FOUND"
    assert hodge.theorem_kind is None
    assert not hodge.resolves_official_statement


def test_run_audit_reports_missing_final(tmp_path):
    package = shutil.copytree(PKG, tmp_path / "input")
    millennium = package / "Millennium.lean"
    millennium.write_text(millennium.read_text().replace("hodge_kunneth", "hodge_kunneth_renamed"))
    output = tmp_path / "missing-final.json"
    script = HERE.parent / "scripts" / "run_audit.py"
    subprocess.run(
        [sys.executable, str(script), str(package), "--output", str(output)],
        check=True,
        capture_output=True,
    )
    audit = json.loads(output.read_text())
    hodge = next(v for v in audit["verdicts"] if v["problem"] == "Hodge")
    assert hodge["verdict"] == "NOT_FOUND"
    assert hodge["kind"] is None
    assert not hodge["resolves_clay"]


def test_lean_scanner_handles_nested_comments_and_strings():
    assert extract_sorries("/- outer\n  /- inner -/\n  sorry\n-/") == []
    assert extract_sorries('def label := "sorry"') == []
    assert extract_sorries("theorem t : True := by\n  sorry") == [(2, "sorry")]

    text = (
        "/-\naxiom ghost : True\n-/\n"
        "namespace N\n"
        "  axiom real : True\n"
        "  theorem shown : True := by trivial\n"
        "end N"
    )
    assert extract_axioms(text) == ["real"]
    names = extract_declaration_names(text)
    assert "real" in names
    assert "shown" in names
    assert "ghost" not in names


def test_inventory_counts_logical_lines(tmp_path):
    sample = tmp_path / "sample.txt"
    sample.write_bytes(b"first\nlast")
    inventory = EvidenceStore(tmp_path).inventory()["sample.txt"]
    assert inventory["lines"] == 2
    assert inventory["bytes"] == len(b"first\nlast")
    assert inventory["sha256"] == hashlib.sha256(b"first\nlast").hexdigest()

    sample.write_bytes(b"first\nlast\n")
    assert EvidenceStore(tmp_path).inventory()["sample.txt"]["lines"] == 2
    sample.write_bytes(b"")
    assert EvidenceStore(tmp_path).inventory()["sample.txt"]["lines"] == 0


def test_archive_lean_toolchain_inventory_reports_one_line(tmp_path):
    with ZipFile(ARCHIVE) as archive:
        data = archive.read("MillenniumLean/lean-toolchain")
    assert not data.endswith(b"\n")
    (tmp_path / "lean-toolchain").write_bytes(data)
    assert EvidenceStore(tmp_path).inventory()["lean-toolchain"]["lines"] == 1


def test_archive_report_records_toolchain_line_count(tmp_path):
    with ZipFile(ARCHIVE) as archive:
        archive.extractall(tmp_path)
    output = tmp_path / "archive-audit-report.json"
    script = HERE.parent / "scripts" / "run_audit.py"
    subprocess.run(
        [sys.executable, str(script), str(tmp_path / "MillenniumLean"), "--output", str(output)],
        check=True,
        capture_output=True,
    )
    report = json.loads(output.read_text())
    assert report["inventory"]["lean-toolchain"]["lines"] == 1


@pytest.mark.parametrize("mode", ("directory", "zip"))
def test_quotation_gate_binds_quotes_to_cited_file(tmp_path, mode):
    script = HERE.parent / "scripts" / "check_quotations.py"
    docs = tmp_path / "docs"
    docs.mkdir()
    (docs / "finding.md").write_text("# Finding\n\nA.lean:3:\n\n> 3: Q\n")
    package_dir = tmp_path / "pkg"
    package_dir.mkdir()
    archive = tmp_path / "pkg.zip"

    def write_package(a_line3):
        (package_dir / "A.lean").write_text(f"line one\nline two\n{a_line3}\n")
        (package_dir / "B.lean").write_text("x\nline one\nQ\n")
        with ZipFile(archive, "w") as zipped:
            zipped.write(package_dir / "A.lean", "pkg/A.lean")
            zipped.write(package_dir / "B.lean", "pkg/B.lean")
        return package_dir if mode == "directory" else archive

    source = write_package("zzz")
    mismatch = subprocess.run(
        [sys.executable, str(script), str(docs), str(source)],
        capture_output=True,
        text=True,
    )
    assert mismatch.returncode == 1
    assert "failures: 1" in mismatch.stdout

    source = write_package("Q")
    match = subprocess.run(
        [sys.executable, str(script), str(docs), str(source)],
        capture_output=True,
        text=True,
    )
    assert match.returncode == 0
    assert "failures: 0" in match.stdout


# ---------- regressions for the 2026-12-24 audit remediation ----------

def test_modifier_prefixed_declarations_and_axioms():
    text = (
        "private theorem hidden : True := by trivial\n"
        "noncomputable def computed : Nat := 0\n"
        "@[simp] protected theorem guarded : True := by trivial\n"
        "private axiom secret : True\n"
    )
    assert extract_declaration_names(text) == ["hidden", "computed", "guarded", "secret"]
    assert extract_axioms(text) == ["secret"]


def test_inventory_reports_raw_bytes_for_crlf(tmp_path):
    raw = b"first\r\nsecond\r\n"
    (tmp_path / "crlf.txt").write_bytes(raw)
    item = EvidenceStore(tmp_path).inventory()["crlf.txt"]
    assert item["lines"] == 2
    assert item["bytes"] == len(raw)
    assert item["sha256"] == hashlib.sha256(raw).hexdigest()


@pytest.mark.parametrize(
    "prefix",
    (
        "/- theorem hodge_kunneth (h : True) : False := by trivial -/\n",
        'def label := "theorem hodge_kunneth (h : True) : False := by sorry"\n',
    ),
)
def test_binder_parser_ignores_commented_and_string_declarations(mtext, prefix):
    shadowed = prefix + mtext
    hodge = next(
        v
        for v in StatementAuditor(CLAY_STATEMENTS, sys.modules["lean_parser"]).audit(shadowed)
        if v.problem == "Hodge"
    )
    assert hodge.verdict == "OFF_TOPIC_THEOREM"
    assert hodge.explicit_premises == []
