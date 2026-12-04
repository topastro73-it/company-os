"""Selftest di `tools/core/agents-index.py`: indice generato, deterministico, controllato."""

import os
import shutil
import subprocess
import sys
import tempfile
import unittest

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
SCRIPT = os.path.join(ROOT, "tools", "core", "agents-index.py")
H = "0" * 64


def write(root, rel, text):
    p = os.path.join(root, rel)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, "w", encoding="utf-8", newline="") as f:
        f.write(text)
    return p


def rd(root, rel):
    with open(os.path.join(root, rel), encoding="utf-8") as f:
        return f.read()


def run(root, *args):
    return subprocess.run([sys.executable, SCRIPT, "--root", root, *args], capture_output=True,
                          text=True)


class TestAgentsIndex(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, self.tmp, True)
        r = self.tmp
        write(r, "os/agents/alfa/AGENT.md",
              "# Agente Alfa\n\n**Skill di base:** context-search, sales-skill\n\n"
              "## Identità e missione\n\nSei l'agente Alfa (a | b). Fai cose strane.\n")
        write(r, "os/agents/alfa/AGENT.en.md",
              "# Alpha Agent\n\n**Base skills:** context-search, sales-skill\n\n"
              "## Identity and mission\n\nYou are the Alpha agent. You do things.\n")
        write(r, "os/agents/alfa/commands/uno.md", "# uno\n")
        write(r, "os/agents/alfa/commands/uno.en.md", "# one\n")
        write(r, "os/agents/alfa/commands/due.md", "# due\n")
        write(r, "os/agents/beta/AGENT.md",
              "# Agente Beta\n\n**Skill di base:** context-search\n\n"
              "## Identità e missione\n\nSei Beta.\n")
        write(r, "os/agents/beta/AGENT.en.md",
              "# Beta Agent\n\n**Base skills:** context-search\n\n"
              "## Identity and mission\n\nYou are Beta.\n")
        write(r, "os/agents/senzariga/AGENT.md",
              "# Agente Senzariga\n\n## Identità e missione\n\nSei senza riga.\n")
        write(r, "os/agents/senzariga/AGENT.en.md",
              "# Agent Noline\n\n## Identity and mission\n\nYou have no line.\n")
        write(r, "os/local/agents/gamma/AGENT.md",
              "# Agente Gamma\n\n**Skill di base:** context-search\n\n"
              "## Identità e missione\n\nSei locale.\n")
        write(r, "tools/core/MANIFEST",
              "# version 1.0.0\n"
              f"{H}  os/agents/alfa/AGENT.md\n{H}  os/agents/beta/AGENT.md\n")

    def gen(self):
        r = run(self.tmp)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)

    def test_every_agent_once_with_language_data(self):
        self.gen()
        it, en = rd(self.tmp, "os/agents/AGENTS.md"), rd(self.tmp, "os/agents/AGENTS.en.md")
        for slug in ("alfa", "beta", "senzariga", "gamma"):
            self.assertEqual(it.count(f"| `{slug}` |"), 1, slug)
            self.assertEqual(en.count(f"| `{slug}` |"), 1, slug)
        self.assertIn("Sei l'agente Alfa (a \\| b).", it)
        self.assertNotIn("Fai cose", it)
        self.assertIn("\\|", it)
        self.assertIn("You are the Alpha agent.", en)
        self.assertNotIn("Sei l'agente Alfa", en)
        self.assertIn("`due` · `uno`", it)
        self.assertNotIn("`one`", en)
        self.assertIn("context-search, sales-skill", it)
        self.assertIn("context-search, sales-skill", en)

    def test_mission_does_not_stop_at_abbreviations(self):
        write(self.tmp, "os/agents/delta/AGENT.md",
              "# Agente Delta\n\n## Identità e missione\n\nGestisci cose (es. una, ecc. altre). "
              "Seconda frase.\n")
        write(self.tmp, "os/agents/delta/AGENT.en.md",
              "# Delta Agent\n\n## Identity and mission\n\nYou handle things (e.g. one, i.e. "
              "two, etc. more). Second sentence.\n")
        self.gen()
        it, en = rd(self.tmp, "os/agents/AGENTS.md"), rd(self.tmp, "os/agents/AGENTS.en.md")
        self.assertIn("Gestisci cose (es. una, ecc. altre).", it)
        self.assertNotIn("Seconda frase", it)
        self.assertIn("You handle things (e.g. one, i.e. two, etc. more).", en)
        self.assertNotIn("Second sentence", en)

    def test_local_agents_marked_and_missing_base_line_dash(self):
        self.gen()
        it, en = rd(self.tmp, "os/agents/AGENTS.md"), rd(self.tmp, "os/agents/AGENTS.en.md")
        row = [ln for ln in it.splitlines() if "`gamma`" in ln][0]
        self.assertIn("(locale)", row)
        self.assertIn("(local)", [ln for ln in en.splitlines() if "`gamma`" in ln][0])
        self.assertIn("(IT only)", [ln for ln in en.splitlines() if "`gamma`" in ln][0])
        self.assertNotIn("(locale)", [ln for ln in it.splitlines() if "`alfa`" in ln][0])
        row = [ln for ln in it.splitlines() if "`senzariga`" in ln][0]
        self.assertIn("(locale)", row)  # non è nel MANIFEST
        self.assertIn("| — |", row)

    def test_two_runs_identical(self):
        self.gen()
        a = (rd(self.tmp, "os/agents/AGENTS.md"), rd(self.tmp, "os/agents/AGENTS.en.md"))
        self.gen()
        self.assertEqual(a, (rd(self.tmp, "os/agents/AGENTS.md"),
                             rd(self.tmp, "os/agents/AGENTS.en.md")))

    def test_check_detects_staleness(self):
        self.gen()
        self.assertEqual(run(self.tmp, "--check").returncode, 0)
        cases = {
            "missione": lambda: write(self.tmp, "os/agents/beta/AGENT.md",
                                      "# Agente Beta\n\n**Skill di base:** context-search\n\n"
                                      "## Identità e missione\n\nSei Beta, cambiato.\n"),
            "riga": lambda: write(self.tmp, "os/agents/beta/AGENT.md",
                                  "# Agente Beta\n\n**Skill di base:** context-search, x\n\n"
                                  "## Identità e missione\n\nSei Beta.\n"),
            "nuovo": lambda: write(self.tmp, "os/agents/delta/AGENT.md", "# Delta\n"),
        }
        for label, mutate in cases.items():
            with self.subTest(label):
                self.gen()
                mutate()
                r = run(self.tmp, "--check")
                self.assertEqual(r.returncode, 1, label)
                self.assertIn("os/agents/AGENTS.md", r.stderr)
                shutil.rmtree(os.path.join(self.tmp, "os/agents/delta"), True)

    def test_agent_without_h1_does_not_fail(self):
        write(self.tmp, "os/agents/rotto/AGENT.md", "solo testo, nessun titolo\n")
        self.gen()
        row = [ln for ln in rd(self.tmp, "os/agents/AGENTS.md").splitlines() if "`rotto`" in ln][0]
        self.assertIn("| — |", row)

    def test_manifest_unchanged_by_index(self):
        before = rd(self.tmp, "tools/core/MANIFEST")
        self.gen()
        self.assertEqual(rd(self.tmp, "tools/core/MANIFEST"), before)


if __name__ == "__main__":
    unittest.main()
