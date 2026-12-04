"""Selftest di `scripts/audit/agent-check.py`: riga di base, mappa degli agenti, vecchi nomi."""

import os
import shutil
import subprocess
import sys
import tempfile
import unittest

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
CHECK = os.path.join(ROOT, "scripts", "audit", "agent-check.py")


def write(root, rel, text):
    p = os.path.join(root, rel)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, "w", encoding="utf-8", newline="") as f:
        f.write(text)


def read(root, rel):
    with open(os.path.join(root, rel), encoding="utf-8") as f:
        return f.read()


def git(root, *args):
    subprocess.run(["git", "-C", root, *args], check=True, capture_output=True)


def run(root, *args):
    return subprocess.run([sys.executable, CHECK, "--root", root, *args], capture_output=True,
                          text=True)


def agent_md(title, line, lang="it"):
    sec = "Identità e missione" if lang == "it" else "Identity and mission"
    return f"# {title}\n\n{line}\n\n## {sec}\n\nTesto.\n"


class Base(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, self.tmp, True)
        git(self.tmp, "init", "-q")
        for s in ("context-search", "alfa-skill"):
            write(self.tmp, f"os/skills/{s}/SKILL.md", "# s\n")
        write(self.tmp, "tools/core/RENAMES", "vecchia-skill alfa-skill\n")
        write(self.tmp, "tools/core/RENAMES-AGENTS", "# mappa\nvecchio-agente ag\n")
        self.put_agent("ag", "context-search, alfa-skill")
        self.commit()

    def put_agent(self, slug, items, it=None, en=None):
        write(self.tmp, f"os/agents/{slug}/AGENT.md",
              it if it is not None else agent_md("Agente", f"**Skill di base:** {items}"))
        write(self.tmp, f"os/agents/{slug}/AGENT.en.md",
              en if en is not None else agent_md("Agent", f"**Base skills:** {items}", "en"))

    def commit(self):
        git(self.tmp, "add", "-A")
        git(self.tmp, "-c", "user.email=t@example.com", "-c", "user.name=t", "commit", "-q",
            "-m", "x", "--allow-empty")

    def expect_fail(self, needle, *args):
        r = run(self.tmp, *args)
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        self.assertIn(needle, r.stderr)
        return r


class TestBase(Base):
    def test_clean_repo_passes(self):
        r = run(self.tmp)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)

    def test_missing_base_line_c4a(self):
        write(self.tmp, "os/agents/ag/AGENT.md", "# Agente\n\n## Identità e missione\n\nTesto.\n")
        self.expect_fail("os/agents/ag/AGENT.md", "--base")

    def test_missing_context_search_c4b(self):
        self.put_agent("ag", "alfa-skill")
        self.expect_fail("os/agents/ag/AGENT.md", "--base")

    def test_nonexistent_skill_in_en_c4c(self):
        self.put_agent("ag", "context-search, alfa-skill",
                       en=agent_md("Agent", "**Base skills:** context-search, alfa-skill, "
                                            "nonexistent-skill", "en"))
        r = self.expect_fail("os/agents/ag/AGENT.en.md", "--base")
        self.assertIn("nonexistent-skill", r.stderr)

    def test_old_skill_name_rejected_even_if_mapped_c4d(self):
        self.put_agent("ag", "vecchia-skill, alfa-skill")
        write(self.tmp, "os/skills/vecchia-skill/SKILL.md", "# resta come cartella\n")
        r = self.expect_fail("vecchia-skill", "--base")
        self.assertIn("vecchio nome di skill", r.stderr)

    def test_new_agent_with_title_and_no_line_c4e(self):
        write(self.tmp, "os/agents/demo/AGENT.md", "# Demo\n")
        write(self.tmp, "os/agents/demo/AGENT.en.md", "# Demo\n")
        self.expect_fail("os/agents/demo/AGENT.md", "--base")

    def test_context_search_not_first(self):
        self.put_agent("ag", "alfa-skill, context-search")
        self.expect_fail("primo elemento", "--base")

    def test_duplicate(self):
        self.put_agent("ag", "context-search, alfa-skill, alfa-skill")
        self.expect_fail("più volte", "--base")

    def test_line_not_right_under_title(self):
        write(self.tmp, "os/agents/ag/AGENT.md",
              "# Agente\n\nUn paragrafo in mezzo.\n\n**Skill di base:** context-search, alfa-skill\n")
        self.expect_fail("os/agents/ag/AGENT.md", "--base")

    def test_it_and_en_differ(self):
        self.put_agent("ag", "context-search, alfa-skill",
                       en=agent_md("Agent", "**Base skills:** context-search", "en"))
        self.expect_fail("differisce", "--base")

    def test_missing_en_file(self):
        os.remove(os.path.join(self.tmp, "os/agents/ag/AGENT.en.md"))
        self.expect_fail("os/agents/ag/AGENT.en.md", "--base")

    def test_agent_option_limits_base_check(self):
        write(self.tmp, "os/agents/rotto/AGENT.md", "# Rotto\n")
        write(self.tmp, "os/agents/rotto/AGENT.en.md", "# Broken\n")
        self.assertEqual(run(self.tmp, "--base", "--agent", "ag").returncode, 0)
        self.expect_fail("os/agents/rotto", "--base", "--agent", "rotto")
        self.expect_fail("os/agents/rotto", "--base")


