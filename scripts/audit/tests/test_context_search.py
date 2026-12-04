"""Test della skill context-search: frontmatter IT/EN e comando di ricerca che gira davvero."""
import os
import re
import shlex
import subprocess
import unittest

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
SKILL_DIR = os.path.join(ROOT, "os", "skills", "context-search")


def read(name):
    with open(os.path.join(SKILL_DIR, name), encoding="utf-8") as f:
        return f.read()


def frontmatter(text):
    m = re.match(r"---\n(.*?)\n---\n", text, re.S)
    assert m, "frontmatter mancante"
    out = {}
    for line in m.group(1).splitlines():
        k, _, v = line.partition(":")
        out[k.strip()] = v.strip()
    return out


class ContextSearchTest(unittest.TestCase):
    def test_frontmatter_both_languages(self):
        for name in ("SKILL.md", "SKILL.en.md"):
            fm = frontmatter(read(name))
            self.assertEqual(sorted(fm), ["ambito", "description", "name"], name)
            self.assertEqual(fm["name"], "context-search", name)
            desc = fm["description"]
            self.assertTrue(desc.startswith('"IT: ') and desc.endswith('"'), name)
            self.assertEqual(desc.count(" EN: "), 1, name)
            self.assertLessEqual(len(desc) - 2, 1024, name)
            self.assertEqual(fm["ambito"], "sistema", name)

    def test_search_command_runs_on_repo(self):
        for name in ("SKILL.md", "SKILL.en.md"):
            blocks = re.findall(r"```[a-z]*\n(.*?)```", read(name), re.S)
            block = next(b for b in blocks if "rag-search.py" in b)
            line = next(l for l in block.splitlines() if "rag-search.py" in l)
            argv = shlex.split(line.replace("<domanda>", "agenti").replace("<question>", "agenti"))
            argv[0] = "python3"
            p = subprocess.run(argv, cwd=ROOT, capture_output=True, text=True, timeout=120)
            self.assertEqual(p.returncode, 0, p.stderr)
            self.assertRegex(p.stdout, r"(os|zones|company|system|config)/\S+\.md", name)

    def test_steps_present(self):
        for name in ("SKILL.md", "SKILL.en.md"):
            text = read(name)
            self.assertIn("assistant.context_sources", text, name)
            self.assertIn("`RAG`", text, name)


if __name__ == "__main__":
    unittest.main()
