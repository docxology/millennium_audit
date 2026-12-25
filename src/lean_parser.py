"""Parse Lean 4 source files: extract declaration signatures and binder names.

Real text parsing of the package under audit - no mocks.
"""
import re

_DECL_MODIFIERS = (
    r"(?:(?:private|protected|noncomputable|unsafe|partial|nonrec)\s+|@\[[^\]]*\]\s*)*"
)


def extract_declaration_names(lean_text: str) -> list:
    """All live declared theorem/def/axiom names in a Lean source string."""
    names = re.findall(
        r"^[ \t]*" + _DECL_MODIFIERS
        + r"(?:theorem|def|axiom|lemma|abbrev)\s+([A-Za-z_][A-Za-z0-9_']*)",
        _strip_lean_comments(lean_text),
        re.M,
    )
    return names


def extract_axioms(lean_text: str) -> list:
    """Explicit live `axiom` declarations (project axioms)."""
    return re.findall(
        r"^[ \t]*" + _DECL_MODIFIERS + r"axiom\s+([A-Za-z_][A-Za-z0-9_']*)",
        _strip_lean_comments(lean_text),
        re.M,
    )


def _strip_lean_comments(text: str) -> str:
    """Remove comments and string literals, preserving line structure."""
    out = []
    i, n = 0, len(text)
    depth = 0
    while i < n:
        if depth:
            if text.startswith("/-", i):
                depth += 1
                out.append("  ")
                i += 2
            elif text.startswith("-/", i):
                depth -= 1
                out.append("  ")
                i += 2
            else:
                out.append("\n" if text[i] == "\n" else " ")
                i += 1
            continue
        if text.startswith("/-", i):
            depth = 1
            out.append("  ")
            i += 2
        elif text.startswith("--", i):
            end = text.find("\n", i)
            if end == -1:
                out.append(" " * (n - i))
                i = n
            else:
                out.append(" " * (end - i))
                i = end
        elif text[i] == '"':
            out.append(" ")
            i += 1
            while i < n:
                ch = text[i]
                if ch == "\\" and i + 1 < n:
                    if text[i + 1] == "\n":
                        out.append("\n")
                    else:
                        out.append("  ")
                    i += 2
                elif ch == '"':
                    out.append(" ")
                    i += 1
                    break
                else:
                    out.append("\n" if ch == "\n" else " ")
                    i += 1
        else:
            out.append(text[i])
            i += 1
    return "".join(out)


def extract_sorries(lean_text: str) -> list:
    """Lines containing a live sorry tactic (comments and strings stripped first)."""
    stripped = _strip_lean_comments(lean_text)
    out = []
    for i, line in enumerate(stripped.splitlines(), 1):
        if re.search(r"\bsorry\b", line):
            out.append((i, line.strip()))
    return out


def parse_declaration_binder_names(lean_text: str, decl_name: str):
    """Parse one declaration's header, returning (kind, binder names, premise names).

    Mirrors audit.py's balanced-paren logic but records all binder names and
    classifies premise vs data using the same heuristic as audit.py.
    """
    stripped = _strip_lean_comments(lean_text)
    m = re.search(r"(theorem|def)\s+" + re.escape(decl_name) + r"\b", stripped)
    if not m:
        return None, [], {"premises": [], "data": []}
    kind = m.group(1)
    i = m.end()
    depth = 0
    j = i
    while j < len(stripped) - 1:
        c = stripped[j]
        if c in "([{":
            depth += 1
        elif c in ")]}":
            depth -= 1
        elif depth == 0 and stripped[j:j+2] == ":=":
            break
        j += 1
    sig = stripped[i:j]

    # top-level parenthesized binder groups
    groups, d, start = [], 0, None
    for idx, c in enumerate(sig):
        if c == "(":
            if d == 0:
                start = idx + 1
            d += 1
        elif c == ")":
            d -= 1
            if d == 0 and start is not None:
                grp = sig[start:idx]
                if ":" in grp:
                    groups.append(grp.strip())
                start = None
    names = []
    for grp in groups:
        head = grp.split(":")[0].strip()
        for n in head.split():
            if re.fullmatch(r"[A-Za-z_][A-Za-z0-9_']*", n):
                names.append(n)
    premise_markers = ("h", "_h", "corr", "bridge", "step", "hlb", "attr", "hc", "hid")
    premises = [n for n in names if any(n.startswith(p) or n == p for p in premise_markers)]
    data = [n for n in names if n not in premises]
    return kind, names, {"premises": premises, "data": data}


def extract_final_theorems(lean_text: str, finals: dict) -> dict:
    """For each problem -> claimed final name, return parsed signature facts."""
    out = {}
    for prob, name in finals.items():
        kind, names, split = parse_declaration_binder_names(lean_text, name)
        out[prob] = {
            "claimed_name": name,
            "kind": kind,
            "binder_names": names,
            "premises": split["premises"],
            "data": split["data"],
            "found": kind is not None,
        }
    return out
