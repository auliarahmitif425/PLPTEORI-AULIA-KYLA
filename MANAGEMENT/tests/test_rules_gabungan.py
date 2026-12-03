"""Pengujian file rules gabungan (rules/numeric.dsl) dan contoh uji (samples/bad.dsl, samples/error.dsl).
Jalankan dari folder MANAGEMENT:  python -m unittest discover -s tests -v
"""
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from main import analyze  # noqa: E402


def jalankan(source, rules):
    """source dan rules berupa path relatif terhadap folder MANAGEMENT."""
    src = (ROOT / source).read_bytes()
    dsl = (ROOT / rules).read_text(encoding="utf-8")
    code, report, results = analyze(src, dsl)
    return code, report, {(r["rule"], r.get("line")): r["status"] for r in results}, results


class TestNumericDsl(unittest.TestCase):
    def test_source_asli(self):
        code, report, by, results = jalankan("simple_order_management.py", "rules/numeric.dsl")
        self.assertEqual(code, 1)
        self.assertEqual(len(results), 38)
        self.assertEqual(sum(s == "FAIL" for s in by.values()), 3)
        self.assertEqual(sum(s == "ERROR" for s in by.values()), 1)
        self.assertEqual(by[("CALL Order.calculate_tax: ARG 1 TYPE float", 48)], "FAIL")
        self.assertEqual(by[("calculate_bulk_price: RETURN TYPE float", None)], "FAIL")
        self.assertEqual(by[("calculate_bulk_price: REQUIRE NUMERIC OPERANDS", None)], "FAIL")
        self.assertEqual(by[("calculate_bulk_price: VARIABLE total TYPE float", None)], "ERROR")
        self.assertIn("Passed: 34/38", report)

    def test_source_perbaikan_semua_pass(self):
        code, report, by, results = jalankan("samples/simple_order_management_fixed.py", "rules/numeric.dsl")
        self.assertEqual(code, 0)
        self.assertEqual(len(results), 38)
        self.assertEqual(sum(s != "PASS" for s in by.values()), 0)
        self.assertIn("Passed: 38/38", report)

    def test_metode_bernama_sama_dibedakan(self):
        # __init__ ada di tiga kelas; aturan memakai nama berkualifikasi Kelas.metode
        _, _, by, _ = jalankan("simple_order_management.py", "rules/numeric.dsl")
        self.assertEqual(by[("Product.__init__: PARAM price TYPE float", None)], "PASS")


class TestContohUji(unittest.TestCase):
    def test_bad_dsl_ditolak_parser(self):
        code, report, by, _ = jalankan("simple_order_management.py", "samples/bad.dsl")
        self.assertEqual(code, 2)
        self.assertEqual(by[("parsing file DSL", None)], "ERROR")
        self.assertIn("baris 2", report)        # 'string' ada di baris 2 samples/bad.dsl

    def test_error_dsl_fungsi_tidak_ada(self):
        code, _, by, _ = jalankan("simple_order_management.py", "samples/error.dsl")
        self.assertEqual(code, 2)               # fungsi tidak ada -> ERROR, bukan FAIL
        self.assertEqual(by[("FUNCTION hitung_pajak", None)], "ERROR")
        self.assertEqual(by[("hitung_pajak: PARAM rate TYPE float", None)], "ERROR")
        self.assertEqual(by[("hitung_pajak: RETURN TYPE float", None)], "ERROR")


if __name__ == "__main__":
    unittest.main()
