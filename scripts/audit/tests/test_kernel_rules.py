"""Test strutturali del kernel: sezione di comportamento dell'assistente, IT ed EN allineati."""
import os
import re
import sys
import unittest

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "tools", "osctl"))
from lib.config import load_yaml  # noqa: E402

FIELDS = ["Model", "Agents", "Skills", "Context", "RAG", "Style"]


def read(rel):
    with open(os.path.join(ROOT, rel), encoding="utf-8") as f:
        return f.read()


IT = read("os/kernel/core.md")
EN = read("os/kernel/core.en.md")


def headings(text, prefix):
    return re.findall(r"^%s (.+)$" % prefix, text, re.M)


def numbered(text):
    return re.findall(r"^\d+\. \*\*", text, re.M)


def assistant_keys(text):
    return set(re.findall(r"assistant\.[a-z_]+(?:\.[a-z_]+)?", text))


def flatten(d, prefix=""):
    out = set()
    for k, v in d.items():
        out.add(prefix + k)
        if isinstance(v, dict):
            out |= flatten(v, prefix + k + ".")
    return out


class KernelRulesTest(unittest.TestCase):
    def test_same_structure(self):
        self.assertEqual(len(headings(IT, "##")), len(headings(EN, "##")))
        self.assertEqual(len(headings(IT, "###")), len(headings(EN, "###")))
        self.assertEqual(len(numbered(IT)), len(numbered(EN)))
        self.assertGreaterEqual(len(numbered(IT)), 11)

    def test_new_section_present_in_both(self):
        self.assertIn("Comportamento dell'assistente", headings(IT, "##"))
        self.assertIn("Assistant behaviour", headings(EN, "##"))

    def test_section_between_rules_and_commit_format(self):
        it = headings(IT, "##")
        en = headings(EN, "##")
        self.assertEqual(it.index("Comportamento dell'assistente"), it.index("Regole non negoziabili") + 1)
        self.assertEqual(it.index("Commit format"), it.index("Comportamento dell'assistente") + 1)
        self.assertEqual(en.index("Assistant behaviour"), en.index("Non-negotiable rules") + 1)
        self.assertEqual(en.index("Commit format"), en.index("Assistant behaviour") + 1)

    def test_transparency_line_fields_and_order(self):
        for name, text in (("it", IT), ("en", EN)):
            lines = [l for l in text.splitlines() if "Model:" in l and "Agents:" in l]
            self.assertTrue(lines, name)
            for line in lines:
                pos = [line.index(f + ":") for f in FIELDS]
                self.assertEqual(pos, sorted(pos), name)
                self.assertNotIn("Agents: none", line, name)
                self.assertIn("Skills:", line, name)

    def test_config_keys_match_and_exist(self):
        self.assertEqual(assistant_keys(IT), assistant_keys(EN))
        section = flatten(load_yaml(os.path.join(ROOT, "config", "company.example.yaml"))["assistant"])
        for key in assistant_keys(IT):
            self.assertIn(key[len("assistant."):], section, key)

    def test_judge_rule_in_both_languages(self):
        for name, text, heading, ask_words in (
            ("it", IT, "Numeri e fatti di stato", "chiede"),
            ("en", EN, "Numbers and status facts", "asks"),
        ):
            self.assertIn(heading, headings(text, "###"), name)
            body = text.split("### " + heading, 1)[1].split("\n### ", 1)[0]
            self.assertIn("/judge check", body, name)
            self.assertIn("assistant.judge", body, name)
            for value in ("`ask`", "`always`", "`off`"):
                self.assertIn(value, body, name)
            self.assertIn(ask_words, body.lower(), name)

    def test_judge_rule_after_context_search(self):
        for text, a, b in ((IT, "Ricerca nel contesto prima di rispondere", "Numeri e fatti di stato"),
                           (EN, "Context search before answering", "Numbers and status facts")):
            h = headings(text, "###")
            self.assertEqual(h.index(b), h.index(a) + 1)

    def test_no_ac_init_block_in_kernel(self):
        for text in (IT, EN):
            for h in ("The loop", "Rules that matter", "Invoking the commands"):
                self.assertNotIn(h, text)

    def test_no_pure_question_exception_granted(self):
        for text in (IT, EN):
            for m in re.finditer(r"domand[ae] pur[ae]|pure question", text, re.I):
                ctx = text[max(0, m.start() - 200): m.end() + 200].lower()
                self.assertTrue("non " in ctx or "no longer" in ctx or "not " in ctx, ctx)


if __name__ == "__main__":
    unittest.main()
