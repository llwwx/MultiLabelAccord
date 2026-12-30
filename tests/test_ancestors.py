"""Regression cases for ancestors."""

import io
import json
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path
from tempfile import TemporaryDirectory

import multilabelaccord as tool

EXAMPLES = Path(__file__).resolve().parents[1] / "examples"


def load(name="ancestors"):
    return json.loads((EXAMPLES / (name + ".json")).read_text(encoding="utf8"))


def check(**changes):
    return tool.analyze({**load(), **changes}, EXAMPLES)


class AncestorsTest(unittest.TestCase):
    def test_example_and_cli(self):
        payload = load()
        expected = load("ancestors.report")
        self.assertEqual(tool.analyze(payload, EXAMPLES), expected)
        self.assertEqual(payload, load())
        output = io.StringIO()
        with redirect_stdout(output):
            self.assertEqual(tool.main([str(EXAMPLES / "ancestors.json"), "--json"]), 1)
        self.assertEqual(json.loads(output.getvalue()), expected)

    def test_unrepresentable_input(self):
        with TemporaryDirectory() as directory:
            path = Path(directory) / "input.json"
            for invalid in ("1e999", "[" * 10000 + "0" + "]" * 10000):
                path.write_text(
                    json.dumps(load())[:-1] + ', "extra":' + invalid + "}", encoding="utf8"
                )
                stderr, stdout = io.StringIO(), io.StringIO()
                with redirect_stdout(stdout), redirect_stderr(stderr):
                    self.assertEqual(tool.main([str(path), "--json"]), 2)
                self.assertFalse(stdout.getvalue())
                self.assertIn("input error:", stderr.getvalue())

    def test_cycle_with_branch_and_duplicate_edges(self):
        result = check(requires=[["pup", "dog"], ["dog", "pup"], ["pup", "animal"], ["pup", "dog"]])
        issue = result["details"]["issues"][0]
        self.assertEqual(issue["missing_labels"], ["animal", "dog"])
        self.assertEqual(issue["implied_exclusions"], [["animal", "plant"]])
        self.assertEqual(result["summary"]["blocked_rows"], 1)

    def test_existing_exclusions_are_separate(self):
        issue = check(records=[{"id": "x", "labels": ["animal", "plant"]}])["details"]["issues"][0]
        self.assertIn("excludes:animal,plant", issue["flags"])
        self.assertEqual(issue["implied_exclusions"], [])

    def test_completed_chain_and_disabled_mode(self):
        self.assertTrue(check(records=[{"id": "ok", "labels": ["pup", "dog", "animal"]}])["ok"])
        result = check(follow_requires=False)
        self.assertNotIn("blocked_rows", result["summary"])
        self.assertEqual(result["details"]["issues"][0]["flags"], ["requires:pup->dog"])

    def test_deep_taxonomy(self):
        names = [str(i) for i in range(1200)]
        result = check(
            vocabulary=names,
            requires=[[str(i), str(i + 1)] for i in range(1199)],
            excludes=[],
            records=[{"id": "root", "labels": ["0"]}],
        )
        self.assertEqual(len(result["details"]["issues"][0]["missing_labels"]), 1199)

    def test_option_type(self):
        for value in (1, "true", None):
            with self.subTest(value=value), self.assertRaisesRegex(ValueError, "follow_requires"):
                check(follow_requires=value)