class TestRenames(Base):
    def test_clean_passes(self):
        self.assertEqual(run(self.tmp, "--renames").returncode, 0)

    def test_old_key_still_a_folder(self):
        self.put_agent("vecchio-agente", "context-search")
        self.expect_fail("vecchio-agente", "--renames")

    def test_new_name_not_a_folder(self):
        write(self.tmp, "tools/core/RENAMES-AGENTS", "vecchio-agente assente\n")
        self.expect_fail("assente", "--renames")

    def test_chain(self):
        write(self.tmp, "tools/core/RENAMES-AGENTS", "vecchio-agente ag\nag altro\n")
        self.expect_fail("catena", "--renames")

    def test_old_name_references_reported_with_file_and_line(self):
        for label, text in (("path", "vedi os/agents/vecchio-agente/AGENT.md\n"),
                            ("slug", "scrivi `[vecchio-agente]` nel commit\n"),
                            ("token", "lo fa vecchio-agente da solo\n")):
            with self.subTest(label):
                write(self.tmp, "docs/nota.md", "ok\n" + text)
                self.commit()
                r = self.expect_fail("docs/nota.md:2", "--renames")
                self.assertIn("vecchio-agente", r.stderr)
                os.remove(os.path.join(self.tmp, "docs/nota.md"))
                self.commit()

    def test_slash_command_reference(self):
        write(self.tmp, "docs/nota.md", "usa /vecchio qui\n")
        write(self.tmp, "tools/core/RENAMES-AGENTS", "vecchio ag\n")
        self.commit()
        self.expect_fail("docs/nota.md:1", "--renames")

    def test_exempt_places_ignored(self):
        text = "vedi os/agents/vecchio-agente/AGENT.md e `[vecchio-agente]`, vecchio-agente\n"
        write(self.tmp, "system/CHANGELOG.md", text)
        write(self.tmp, "system/wiki/pagina.md", text)
        write(self.tmp, ".astrocode/nota.md", text)
        write(self.tmp, "tools/core/RENAMES-AGENTS", "# vecchio-agente ag\nvecchio-agente ag\n")
        self.commit()
        r = run(self.tmp, "--renames")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)

    def test_renames_option_skips_base(self):
        write(self.tmp, "os/agents/rotto/AGENT.md", "# Rotto\n")
        write(self.tmp, "os/agents/rotto/AGENT.en.md", "# Broken\n")
        self.assertEqual(run(self.tmp, "--renames").returncode, 0)
        self.expect_fail("os/agents/rotto", "--base")


if __name__ == "__main__":
    unittest.main()
