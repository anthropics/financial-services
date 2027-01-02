"""Run with python3 tests/test_valuation_bridge.py from the repository root."""
import re
import unittest
from pathlib import Path

REFS = Path("plugins/vertical-plugins/equity-research/skills/initiating-coverage/references")


class ValuationTest(unittest.TestCase):
    def test_precedent_price_and_weight(self):
        text = (REFS / "task3-valuation.md").read_text()
        price = (500 * 15.8 - 450) / 100
        self.assertIn(f"Implied price/share = $7,450M / 100M = ${price:.2f}", text)
        summary = text.split("VALUATION SUMMARY", 1)[1].split("Rounded Price Target", 1)[0]
        rows = re.findall(r"\$[\d.]+\s+\$([\d.]+)\s+\$[\d.]+\s+(\d+)%\s+\$([\d.]+)", summary)
        self.assertEqual(len(rows), 3)
        self.assertEqual(float(rows[-1][0]), price)
        weighted = 0
        for base, weight, value in rows:
            self.assertAlmostEqual(float(base) * float(weight) / 100, float(value))
            weighted += float(value)
        self.assertIn(f"100%    ${weighted:.2f}", summary)
        self.assertIn(f"= ${.2*42 + .6*59 + .2*82:.2f}", text)

    def test_premium_uses_equity(self):
        text = (REFS / "valuation-methodologies.md").read_text()
        ev_uplift = 5850 / 4950 - 1
        offer = (5850 - 1000) / 100
        self.assertIn(f"EV uplift vs. trading comps = $5,850M / $4,950M - 1 = {ev_uplift:.1%}", text)
        self.assertIn(f"implied control premium = ${offer:.2f} / $39.50 - 1 = {offer/39.5-1:.1%}", text)


if __name__ == "__main__":
    unittest.main()
