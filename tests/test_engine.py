import sys, unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from nbrain_umm_alqura_mcp import gregorian_to_hijri, hijri_to_gregorian, add_settlement_days

class TestUmmAlQuraMCP(unittest.TestCase):
    def test_conversion_and_settlement(self):
        h = gregorian_to_hijri(2026, 12, 6)
        self.assertEqual(h["year"], 1448)
        self.assertEqual(hijri_to_gregorian(h["year"], h["month"], h["day"])[:4], "2026")
        self.assertEqual(add_settlement_days("2026-12-03", 2, "SA"), "2026-12-07")
        self.assertEqual(add_settlement_days("2026-12-03", 2, "AE"), "2026-12-07")

if __name__ == "__main__":
    unittest.main()
