#!/usr/bin/env python3
"""Golden master / differential harness for an Iris-compatible UCOD coder.

Black-box only: it writes input files that Iris can import as an ordinary user would,
reads the results Iris stored in its certificate database (exported to CSV), and compares
them with a candidate system's results. It never touches Iris program code or its
encrypted decision tables.

Sub-commands
  to-xml     cases.json            -> IrisExchange XML for File > Import
  normalize  <Lot>Ident.csv        -> results JSONL (one normalized OUT record per certificate)
  compare    golden.jsonl cand.jsonl [--cases cases.json] -> metrics + discrepancy list

Standard library only (Python >= 3.9).
"""
from __future__ import annotations

import argparse
import csv
import json
import sys
from collections import Counter
from dataclasses import dataclass, field
from datetime import date
from pathlib import Path
from typing import Iterable
from xml.sax.saxutils import escape

NS = "http://tempuri.org/IrisExchange.xsd"
LINES = ["Ia", "Ib", "Ic", "Id", "Ie", "II"]

# Values Iris writes for a fresh record (observed in the shipped TestIdent lot).
DEFAULT_STATUS = "Initial"
DEFAULT_REJECT = "No"
DEFAULT_CODING = "Automatic"


# ---------------------------------------------------------------- to-xml
@dataclass
class XmlOptions:
    date_format: str = "%d/%m/%Y"  # UNVERIFIED: confirm the date format Iris accepts on import
    # Semantic manner -> Iris MannerOfDeath code. Must be supplied from the first VM run;
    # an unmapped manner is an error, never silently replaced by another manner.
    manner_map: dict[str, str] = field(default_factory=dict)
    cause_separator: str = ","


def _el(name: str, value: str | None) -> str:
    if value is None or value == "":
        return ""
    return f"<{name}>{escape(value)}</{name}>"


def _fmt_date(iso: str | None, fmt: str) -> str | None:
    if not iso:
        return None
    return date.fromisoformat(iso).strftime(fmt)


class MissingMannerMapping(ValueError):
    pass


def case_to_xml(case: dict, opt: XmlOptions) -> str:
    inp = case["input"]
    semantic = inp.get("manner_of_death")
    if semantic not in opt.manner_map:
        raise MissingMannerMapping(
            f"{case['id']}: no Iris code for manner_of_death={semantic!r}; add it to --manner-map")
    manner = opt.manner_map[semantic]
    # Element order must follow IrisExchange.xsd (xs:sequence).
    parts = [
        _el("CertificateKey", case["id"]),
        _el("DateBirth", _fmt_date(inp.get("date_birth"), opt.date_format)) or "<DateBirth/>",
        _el("DateDeath", _fmt_date(inp.get("date_death"), opt.date_format)) or "<DateDeath/>",
        _el("Sex", inp.get("sex")),
        f"<MannerOfDeath>{escape(manner)}</MannerOfDeath>",
        f"<Status>{DEFAULT_STATUS}</Status>",
        f"<Reject>{DEFAULT_REJECT}</Reject>",
        f"<Coding>{DEFAULT_CODING}</Coding>",
    ]
    lines = inp.get("lines", {})
    for ln in LINES:
        spec = lines.get(ln) or {}
        parts.append(_el(f"TextLine{ln}", spec.get("text")))
        codes = spec.get("codes") or []
        parts.append(_el(f"CodeLine{ln}", opt.cause_separator.join(codes) if codes else None))
        parts.append(_el(f"IntervalLine{ln}", spec.get("interval")))
    return "<Certificate>" + "".join(p for p in parts if p) + "</Certificate>"


def cases_to_xml(cases: Iterable[dict], opt: XmlOptions) -> str:
    cases = list(cases)
    missing = sorted({c["input"].get("manner_of_death") for c in cases} - set(opt.manner_map), key=str)
    if missing:
        raise MissingMannerMapping(f"no Iris code for manner(s) {missing}; add them to --manner-map")
    body = "\n  ".join(case_to_xml(c, opt) for c in cases)
    return f'<?xml version="1.0" encoding="utf-8"?>\n<Iris xmlns="{NS}">\n  {body}\n</Iris>\n'


# ---------------------------------------------------------------- normalize
def _norm_code(v: str | None) -> str | None:
    if v is None:
        return None
    v = v.strip().upper().replace(".", "")
    return v or None


