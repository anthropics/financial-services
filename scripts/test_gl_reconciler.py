"""Check the GL reader's reconciliation status against its reported breaks."""
import unittest
from pathlib import Path

import jsonschema
import yaml


ROOT = Path(__file__).resolve().parents[1]
READER = ROOT / "managed-agent-cookbooks/gl-reconciler/subagents/reader.yaml"


class ReaderSchemaTest(unittest.TestCase):
    def test_status_and_breaks(self):
        schema = yaml.safe_load(READER.read_text(encoding="utf-8"))["output_schema"]
        row = {"account": "cash", "gl_balance": 105, "sub_balance": 100, "variance": 5}
        for status, breaks, valid in [
            ("clean", [], True),
            ("clean", [row], False),
            ("breaks_found", [], False),
            ("breaks_found", [row], True),
            ("error", [], True),
            ("error", [row], True),
        ]:
            with self.subTest(status=status, count=len(breaks)):
                report = {"asset_class": "cash", "status": status, "breaks": breaks}
                if valid:
                    jsonschema.validate(report, schema)
                else:
                    with self.assertRaises(jsonschema.ValidationError):
                        jsonschema.validate(report, schema)
