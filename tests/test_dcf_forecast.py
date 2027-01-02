"""Run with python3 tests/test_dcf_forecast.py. Only the two forecast CSVs are evaluated."""
import ast
import csv
import operator
import re
import unittest
from pathlib import Path

SKILL = Path("plugins/vertical-plugins/financial-analysis/skills/dcf-model/SKILL.md")
OPS = {ast.Add: operator.add, ast.Sub: operator.sub, ast.Mult: operator.mul, ast.Div: operator.truediv}


def calculate(formula, cells):
    """Read cell references and arithmetic only, plus the display rows' zero guards."""
    expr = formula.removeprefix("[=").removesuffix("]").replace("$", "")
    guard = re.fullmatch(r'IF\((\w+)=(\w+),"n\.m\.",(.+)\)', expr)
    if guard:
        left, right, expr = guard.groups()
        if cells[left] == (0 if right == "0" else cells[right]):
            return "n.m."

    def value(node):
        if isinstance(node, ast.Name):
            return cells[node.id]
        if isinstance(node, ast.Constant) and isinstance(node.value, (int, float)):
            return node.value
        if isinstance(node, ast.BinOp):
            return OPS[type(node.op)](value(node.left), value(node.right))
        raise ValueError(formula)

    return value(ast.parse(expr, mode="eval").body)


class ForecastTest(unittest.TestCase):
    def forecast(self, prior=100, bump=0):
        cells = {"E29": prior}
        # Growth, gross margin, three OpEx rates, D&A, CapEx, WC and tax rates.
        for col, rates in {
            "F": (.20, .50, .15, .10, .05, .05, .10, .02, .375),
            "G": (.00, .60, .14, .11, .05, .06, .08, .03, .25),
            "H": (-.25, .55, .12, .09, .04, .04, .07, .05, .20),
        }.items():
            for row, rate in zip((10, 11, 12, 13, 14, 21, 22, 23, 24), rates):
                cells[f"{col}{row}"] = rate

        text = SKILL.read_text()
        for title, start in [("Income Statement", 28), ("Cash Flow", 56)]:
            block = text.split("```csv\n" + title + " ($M),", 1)[1].split("```", 1)[0]
            rows = csv.reader(block.splitlines())
            self.assertEqual(next(rows)[-4:], ["2023A", "2024E", "2025E", "2026E"])
            for row, fields in enumerate(rows, start + 1):
                self.assertEqual(len(fields), 8)
                if fields[5]:
                    for col, formula in zip("FGH", fields[5:]):
                        self.assertTrue(formula.startswith("[=") and formula.endswith("]"))
                        self.assertNotRegex(formula, r"\$[A-Z]")
                        cells[f"{col}{row}"] = calculate(formula, cells)
            if start == 28:
                cells["F45"] += bump
        return cells

    def test_operating_and_cash_flow_periods(self):
        cells = self.forecast()
        for row, expected in {
            29: (120, 120, 90), 30: (.2, 0, -.25), 32: (60, 72, 49.5),
            36: (18, 16.8, 10.8), 37: (12, 13.2, 8.1), 38: (6, 6, 3.6),
            39: (36, 36, 22.5), 41: (24, 36, 27), 43: (9, 9, 5.4),
            45: (15, 27, 21.6), 58: (6, 7.2, 3.6), 60: (12, 9.6, 6.3),
            62: (.4, 0, -1.5), 65: (8.6, 24.6, 20.4),
        }.items():
            for col, output in zip("FGH", expected):
                self.assertAlmostEqual(cells[f"{col}{row}"], output, msg=f"{col}{row}")
        self.assertEqual(cells["G63"], "n.m.")
        self.assertAlmostEqual(cells["H63"], .05)
        bumped = self.forecast(bump=1)
        self.assertAlmostEqual(bumped["F65"], 9.6)
        self.assertEqual(bumped["G65"], cells["G65"])

    def test_zero_base(self):
        cells = self.forecast(prior=0)
        for row in (30, 33, 42, 44, 59, 61, 63):
            self.assertEqual(cells[f"F{row}"], "n.m.")
        self.assertEqual(cells["F65"], 0)


if __name__ == "__main__":
    unittest.main()