def _split_codes(v: str | None) -> list[str]:
    if not v:
        return []
    out: list[str] = []
    for tok in v.replace("|", ",").replace(";", ",").replace(" ", ",").split(","):
        c = _norm_code(tok)
        if c:
            out.append(c)
    return out


def status_class(status: str | None, reject: str | None, uc: str | None) -> str:
    s = (status or "").strip().lower()
    r = (reject or "").strip().lower()
    if "maybe" in r:
        return "maybe"
    if s.startswith("reject") or (r not in ("", "no") and not uc):
        return "rejected"
    if uc:
        return "coded"
    return "unknown"


def normalize_row(row: dict) -> dict:
    uc = _norm_code(row.get("UCCode"))
    return {
        "id": (row.get("CertificateKey") or "").strip(),
        "uc": uc,
        "main_injury": _norm_code(row.get("MainInjury")),
        "status": row.get("Status"),
        "reject": row.get("Reject"),
        "coding": row.get("Coding"),
        "status_class": status_class(row.get("Status"), row.get("Reject"), uc),
        "multiple_codes": sorted(set(_split_codes(row.get("MultipleCodes")))),
        "acme_input": row.get("AcmeCodes"),
        "substituted": row.get("SubstitutedCodes"),
        "has_todo": bool((row.get("ToDoList") or "").strip()),
    }


def normalize_csv(path: Path) -> list[dict]:
    with path.open(newline="", encoding="utf-8-sig") as fh:
        return [normalize_row(r) for r in csv.DictReader(fh)]


# ---------------------------------------------------------------- compare
@dataclass
class Finding:
    id: str
    category: str
    golden: object
    candidate: object


def _load_jsonl(path: Path) -> dict[str, dict]:
    out: dict[str, dict] = {}
    for line in path.read_text(encoding="utf-8").splitlines():
        if line.strip():
            rec = json.loads(line)
            if rec["id"] in out:
                raise ValueError(f"{path}: duplicate result for certificate {rec['id']!r}")
            out[rec["id"]] = rec
    return out


def compare(golden: dict[str, dict], cand: dict[str, dict]) -> tuple[dict, list[Finding]]:
    findings: list[Finding] = []
    cnt: Counter[str] = Counter()
    for cid in sorted(set(golden) | set(cand)):
        g, c = golden.get(cid), cand.get(cid)
        if g is None or c is None:
            cat = "MISSING_IN_CANDIDATE" if c is None else "MISSING_IN_GOLDEN"
            findings.append(Finding(cid, cat, g, c))
            cnt[cat] += 1
            continue
        cnt["compared"] += 1
        if g["status_class"] != c["status_class"]:
            findings.append(Finding(cid, "STATUS_MISMATCH", g["status_class"], c["status_class"]))
            cnt["status_mismatch"] += 1
        else:
            cnt["status_match"] += 1
        if g["status_class"] == c["status_class"] == "coded":
            cnt["both_coded"] += 1
            if g["uc"] == c["uc"]:
                cnt["uc_exact"] += 1
            elif (g["uc"] or "")[:3] == (c["uc"] or "")[:3]:
                cnt["uc_3char"] += 1
                findings.append(Finding(cid, "UC_MISMATCH_4TH_CHAR", g["uc"], c["uc"]))
            else:
                findings.append(Finding(cid, "UC_MISMATCH", g["uc"], c["uc"]))
        elif g["status_class"] == c["status_class"] and g["uc"] != c["uc"]:
            # rejected/maybe records can still retain a UC; a difference must not be hidden
            findings.append(Finding(cid, "RETAINED_UC_MISMATCH", g["uc"], c["uc"]))
        if g["status_class"] == c["status_class"]:
            if g.get("main_injury") != c.get("main_injury"):
                findings.append(Finding(cid, "MAIN_INJURY_MISMATCH", g.get("main_injury"), c.get("main_injury")))
                cnt["mi_mismatch"] += 1
            if g.get("multiple_codes") != c.get("multiple_codes"):
                findings.append(Finding(cid, "MULTIPLE_CODES_MISMATCH", g.get("multiple_codes"), c.get("multiple_codes")))
                cnt["mc_mismatch"] += 1
    both = cnt["both_coded"] or 1
    comp = cnt["compared"] or 1
    metrics = {
        "certificates_compared": cnt["compared"],
        "missing": cnt["MISSING_IN_CANDIDATE"] + cnt["MISSING_IN_GOLDEN"],
        "status_agreement": round(cnt["status_match"] / comp, 4),
        "uc_exact_agreement_when_both_coded": round(cnt["uc_exact"] / both, 4),
        "uc_3char_agreement_when_both_coded": round((cnt["uc_exact"] + cnt["uc_3char"]) / both, 4),
        "main_injury_mismatches": cnt["mi_mismatch"],
        "multiple_codes_mismatches": cnt["mc_mismatch"],
    }
    return metrics, findings


