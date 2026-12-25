import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from multilabelaccord import analyze

ROOT = Path(__file__).resolve().parents[1] / "examples"
GOOD = json.loads((ROOT / "clean.json").read_text(encoding="utf-8"))
BAD = json.loads((ROOT / "flagged.json").read_text(encoding="utf-8"))


class AcceptanceTest(unittest.TestCase):
    def test_positive(self):
        self.assertTrue(analyze(GOOD, ROOT)["ok"])

    def test_negative(self):
        self.assertFalse(analyze(BAD, ROOT)["ok"])

    def test_deterministic(self):
        self.assertEqual(analyze(GOOD, ROOT), analyze(GOOD, ROOT))

    def test_cli_positive_negative(self):
        for name, code in [("clean", 0), ("flagged", 1)]:
            with self.subTest(name=name):
                p = subprocess.run(
                    [
                        sys.executable,
                        "-m",
                        "multilabelaccord",
                        str(ROOT / (name + ".json")),
                        "--json",
                    ],
                    capture_output=True,
                    text=True,
                )
                self.assertEqual(p.returncode, code, p.stderr)
                self.assertEqual(json.loads(p.stdout), analyze(GOOD if code == 0 else BAD, ROOT))

    def test_invalid_json(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "bad.json"
            p.write_text('{"x":1,"x":2}', encoding="utf-8")
            r = subprocess.run(
                [sys.executable, "-m", "multilabelaccord", str(p), "--json"],
                capture_output=True,
                text=True,
            )
            self.assertEqual(r.returncode, 2)
            self.assertIn("duplicate JSON key", r.stderr)

    def test_rule_flags(self):
        flags = analyze(BAD, ROOT)["details"]["issues"][0]["flags"]
        self.assertIn("duplicate_label", flags)
        self.assertIn("requires:dog->animal", flags)

    def test_conflicting_annotation(self):
        self.assertIn("conflicting_annotation", analyze(BAD, ROOT)["details"]["issues"][1]["flags"])

    def test_order_irrelevant(self):
        x = dict(
            GOOD,
            records=[
                {"id": "1", "labels": ["dog", "animal"]},
                {"id": "1", "labels": ["animal", "dog"]},
            ],
        )
        self.assertTrue(analyze(x, ROOT)["ok"])

    def test_unknown_label(self):
        self.assertIn(
            "unknown_label",
            analyze(
                {"vocabulary": ["known"], "records": [{"id": "1", "labels": ["unknown"]}]}, ROOT
            )["details"]["issues"][0]["flags"],
        )
