#!/usr/bin/env python3
"""Deterministic requirement quality lint for TraceWeaver requirement tables.

Implements the mechanical rules in references/requirement-quality-scoring.md.
It reads Markdown tables that have a requirement-ID column and a requirement
text column, applies statement, field, and set rules, and reports a
per-characteristic profile for each requirement and for the set.

The output informs review. It never approves or rejects a requirement.
Standard library only.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from collections import Counter
from pathlib import Path

SCHEMA = "traceweaver.requirement-quality-lint.v1"

INDIVIDUAL = ["I1", "I2", "I3", "I4", "I5", "I6", "I7", "I8", "I9", "I10"]
SET_CHARS = ["S1", "S2", "S3", "S4", "S5", "S6"]
JUDGMENT_ONLY = {"I1", "I2", "I6", "I8"}
MECHANICAL_INDIVIDUAL = [c for c in INDIVIDUAL if c not in JUDGMENT_ONLY]
MECHANICAL_SET = ["S2", "S4", "S5"]
GATING = {"I3", "I5", "I7", "I8", "I10"}
SEVERITY_ORDER = {"block": 0, "major": 1, "minor": 2, "note": 3}
CAP = {"block": 0, "major": 1, "minor": 1, "note": 2}

ID_RE = re.compile(r"^[A-Z][A-Z0-9]*(?:-[A-Z0-9]+)*-\d+[A-Za-z]?$")

# Rule tables: (rule_id, affected characteristics, severity, message, pattern)
VAGUE_WORDS = [
    "fast", "quick", "quickly", "easy", "easily", "simple", "user-friendly",
    "intuitive", "robust", "scalable", "efficient", "efficiently", "flexible",
    "adequate", "adequately", "appropriate", "appropriately", "sufficient",
    "sufficiently", "reasonable", "reasonably", "significant", "significantly",
    "seamless", "seamlessly", "optimal", "optimized", "high-quality",
    "state-of-the-art", "best-in-class", "minimal", "minimize", "maximize",
    "effective", "effectively", "meaningful", "relevant", "proper", "properly",
    "good", "clean", "clear", "clearly", "various", "several", "many", "few",
    "some", "most",
]
ESCAPE_PHRASES = [
    "where possible", "if possible", "as far as possible", "wherever possible",
    "as needed", "as required", "if required", "as appropriate",
    "where appropriate", "if practical", "where practical", "as practicable",
    "to the extent possible", "to the extent practical", "if necessary",
    "where necessary", "when necessary", "as applicable", "where applicable",
    "if applicable", "normally", "generally", "usually", "typically",
    "ideally", "preferably", "if feasible", "where feasible",
]
OPEN_LIST_PHRASES = [
    "etc", "and so on", "and so forth", "such as", "for example",
    "for instance", "including but not limited to", "among others",
    "or similar", "and the like", "and similar",
]
TIMING_WORDS = [
    "soon", "promptly", "immediately", "periodically", "regularly",
    "frequently", "occasionally", "eventually", "in a timely manner",
    "timely", "as soon as possible", "asap", "in real time", "real-time",
]
ABSOLUTE_WORDS = [
    "always", "never", "100%", "100 percent", "completely", "totally",
    "entirely", "zero", "guarantee", "guarantees", "guaranteed",
]
PURPOSE_PHRASES = [
    "so that", "in order to", "so as to", "to ensure", "to allow", "to enable",
    "because",
]
PADDING_PHRASES = [
    "be able to", "be capable of", "have the ability to", "has the ability to",
    "have the capability to", "has the capability to", "provide the ability to",
    "provide the capability to",
]
LATIN_ABBREVIATIONS = [r"e\.g\.", r"i\.e\.", r"vs\.", r"cf\.", r"viz\."]


def phrase_re(phrases: list[str]) -> re.Pattern[str]:
    parts = []
    for phrase in sorted(phrases, key=len, reverse=True):
        escaped = re.escape(phrase).replace(r"\ ", r"\s+")
        left = r"(?<![\w-])" if phrase[0].isalnum() else ""
        right = r"(?![\w-])" if phrase[-1].isalnum() or phrase[-1] == "%" else ""
        parts.append(f"{left}{escaped}{right}")
    return re.compile("|".join(parts), re.IGNORECASE)


BINDING_RE = re.compile(
    r"\b(?:shall|must|is\s+required\s+to|are\s+required\s+to|may\s+not|may\s+only|cannot)\b"
    r"|\bno\s+(?:\w+\s+){0,4}may\b",
    re.IGNORECASE,
)
BINDING_TERM_RE = re.compile(
    r"\b(?:shall|must|is\s+required\s+to|are\s+required\s+to)\b", re.IGNORECASE
)
WEAK_MODAL_RE = re.compile(
    r"\b(?:should|could|might|optionally|optional)\b|\bmay\b(?!\s+(?:not|only)\b)",
    re.IGNORECASE,
)
NO_MAY_RE = re.compile(r"\bno\s+(?:\w+\s+){0,4}may\b", re.IGNORECASE)
SLASH_RE = re.compile(r"(?<![/\w.])[A-Za-z][\w-]*(?:/[A-Za-z][\w-]*)+(?![/\w])")
PRONOUN_RE = re.compile(r"\b(?:it|its|they|them|their|theirs|he|she|his|her)\b", re.IGNORECASE)
DEMONSTRATIVE_OPEN_RE = re.compile(r"(?:^|[.;:]\s+)(?:this|these|those)\b", re.IGNORECASE)
PAREN_RE = re.compile(r"\([^()]*\)|\[[^\[\]]*\]")
PASSIVE_RE = re.compile(
    r"\b(?:is|are|be|been|being|was|were)\s+(?:\w+ly\s+)?(\w+(?:ed|en))\b(?!\s+by\b)",
    re.IGNORECASE,
)
PASSIVE_EXEMPT = {"open", "given", "even", "seen", "taken", "hidden", "written", "broken", "chosen", "driven"}
PROHIBITION_RE = re.compile(r"\b(?:shall\s+not|must\s+not|may\s+not|cannot|never)\b|\bno\s+(?:\w+\s+){0,4}may\b", re.IGNORECASE)
ALL_ANY_RE = re.compile(r"\b(?:all|any)\b", re.IGNORECASE)
SENTENCE_SPLIT_RE = re.compile(r"(?<=[a-z0-9)`\"'])[.!?]\s+(?=[A-Z])")

RULES_TEXT = [
    ("RQL-03", ["I3", "I7"], "major", "vague quality word without a measurable criterion", phrase_re(VAGUE_WORDS)),
    ("RQL-04", ["I3", "I7"], "major", "escape clause", phrase_re(ESCAPE_PHRASES)),
    ("RQL-05", ["I3", "I4"], "major", "open-ended list", phrase_re(OPEN_LIST_PHRASES)),
    ("RQL-09", ["I2", "I5"], "minor", "embedded justification; move rationale to its own field", phrase_re(PURPOSE_PHRASES)),
    ("RQL-10", ["I6", "I7"], "minor", "absolute that may be unachievable or unprovable", phrase_re(ABSOLUTE_WORDS)),
    ("RQL-15", ["I9"], "minor", "padded verb; state the behavior directly", phrase_re(PADDING_PHRASES)),
    ("RQL-16", ["I3"], "minor", "Latin abbreviation", re.compile("|".join(LATIN_ABBREVIATIONS), re.IGNORECASE)),
    ("RQL-24", ["I3", "I7"], "major", "vague timing", phrase_re(TIMING_WORDS)),
]

FIELD_RULES = {
    "verification": ("RQL-19", ["I7", "I10"], "block", "verification method is empty"),
    "validation": ("RQL-20", ["I10"], "major", "validation question is empty"),
    "intent": ("RQL-21", ["I1", "I10"], "block", "parent intent or need is empty"),
    "source": ("RQL-22", ["I10"], "minor", "source is empty"),
    "status": ("RQL-23", ["I10"], "minor", "status is empty"),
}

COLUMN_PATTERNS = {
    "id": re.compile(r"^(?:req(?:uirement)?\.?\s*id|id)$"),
    "text": re.compile(r"^(?:requirement(?:\s+(?:text|statement))?|statement|need\s+statement)$"),
    "verification": re.compile(r"verification"),
    "validation": re.compile(r"validation"),
    "intent": re.compile(r"^(?:intent|parent(?:\s+need)?|need|trace(?:s)?\s+to)$"),
    "source": re.compile(r"^source"),
    "status": re.compile(r"^status$"),
}

EMPTY_VALUES = {"", "-", "--", "n/a", "na", "tbd", "none", "todo"}


def strip_code(text: str) -> str:
    """Remove code spans, link targets, URLs, and paths so rules see prose only."""
    text = re.sub(r"`[^`]*`", " CODE ", text)
    text = re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", text)
    text = re.sub(r"https?://\S+", " URL ", text)
    text = re.sub(r"(?<![\w/])(?:\.{1,2}/|/)?[\w.-]+(?:/[\w.-]+)*/[\w-]+\.[A-Za-z0-9]{1,8}(?![\w/])", " PATH ", text)
    text = re.sub(r"(?<![\w/])(?:\.{1,2}|~)?/[\w.-]+(?:/[\w.-]+)+", " PATH ", text)
    text = re.sub(r"\*\*|__", "", text)
    return text


def split_row(line: str) -> list[str]:
    body = line.strip()
    if body.startswith("|"):
        body = body[1:]
    if body.endswith("|") and not body.endswith("\\|"):
        body = body[:-1]
    cells, current, in_code = [], [], False
    i = 0
    while i < len(body):
        ch = body[i]
        if ch == "\\" and i + 1 < len(body) and body[i + 1] == "|":
            current.append("|")
            i += 2
            continue
        if ch == "`":
            in_code = not in_code
        if ch == "|" and not in_code:
            cells.append("".join(current).strip())
            current = []
        else:
            current.append(ch)
        i += 1
    cells.append("".join(current).strip())
    return cells


def map_columns(header: list[str]) -> dict[str, int]:
    mapping: dict[str, int] = {}
    for index, cell in enumerate(header):
        name = re.sub(r"[*_`]", "", cell).strip().lower()
        for key, pattern in COLUMN_PATTERNS.items():
            if key not in mapping and pattern.search(name):
                mapping[key] = index
                break
    return mapping


def parse_markdown(path: Path) -> tuple[list[dict], list[dict]]:
    requirements: list[dict] = []
    table_notes: list[dict] = []
    lines = path.read_text(encoding="utf-8").splitlines()
    i = 0
    while i < len(lines):
        line = lines[i]
        is_table_start = (
            line.lstrip().startswith("|")
            and i + 1 < len(lines)
            and re.match(r"^\s*\|?\s*:?-{3,}", lines[i + 1])
        )
        if not is_table_start:
            i += 1
            continue
        header = split_row(line)
        columns = map_columns(header)
        i += 2
        rows = []
        while i < len(lines) and lines[i].lstrip().startswith("|"):
            rows.append((i + 1, split_row(lines[i])))
            i += 1
        if "id" not in columns or "text" not in columns:
            continue
        missing = [k for k in FIELD_RULES if k not in columns]
        if missing:
            table_notes.append({"file": str(path), "line": rows[0][0] - 2 if rows else i, "missing_columns": missing})
        for line_no, cells in rows:
            req_id = re.sub(r"[*_`]", "", cells[columns["id"]]).strip() if columns["id"] < len(cells) else ""
            if not ID_RE.match(req_id):
                continue
            record = {"id": req_id, "file": str(path), "line": line_no}
            for key, index in columns.items():
                if key == "id":
                    continue
                record[key] = cells[index] if index < len(cells) else ""
            record["present_fields"] = sorted(k for k in FIELD_RULES if k in columns)
            requirements.append(record)
    return requirements, table_notes


def hit(rule: str, chars: list[str], severity: str, message: str, evidence: str) -> dict:
    return {
        "rule": rule,
        "characteristics": [f"RQC-{c}" for c in chars],
        "severity": severity,
        "basis": "mechanical",
        "message": message,
        "evidence": evidence.strip()[:120],
    }


def lint_statement(text: str, allowed_terms: frozenset[str] = frozenset()) -> list[dict]:
    prose = strip_code(text)
    findings: list[dict] = []

    if not BINDING_RE.search(prose):
        findings.append(hit("RQL-01", ["I9"], "major", "no binding term", prose[:60]))
    weak = [m.group(0) for m in WEAK_MODAL_RE.finditer(prose) if not NO_MAY_RE.search(prose[max(0, m.start() - 40): m.end()])]
    if weak:
        findings.append(hit("RQL-02", ["I3", "I9"], "major", "non-binding modal", ", ".join(sorted(set(w.lower() for w in weak)))))

    for rule, chars, severity, message, pattern in RULES_TEXT:
        matches = sorted({m.group(0).lower() for m in pattern.finditer(prose)} - allowed_terms)
        if matches:
            findings.append(hit(rule, chars, severity, message, ", ".join(matches)))

    slashes = sorted({m.group(0) for m in SLASH_RE.finditer(prose)})
    if slashes:
        findings.append(hit("RQL-06", ["I3"], "minor", "slash hides and/or meaning", ", ".join(slashes)))

    sentences = [s for s in SENTENCE_SPLIT_RE.split(prose.strip()) if s.strip()]
    if len(sentences) > 1:
        findings.append(hit("RQL-07", ["I5"], "minor", f"{len(sentences)} sentences", sentences[1][:60]))

    binding_terms = BINDING_TERM_RE.findall(prose)
    if len(binding_terms) > 1:
        findings.append(hit("RQL-08", ["I5"], "major", f"{len(binding_terms)} binding terms; likely more than one obligation", ", ".join(t.lower() for t in binding_terms)))

    all_any = sorted({m.group(0).lower() for m in ALL_ANY_RE.finditer(prose)})
    if all_any:
        findings.append(hit("RQL-11", ["I3"], "note", "prefer `each` for an exact quantifier", ", ".join(all_any)))

    pronouns = sorted({m.group(0).lower() for m in PRONOUN_RE.finditer(prose)})
    if DEMONSTRATIVE_OPEN_RE.search(prose):
        pronouns.append("this/these (opening)")
    if pronouns:
        findings.append(hit("RQL-12", ["I3"], "minor", "pronoun with a referent the reader must guess", ", ".join(pronouns)))

    parens = PAREN_RE.findall(prose)
    if parens:
        findings.append(hit("RQL-13", ["I3"], "note", "parenthetical aside", parens[0]))

    passives = [m.group(0) for m in PASSIVE_RE.finditer(prose) if m.group(1).lower() not in PASSIVE_EXEMPT]
    if passives:
        findings.append(hit("RQL-14", ["I9"], "note", "passive construction without a named actor", passives[0]))

    words = len(re.findall(r"[A-Za-z0-9][\w'-]*", prose))
    if words > 60:
        findings.append(hit("RQL-17", ["I5"], "minor", f"{words} words (limit 60)", prose[:60]))

    if PROHIBITION_RE.search(prose):
        findings.append(hit("RQL-18", ["I7"], "note", "prohibition; confirm the verification method can show absence", PROHIBITION_RE.search(prose).group(0)))

    return findings


def lint_fields(record: dict) -> list[dict]:
    findings = []
    for key in record.get("present_fields", []):
        value = re.sub(r"[*_`]", "", record.get(key, "")).strip().lower()
        if value in EMPTY_VALUES:
            rule, chars, severity, message = FIELD_RULES[key]
            findings.append(hit(rule, chars, severity, message, record.get(key, "") or "(empty)"))
    return findings


def profile(findings: list[dict], chars: list[str], judgment: set[str]) -> dict[str, object]:
    scores: dict[str, object] = {}
    for char in chars:
        if char in judgment:
            scores[char] = "-"
            continue
        value = 2
        for finding in findings:
            if f"RQC-{char}" in finding["characteristics"]:
                value = min(value, CAP[finding["severity"]])
        scores[char] = value
    return scores


def normalize_words(text: str) -> set[str]:
    return set(re.findall(r"[a-z0-9]+", strip_code(text).lower()))


def lint_set(requirements: list[dict]) -> tuple[list[dict], dict[str, object]]:
    findings: list[dict] = []
    ids = Counter(r["id"] for r in requirements)
    for req_id, count in sorted(ids.items()):
        if count > 1:
            findings.append(hit("RQS-01", ["S2"], "block", f"requirement ID appears {count} times", req_id))

    word_sets = [(r["id"], normalize_words(r.get("text", ""))) for r in requirements]
    for a in range(len(word_sets)):
        id_a, words_a = word_sets[a]
        if len(words_a) < 6:
            continue
        for b in range(a + 1, len(word_sets)):
            id_b, words_b = word_sets[b]
            if id_a == id_b or len(words_b) < 6:
                continue
            union = words_a | words_b
            if union and len(words_a & words_b) / len(union) >= 0.85:
                findings.append(hit("RQS-02", ["S2"], "major", "near-duplicate statements", f"{id_a} ~ {id_b}"))

    vocab = set()
    for r in requirements:
        prose = strip_code(r.get("text", "")).lower()
        if re.search(r"\bshall\b", prose):
            vocab.add("shall")
        if re.search(r"\bmust\b", prose):
            vocab.add("must")
    if len(vocab) > 1:
        findings.append(hit("RQS-03", ["S4"], "note", "set mixes binding vocabularies", ", ".join(sorted(vocab))))

    with_validation_field = [r for r in requirements if "validation" in r.get("present_fields", [])]
    s5: object = "-"
    if with_validation_field:
        has = sum(1 for r in with_validation_field if re.sub(r"[*_`]", "", r.get("validation", "")).strip().lower() not in EMPTY_VALUES)
        ratio = has / len(with_validation_field)
        s5 = 2 if ratio == 1 else (1 if ratio >= 0.9 else 0)
        if ratio < 1:
            findings.append(hit("RQS-04", ["S5"], "major" if s5 == 1 else "block", f"{len(with_validation_field) - has} of {len(with_validation_field)} requirements lack a validation question", f"{ratio:.0%} have one"))

    set_profile = profile([f for f in findings if f["rule"] != "RQS-04"], SET_CHARS, {"S1", "S3", "S6"})
    set_profile["S5"] = s5
    return findings, set_profile


def gating_zero(scores: dict[str, object]) -> list[str]:
    return [f"RQC-{c}" for c in sorted(GATING, key=lambda x: int(x[1:])) if scores.get(c) == 0]


def run(paths: list[Path], ids: set[str] | None, statements: list[str],
        allowed_terms: frozenset[str] = frozenset()) -> dict:
    requirements: list[dict] = []
    table_notes: list[dict] = []
    for path in paths:
        reqs, notes = parse_markdown(path)
        requirements.extend(reqs)
        table_notes.extend(notes)
    for index, text in enumerate(statements, start=1):
        requirements.append({"id": f"ADHOC-{index}", "file": "<text>", "line": 0, "text": text, "present_fields": []})

    set_findings, set_profile = lint_set(requirements)
    selected = [r for r in requirements if not ids or r["id"] in ids]

    results = []
    rule_counts: Counter[str] = Counter()
    for record in selected:
        findings = lint_statement(record.get("text", ""), allowed_terms) + lint_fields(record)
        findings.sort(key=lambda f: (SEVERITY_ORDER[f["severity"]], f["rule"]))
        scores = profile(findings, INDIVIDUAL, JUDGMENT_ONLY)
        assessed = [c for c in MECHANICAL_INDIVIDUAL]
        at_two = sum(1 for c in assessed if scores[c] == 2)
        rule_counts.update(f["rule"] for f in findings)
        results.append({
            "id": record["id"],
            "file": record["file"],
            "line": record["line"],
            "text": record.get("text", ""),
            "profile": scores,
            "mechanical_at_2": f"{at_two} of {len(assessed)}",
            "gating_zero": gating_zero(scores),
            "worst_severity": findings[0]["severity"] if findings else "none",
            "judgment_required": [f"RQC-{c}" for c in INDIVIDUAL if c in JUDGMENT_ONLY],
            "findings": findings,
        })

    worst = Counter(r["worst_severity"] for r in results)
    return {
        "schema": SCHEMA,
        "advisory": "Mechanical findings inform review; they do not grant or deny approval.",
        "inputs": [str(p) for p in paths] + (["<text>"] if statements else []),
        "allowed_terms": sorted(allowed_terms),
        "summary": {
            "requirements_scanned": len(results),
            "with_block": worst.get("block", 0),
            "with_major_worst": worst.get("major", 0),
            "with_minor_worst": worst.get("minor", 0),
            "with_note_or_none": worst.get("note", 0) + worst.get("none", 0),
            "with_gating_zero": sum(1 for r in results if r["gating_zero"]),
            "rule_counts": dict(sorted(rule_counts.items())),
        },
        "set": {"profile": set_profile, "findings": set_findings, "judgment_required": ["RQC-S1", "RQC-S3", "RQC-S6"]},
        "table_notes": table_notes,
        "requirements": results,
    }


def format_profile(scores: dict[str, object]) -> str:
    return " ".join(f"{c}:{scores[c]}" for c in scores)


def render_text(report: dict, verbose: bool) -> str:
    out = []
    s = report["summary"]
    out.append(f"requirement_quality_lint requirements={s['requirements_scanned']} block={s['with_block']} major={s['with_major_worst']} minor={s['with_minor_worst']} clean_or_note={s['with_note_or_none']} gating_zero={s['with_gating_zero']}")
    out.append("rule_counts " + " ".join(f"{k}={v}" for k, v in s["rule_counts"].items()))
    out.append("set_profile " + format_profile(report["set"]["profile"]))
    for f in report["set"]["findings"]:
        out.append(f"  set {f['rule']} {f['severity']} {f['message']}: {f['evidence']}")
    for note in report["table_notes"]:
        out.append(f"  table {note['file']}:{note['line']} missing_columns={','.join(note['missing_columns'])}")
    for r in report["requirements"]:
        if not verbose and r["worst_severity"] in ("none", "note"):
            continue
        out.append(f"{r['id']} {r['file']}:{r['line']} [{format_profile(r['profile'])}] mechanical_at_2={r['mechanical_at_2']}")
        for f in r["findings"]:
            if not verbose and f["severity"] == "note":
                continue
            out.append(f"  {f['rule']} {f['severity']} {','.join(f['characteristics'])} {f['message']}: {f['evidence']}")
    out.append(report["advisory"])
    return "\n".join(out) + "\n"


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("paths", nargs="*", type=Path, help="Markdown files with requirement tables")
    parser.add_argument("--text", action="append", default=[], help="lint one ad hoc statement (repeatable)")
    parser.add_argument("--id", action="append", default=[], help="report only these requirement IDs (repeatable)")
    parser.add_argument("--allow-term", action="append", default=[],
                        help="exempt a word the project defines elsewhere from the vague-word, escape, and timing rules (repeatable)")
    parser.add_argument("--format", choices=["text", "json"], default="text")
    parser.add_argument("--verbose", action="store_true", help="text format: include clean requirements and notes")
    parser.add_argument("--fail-on", choices=["block", "major", "minor", "never"], default="never",
                        help="exit 1 when any reported requirement has a finding at or above this severity")
    args = parser.parse_args(argv)
    if not args.paths and not args.text:
        parser.error("give at least one Markdown path or --text")
    for path in args.paths:
        if not path.is_file():
            parser.error(f"not a file: {path}")

    report = run(args.paths, set(args.id) or None, args.text,
                 frozenset(t.lower() for t in args.allow_term))
    if args.format == "json":
        sys.stdout.write(json.dumps(report, indent=2) + "\n")
    else:
        sys.stdout.write(render_text(report, args.verbose))

    if args.fail_on != "never":
        limit = SEVERITY_ORDER[args.fail_on]
        worst = [SEVERITY_ORDER.get(r["worst_severity"], 9) for r in report["requirements"]]
        worst += [SEVERITY_ORDER[f["severity"]] for f in report["set"]["findings"]]
        if any(w <= limit for w in worst):
            return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
