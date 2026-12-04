"""Selftest di `tools/core/skills-index.py`: sezioni per ambito, lingue, locali, --check."""

import importlib.util
import os
import shutil
import subprocess
import sys
import tempfile
import unittest

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
SCRIPT = os.path.join(ROOT, "tools", "core", "skills-index.py")


def load():
    spec = importlib.util.spec_from_file_location("skills_index_mod", SCRIPT)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def write(root, rel, text):
    p = os.path.join(root, rel)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, "w", encoding="utf-8", newline="") as f:
        f.write(text)


def skill(root, base, name, ambito, it="Fa una cosa", en="Does a thing"):
    write(root, f"{base}/{name}/SKILL.md",
          f'---\nname: {name}\ndescription: "IT: {it}: quando serve. EN: {en}: when needed."\n'
          f"ambito: {ambito}\n---\n# {name}\n")


def run(root, *args):
    return subprocess.run([sys.executable, SCRIPT, "--root", root, *args], capture_output=True, text=True)


def read(root, rel):
    with open(os.path.join(root, rel), encoding="utf-8") as f:
        return f.read()


class TestIndex(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, self.tmp, True)
        skill(self.tmp, "os/skills", "zeta", "finanza", "Soldi", "Money")
        skill(self.tmp, "os/skills", "alfa", "finanza", "Altri soldi", "More money")
        skill(self.tmp, "os/skills", "beta", "scrittura", "Testi", "Texts")
        skill(self.tmp, "os/local/skills", "mia", "strumenti", "Locale", "Local one")

    def test_sections_order_languages_and_local_mark(self):
        self.assertEqual(run(self.tmp).returncode, 0)
        it, en = read(self.tmp, "os/skills/SKILLS.md"), read(self.tmp, "os/skills/SKILLS.en.md")
        self.assertLess(it.index("## scrittura"), it.index("## finanza"))
        self.assertLess(it.index("## finanza"), it.index("## strumenti"))
        self.assertLess(it.index("**alfa**"), it.index("**zeta**"))
        for name in ("alfa", "zeta", "beta", "mia"):
            self.assertEqual(it.count(f"**{name}**"), 1)
            self.assertEqual(en.count(f"**{name}**"), 1)
        self.assertIn("Soldi: quando serve.", it)
        self.assertNotIn("Money", it)
        self.assertIn("Money: when needed.", en)
        self.assertNotIn("Soldi", en)
        self.assertIn("**mia** (locale) — `os/local/skills/mia/SKILL.md`", it)
        self.assertIn("**mia** (local)", en)

    def test_en_index_links_english_twin(self):
        run(self.tmp)
        it, en = read(self.tmp, "os/skills/SKILLS.md"), read(self.tmp, "os/skills/SKILLS.en.md")
        self.assertIn("`os/skills/alfa/SKILL.md`", it)
        self.assertNotIn("SKILL.en.md", it)
        self.assertIn("`os/skills/alfa/SKILL.en.md`", en)
        self.assertIn("`os/local/skills/mia/SKILL.en.md`", en)
        self.assertNotIn("/SKILL.md`", en)
        self.assertIn("non editare a mano", it)
        self.assertIn("do not edit by hand", en)

    def test_deterministic(self):
        run(self.tmp)
        a = (read(self.tmp, "os/skills/SKILLS.md"), read(self.tmp, "os/skills/SKILLS.en.md"))
        run(self.tmp)
        b = (read(self.tmp, "os/skills/SKILLS.md"), read(self.tmp, "os/skills/SKILLS.en.md"))
        self.assertEqual(a, b)

    def test_check(self):
        self.assertEqual(run(self.tmp, "--check").returncode, 1)
        run(self.tmp)
        self.assertEqual(run(self.tmp, "--check").returncode, 0)
        skill(self.tmp, "os/skills", "beta", "scrittura", "Testi nuovi", "Texts")
        r = run(self.tmp, "--check")
        self.assertEqual(r.returncode, 1)
        self.assertIn("SKILLS.md", r.stderr)
        run(self.tmp)
        skill(self.tmp, "os/skills", "gamma", "vendite")
        r = run(self.tmp, "--check")
        self.assertEqual(r.returncode, 1)
        self.assertIn("SKILLS", r.stderr)
        run(self.tmp)
        self.assertEqual(run(self.tmp, "--check").returncode, 0)

    def test_skill_without_frontmatter_goes_to_fix_section(self):
        write(self.tmp, "os/skills/rotta/SKILL.md", "# Rotta\nSenza frontmatter\n")
        r = run(self.tmp)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        it = read(self.tmp, "os/skills/SKILLS.md")
        self.assertIn("## Da sistemare", it)
        self.assertEqual(it.count("**rotta**"), 1)
        self.assertIn("## To fix", read(self.tmp, "os/skills/SKILLS.en.md"))

    def test_parse_frontmatter_quoted_colon(self):
        mod = load()
        text = '---\nname: x\ndescription: "IT: uno: due. EN: one: two."\nambito: sistema\n---\ncorpo\n'
        fm = mod.parse_frontmatter(text)
        self.assertEqual(fm["description"], "IT: uno: due. EN: one: two.")
        self.assertEqual(fm["name"], "x")
        self.assertIsNone(mod.parse_frontmatter("# niente\n"))

    @unittest.skipUnless(importlib.util.find_spec("yaml"), "PyYAML assente")
    def test_matches_yaml_safe_load(self):
        import yaml
        mod = load()
        text = '---\nname: x\ndescription: "IT: a: b. EN: c: d."\nambito: sistema\n---\n'
        self.assertEqual(mod.parse_frontmatter(text), yaml.safe_load(text.split("---\n")[1]))


if __name__ == "__main__":
    unittest.main()
