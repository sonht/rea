import json
import sys
import tempfile
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import gm  # noqa: E402

CASES = HERE.parent.parent / "cases.json"
NS = {"i": gm.NS}


class CasesFileTest(unittest.TestCase):
    def test_cases_are_valid_and_unique(self):
        doc = json.loads(CASES.read_text(encoding="utf-8"))
        ids = [c["id"] for c in doc["cases"]]
        self.assertEqual(len(ids), len(set(ids)))
        for c in doc["cases"]:
            self.assertIn(c["mode"], ("code", "text"))
            self.assertIn(c["expected"]["status_class"], ("coded", "rejected", "maybe", "unknown"))
            self.assertIn(c["expected"]["confidence"], ("Cao", "Trung bình", "Thấp"))
            for ln, spec in c["input"]["lines"].items():
                self.assertIn(ln, gm.LINES)
                for code in spec.get("codes", []):
                    self.assertNotIn(".", code, "codes must be written without a dot")


class ToXmlTest(unittest.TestCase):
    def test_xml_follows_xsd_sequence(self):
        cases = json.loads(CASES.read_text(encoding="utf-8"))["cases"]
        root = ET.fromstring(gm.cases_to_xml(cases, gm.XmlOptions()))
        certs = root.findall("i:Certificate", NS)
        self.assertEqual(len(certs), len(cases))
        order = [e.tag.split("}")[1] for e in certs[0]]
        self.assertEqual(order[:4], ["CertificateKey", "DateBirth", "DateDeath", "Sex"])
        self.assertLess(order.index("Coding"), order.index("CodeLineIa"))
        self.assertEqual(certs[0].find("i:CodeLineIb", NS).text, "C349")

    def test_text_is_escaped(self):
        case = {"id": "X", "input": {"sex": "1", "lines": {"Ia": {"text": "a < b & c"}}}}
        ET.fromstring(f'<Iris xmlns="{gm.NS}">' + gm.case_to_xml(case, gm.XmlOptions()) + "</Iris>")


class NormalizeCompareTest(unittest.TestCase):
    def test_status_class(self):
        self.assertEqual(gm.status_class("Final", "No", "C349"), "coded")
        self.assertEqual(gm.status_class("Rejected", "Code", None), "rejected")
        self.assertEqual(gm.status_class("Final", "MayBe", "I219"), "maybe")

    def test_normalize_removes_dots(self):
        r = gm.normalize_row({"CertificateKey": "A", "UCCode": "c34.9", "Status": "Final", "Reject": "No",
                              "MultipleCodes": "J18.9, C34.9|C34.9"})
        self.assertEqual(r["uc"], "C349")
        self.assertEqual(r["multiple_codes"], ["C349", "J189"])

    def test_compare_categories(self):
        base = {"main_injury": None, "multiple_codes": [], "status_class": "coded"}
        golden = {"1": {**base, "id": "1", "uc": "C349"}, "2": {**base, "id": "2", "uc": "I219"},
                  "3": {**base, "id": "3", "uc": "I110"}, "4": {**base, "id": "4", "uc": None, "status_class": "rejected"}}
        cand = {"1": {**base, "id": "1", "uc": "C349"}, "2": {**base, "id": "2", "uc": "I214"},
                "3": {**base, "id": "3", "uc": "I10"}}
        metrics, findings = gm.compare(golden, cand)
        cats = sorted(f.category for f in findings)
        self.assertEqual(cats, ["MISSING_IN_CANDIDATE", "UC_MISMATCH", "UC_MISMATCH_4TH_CHAR"])
        self.assertEqual(metrics["uc_exact_agreement_when_both_coded"], round(1 / 3, 4))
        self.assertEqual(metrics["uc_3char_agreement_when_both_coded"], round(2 / 3, 4))

    def test_end_to_end_cli(self):
        with tempfile.TemporaryDirectory() as d:
            d = Path(d)
            csv_path = d / "TestIdent.csv"
            csv_path.write_text("CertificateKey,UCCode,MainInjury,Status,Reject,Coding,MultipleCodes,AcmeCodes,SubstitutedCodes,ToDoList\n"
                                "GM-UC-GP-01,C349,,Final,No,Automatic,\"J189,C349\",,,\n", encoding="utf-8")
            self.assertEqual(gm.main(["normalize", str(csv_path), "-o", str(d / "g.jsonl")]), 0)
            self.assertEqual(gm.main(["compare", str(d / "g.jsonl"), str(d / "g.jsonl"), "--cases", str(CASES),
                                      "--report", str(d / "r.json")]), 0)
            rep = json.loads((d / "r.json").read_text(encoding="utf-8"))
            self.assertEqual(rep["metrics"]["uc_exact_agreement_when_both_coded"], 1.0)
            missing = [f for f in rep["golden_vs_expected"] if f["category"] == "NO_RESULT"]
            self.assertEqual(len(missing), 26)


if __name__ == "__main__":
    unittest.main()
