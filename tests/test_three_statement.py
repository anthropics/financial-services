"""Run with python3 tests/test_three_statement.py from the repository root."""
import unittest
from pathlib import Path

SKILL = Path("plugins/vertical-plugins/financial-analysis/skills/3-statement-model")
GUIDE = (SKILL / "SKILL.md").read_text()
FORMULAS = (SKILL / "references/formulas.md").read_text()


class ThreeStatementTest(unittest.TestCase):
    def test_equity_settled_expense(self):
        for text in (GUIDE, FORMULAS):
            self.assertIn("Prior RE + NI - Div", text)
            self.assertNotIn("NI + SBC - Div", text)
            self.assertIn("Δ(Common Stock + APIC) - Equity-settled SBC - Other movements"
                          " - Cash issuance (CFF)", text)
        self.assertIn("+ Net Income (from IS)\n- Dividends\n= Ending Retained Earnings", FORMULAS)
        self.assertIn("Prior APIC + Equity-settled SBC + Cash issuance above par", FORMULAS)
        self.assertIn("+ Non-cash SBC expensed in net income", FORMULAS)
        self.assertIn("+ Cash issuance proceeds (LINK: equity schedule)", FORMULAS)

        # Opening assets are 140 cash, no debt. NI is after the non-cash charge.
        for sbc, cash, par, dividend, expected in [
            (10, 0, 0, 0, (120, 50, 30, 0)),
            (10, 25, 0, 0, (120, 75, 30, 25)),
            (10, 25, 1, 5, (115, 74, 30, 20)),
            (0, 0, 0, 0, (120, 40, 20, 0)),
        ]:
            ni = 20
            re = 100 + ni - dividend
            apic = 40 + sbc + cash - par
            cfo, cff = ni + sbc, cash - dividend
            self.assertEqual((re, apic, cfo, cff), expected)
            self.assertEqual(par + apic - 40 - sbc, cash)
            self.assertEqual(140 + cfo + cff, par + apic + re)

    def test_utilization_bounds(self):
        self.assertIn("0 ≤ NOL Utilized ≤ MIN(Beginning NOL Balance, MAX(0, EBT) × 80%)", GUIDE)
        self.assertIn("=AND(NOL_Used>=0,NOL_Used<=MIN(Beginning_NOL,MAX(0,EBT)*80%))", FORMULAS)
        for ebt, opening, used, valid in [
            (-100, 100, 0, True), (-100, 100, 1, False), (0, 100, 0, True),
            (0, 100, 1, False), (100, 100, 80, True), (100, 100, 81, False),
            (100, 5, 6, False), (100, 5, 5, True), (100, 5, -1, False),
        ]:
            self.assertEqual(0 <= used <= min(opening, max(0, ebt) * 0.8), valid)


if __name__ == "__main__":
    unittest.main()
