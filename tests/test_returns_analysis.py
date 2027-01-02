"""Run with python3 tests/test_returns_analysis.py from the repository root."""
import re
import unittest
from pathlib import Path

SKILL = Path("plugins/vertical-plugins/private-equity/skills/returns-analysis/SKILL.md")


class ReturnsTest(unittest.TestCase):
    def test_full_exit(self):
        text = SKILL.read_text()
        self.assertIn("(Exit Proceeds + Interim Distributions) / Total Equity Contributions", text)
        self.assertIn("including zero-flow periods", text)
        self.assertIn("XIRR", text)
        self.assertIn("n.m. if contributions are zero", text)

        # Equal total proceeds, different timing. Contributions are positive magnitudes.
        for contributions, interim, sale, multiple in [
            ([100], 30, 88, 1.18),
            ([100], 0, 118, 1.18),
            ([100], 0, 88, 0.88),
            ([100], 0, 100, 1.0),
            ([100, 20], 30, 88, 59 / 60),
        ]:
            self.assertAlmostEqual((sale + interim) / sum(contributions), multiple)

        # No EV change. A recap raises net debt by 30 and pays out 30.
        # The 20 follow-on contribution repays debt, leaving net debt up 10.
        self.assertIn("(Interim Distributions - Follow-on Contributions) / Equity", text)
        self.assertAlmostEqual((-10 + 30 - 20) / 120, (90 + 30) / 120 - 1)

        example = re.search(
            r"annual flows of (-\d+), \+(\d+), \+(\d+) give ([\d.]+)x MOIC and "
            r"([\d.]+)% IRR\..*lowers IRR to ([\d.]+)%", text
        )
        self.assertIsNotNone(example)
        entry, interim, sale, multiple, irr, deferred = map(float, example.groups())
        self.assertAlmostEqual((sale + interim) / -entry, multiple)
        self.assertAlmostEqual(entry + interim / (1 + irr/100) + sale / (1 + irr/100)**2, 0)
        self.assertAlmostEqual((multiple**0.5 - 1) * 100, deferred, places=2)


if __name__ == "__main__":
    unittest.main()