def check_expected(cases: list[dict], results: dict[str, dict]) -> list[Finding]:
    """Compare results (Iris or candidate) with the expert expectation stored in cases.json."""
    out: list[Finding] = []
    for case in cases:
        exp, res = case["expected"], results.get(case["id"])
        if res is None:
            out.append(Finding(case["id"], "NO_RESULT", exp, None))
            continue
        if exp.get("status_class") not in (None, "unknown") and exp["status_class"] != res["status_class"]:
            out.append(Finding(case["id"], "EXPECTED_STATUS", exp["status_class"], res["status_class"]))
        if exp.get("uc") and exp["uc"] != res["uc"]:
            out.append(Finding(case["id"], "EXPECTED_UC", exp["uc"], res["uc"]))
        if res["uc"] and res["uc"] in exp.get("uc_not_in", []):
            out.append(Finding(case["id"], "FORBIDDEN_UC", exp["uc_not_in"], res["uc"]))
        if exp.get("main_injury") and exp["main_injury"] != res.get("main_injury"):
            out.append(Finding(case["id"], "EXPECTED_MAIN_INJURY", exp["main_injury"], res.get("main_injury")))
    return out


# ---------------------------------------------------------------- CLI
def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("to-xml")
    p.add_argument("cases", type=Path)
    p.add_argument("-o", "--out", type=Path, required=True)
    p.add_argument("--date-format", default=XmlOptions.date_format)
    p.add_argument("--manner-map", type=Path, help="JSON {semantic manner: Iris code}")
    p = sub.add_parser("normalize")
    p.add_argument("ident_csv", type=Path, help="CSV export of <Lot>Ident (e.g. mdb-export db.mdb LotIdent)")
    p.add_argument("-o", "--out", type=Path, required=True)
    p = sub.add_parser("compare")
    p.add_argument("golden", type=Path)
    p.add_argument("candidate", type=Path)
    p.add_argument("--cases", type=Path, help="also check both sides against expert expectations")
    p.add_argument("--report", type=Path, help="write findings as JSON")
    a = ap.parse_args(argv)

    if a.cmd == "to-xml":
        opt = XmlOptions(date_format=a.date_format)
        if a.manner_map:
            opt.manner_map = json.loads(a.manner_map.read_text(encoding="utf-8"))
        cases = json.loads(a.cases.read_text(encoding="utf-8"))["cases"]
        try:
            xml = cases_to_xml(cases, opt)
        except MissingMannerMapping as e:
            print(f"error: {e}", file=sys.stderr)
            return 2
        a.out.write_text(xml, encoding="utf-8")
        print(f"wrote {len(cases)} certificates to {a.out}")
        return 0
    if a.cmd == "normalize":
        rows = normalize_csv(a.ident_csv)
        a.out.write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rows), encoding="utf-8")
        print(f"normalized {len(rows)} certificates")
        return 0
    try:
        golden, cand = _load_jsonl(a.golden), _load_jsonl(a.candidate)
    except ValueError as e:
        print(f"error: {e}", file=sys.stderr)
        return 2
    metrics, findings = compare(golden, cand)
    report: dict = {"metrics": metrics, "findings": [f.__dict__ for f in findings]}
    expert_findings = 0
    if a.cases:
        cases = json.loads(a.cases.read_text(encoding="utf-8"))["cases"]
        report["golden_vs_expected"] = [f.__dict__ for f in check_expected(cases, golden)]
        report["candidate_vs_expected"] = [f.__dict__ for f in check_expected(cases, cand)]
        metrics["golden_vs_expected_findings"] = len(report["golden_vs_expected"])
        metrics["candidate_vs_expected_findings"] = len(report["candidate_vs_expected"])
        expert_findings = metrics["candidate_vs_expected_findings"]
    metrics["differential_findings"] = len(findings)
    print(json.dumps(metrics, indent=2))
    if a.report:
        a.report.write_text(json.dumps(report, ensure_ascii=False, indent=1), encoding="utf-8")
    return 0 if not findings and not expert_findings else 1


if __name__ == "__main__":
    sys.exit(main())
