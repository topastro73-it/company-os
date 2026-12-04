"""Test della sezione `assistant:` di config/company.example.yaml."""
import os
import re
import sys
import unittest

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "tools", "osctl"))

from lib.config import load_yaml  # noqa: E402

EXAMPLE = os.path.join(ROOT, "config", "company.example.yaml")


class AssistantConfigTest(unittest.TestCase):
    def setUp(self):
        self.a = load_yaml(EXAMPLE)["assistant"]

    def test_defaults(self):
        self.assertEqual(self.a["supervisor"], "ceo")
        self.assertEqual(self.a["voice"], "normal")
        self.assertEqual(self.a["judge"], "ask")
        self.assertIs(self.a["role_marker"], False)
        self.assertEqual(self.a["context_sources"], [])
        self.assertEqual(self.a["transparency"]["extra_fields"], [])

    def test_models(self):
        self.assertEqual(sorted(self.a["models"]), ["critical", "lookup", "routine"])
        for v in self.a["models"].values():
            self.assertTrue(v)

    def test_every_key_has_a_comment(self):
        lines = open(EXAMPLE, encoding="utf-8").read().splitlines()
        start = lines.index("assistant:")
        prev_comment = False
        checked = 0
        for line in lines[start + 1:]:
            if line and not line.startswith(" "):
                break
            s = line.strip()
            if s.startswith("#"):
                prev_comment = True
                continue
            m = re.match(r"([a-z_]+):", s)
            if m:
                self.assertTrue(prev_comment or " #" in line, f"manca il commento: {s}")
                checked += 1
            if s:
                prev_comment = prev_comment and not m
        self.assertGreaterEqual(checked, 10)  # 3 + 3 modelli + 2 + 2 contenitori

    def test_judge_comment_lists_values_and_default(self):
        lines = open(EXAMPLE, encoding="utf-8").read().splitlines()
        line = next(l for l in lines if re.match(r"\s+judge:", l))
        self.assertIn("ask | always | off", line)
        self.assertIn("default", line)

    def test_no_real_sources_or_personal_paths(self):
        text = open(EXAMPLE, encoding="utf-8").read().split("\nassistant:")[1]
        self.assertNotRegex(text, r"/(Users|home)/|~/")
        self.assertNotRegex(text, r"https?://")


if __name__ == "__main__":
    unittest.main()
