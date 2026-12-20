import pathlib
import sys
import unittest

_ROOT = pathlib.Path(__file__).resolve().parent.parent
for _p in (_ROOT / "src", _ROOT / "scripts"):
    if str(_p) not in sys.path:
        sys.path.insert(0, str(_p))

from oxxring_caliper_id import identify_oring, load_catalog  # noqa: E402


class TestORingCaliperIdentifier(unittest.TestCase):
    def test_catalog_count_618(self):
        cat = load_catalog()
        self.assertEqual(len(cat), 618)

    def test_exact_as568_214(self):
        res = identify_oring(measured_id_mm=24.99, measured_cs_mm=3.53)
        top = res["top_matches"][0]
        self.assertEqual(top["designation"], "AS568-214")
        self.assertEqual(top["bs1806_equivalent"], "BS-214")
        self.assertTrue(top["within_iso_class_b"])

    def test_worn_as568_214_with_recovery(self):
        res = identify_oring(measured_id_mm=25.15, measured_cs_mm=3.46, wear_comp_pct=2.0)
        top = res["top_matches"][0]
        self.assertEqual(top["designation"], "AS568-214")
        self.assertTrue(top["within_iso_class_b"])

    def test_od_and_cs_mode(self):
        res = identify_oring(measured_od_mm=32.05, measured_cs_mm=3.53)
        self.assertEqual(res["input_mode"], "OD_AND_CS")
        self.assertEqual(res["top_matches"][0]["designation"], "AS568-214")

    def test_jis_p25_lookup(self):
        res = identify_oring(measured_id_mm=24.70, measured_cs_mm=3.50)
        self.assertEqual(res["top_matches"][0]["designation"], "JIS-P25")

    def test_metric_25x3(self):
        res = identify_oring(measured_id_mm=25.00, measured_cs_mm=3.00)
        self.assertEqual(res["top_matches"][0]["designation"], "METRIC-25x3")

    def test_standard_filter_jis_only(self):
        res = identify_oring(measured_id_mm=24.99, measured_cs_mm=3.53, standards=["JIS"])
        self.assertTrue(all(m["standard"] == "JIS B2401" for m in res["top_matches"]))


if __name__ == "__main__":
    unittest.main()
