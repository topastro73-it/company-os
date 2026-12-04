"""Selftest di `tools/hooks/link-skills.py`: link relativi, collisioni, copie, voci non proprie."""

import importlib.util
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from unittest import mock

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
SCRIPT = os.path.join(ROOT, "tools", "hooks", "link-skills.py")


def write(root, rel, text):
    p = os.path.join(root, rel)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, "w", encoding="utf-8", newline="") as f:
        f.write(text)
    return p


def skill(root, base, name, fm_name=None):
    write(root, f"{base}/{name}/SKILL.md",
          f'---\nname: {fm_name or name}\ndescription: "IT: x EN: y"\nambito: sistema\n---\n# {name} in {base}\n')


def run(root, *args):
    return subprocess.run([sys.executable, SCRIPT, "--root", root, *args], capture_output=True, text=True)


def read(p):
    with open(p, encoding="utf-8") as f:
        return f.read()


class LinkCase(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, self.tmp, True)
        skill(self.tmp, "os/skills", "a")
        skill(self.tmp, "os/skills", "b")
        skill(self.tmp, "os/local/skills", "c")
        skill(self.tmp, "os/local/skills", "b")  # collisione: vince la locale
        self.dest = os.path.join(self.tmp, ".claude", "skills")

    def listing(self):
        return sorted(os.listdir(self.dest))


class TestLinks(LinkCase):
    def test_first_run_links_with_relative_targets(self):
        r = run(self.tmp)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertEqual(self.listing(), ["a", "b", "c"])
        for n in "abc":
            p = os.path.join(self.dest, n)
            self.assertTrue(os.path.islink(p))
            self.assertFalse(os.path.isabs(os.readlink(p)))
            self.assertEqual(read(os.path.join(p, "SKILL.md")),
                             read(os.path.realpath(os.path.join(p, "SKILL.md"))))
        self.assertIn("b in os/local/skills", read(os.path.join(self.dest, "b", "SKILL.md")))
        self.assertEqual(os.readlink(os.path.join(self.dest, "b")), "../../os/local/skills/b")
        self.assertIn("vince la locale", r.stdout)
        self.assertNotIn(self.tmp, r.stdout)

    def test_second_run_is_stable_and_quiet(self):
        run(self.tmp)
        before = self.listing()
        r = run(self.tmp, "--quiet")
        self.assertEqual(r.returncode, 0)
        self.assertEqual(r.stdout, "")
        self.assertEqual(self.listing(), before)
        self.assertEqual(run(self.tmp).returncode, 0)

    def test_removed_source_leaves_no_broken_link(self):
        run(self.tmp)
        shutil.rmtree(os.path.join(self.tmp, "os/local/skills/c"))
        r = run(self.tmp)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertEqual(self.listing(), ["a", "b"])
        for n in os.listdir(self.dest):
            self.assertTrue(os.path.exists(os.path.join(self.dest, n)))

    def test_no_local_dir_is_fine(self):
        shutil.rmtree(os.path.join(self.tmp, "os/local"))
        r = run(self.tmp)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertEqual(self.listing(), ["a", "b"])

    def test_foreign_entries_untouched(self):
        os.makedirs(self.dest)
        write(self.dest, "mia/SKILL.md", "# mia\n")
        write(self.dest, "a", "un file con il nome di una skill\n")
        os.symlink("/nonexistent/xyz", os.path.join(self.dest, "rotto"))
        r = run(self.tmp)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertEqual(read(os.path.join(self.dest, "mia/SKILL.md")), "# mia\n")
        self.assertEqual(read(os.path.join(self.dest, "a")), "un file con il nome di una skill\n")
        self.assertTrue(os.path.islink(os.path.join(self.dest, "rotto")))
        self.assertIn(".claude/skills/a", r.stdout)

    def test_name_mismatch_is_not_linked_warns_and_check_fails(self):
        skill(self.tmp, "os/skills", "d", fm_name="altro")
        r = run(self.tmp)
        self.assertEqual(r.returncode, 0)
        self.assertIn("altro", r.stdout)
        self.assertIn("os/skills/d", r.stdout)
        self.assertNotIn("d", self.listing())
        self.assertFalse(os.path.lexists(os.path.join(self.dest, "d")))
        self.assertFalse(os.path.lexists(os.path.join(self.dest, "altro")))
        r = run(self.tmp, "--check")
        self.assertEqual(r.returncode, 1)
        self.assertIn("os/skills/d", r.stderr)

    def test_missing_skill_md_fails_check(self):
        os.makedirs(os.path.join(self.tmp, "os/skills/vuota"))
        self.assertEqual(run(self.tmp, "--check").returncode, 1)

    def test_check_writes_nothing(self):
        r = run(self.tmp, "--check")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertFalse(os.path.exists(os.path.join(self.tmp, ".claude")))
        self.assertIn("nuovo", r.stdout)


class TestCopy(LinkCase):
    def assert_copies(self):
        for n in "abc":
            p = os.path.join(self.dest, n)
            self.assertFalse(os.path.islink(p))
            self.assertTrue(os.path.isfile(os.path.join(p, ".company-os-skill")))
        self.assertIn("b in os/local/skills", read(os.path.join(self.dest, "b", "SKILL.md")))

    def test_copy_flag_updates_and_removes(self):
        r = run(self.tmp, "--copy")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assert_copies()
        self.assertEqual(read(os.path.join(self.dest, "a", "SKILL.md")),
                         read(os.path.join(self.tmp, "os/skills/a/SKILL.md")))
        self.assertEqual(run(self.tmp, "--copy", "--quiet").stdout, "")
        write(self.tmp, "os/skills/a/SKILL.md", "---\nname: a\n---\n# nuova\n")
        run(self.tmp, "--copy")
        self.assertIn("# nuova", read(os.path.join(self.dest, "a", "SKILL.md")))
        shutil.rmtree(os.path.join(self.tmp, "os/local/skills/c"))
        run(self.tmp, "--copy")
        self.assertEqual(self.listing(), ["a", "b"])

    def test_symlink_failure_falls_back_to_copy(self):
        spec = importlib.util.spec_from_file_location("link_skills_mod", SCRIPT)
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        with mock.patch.object(mod.os, "symlink", side_effect=OSError("no")):
            self.assertEqual(mod.run(self.tmp, False, False, True), 0)
        self.assert_copies()
        shutil.rmtree(os.path.join(self.tmp, "os/skills/a"))
        self.assertEqual(run(self.tmp, "--copy").returncode, 0)
        self.assertEqual(self.listing(), ["b", "c"])


if __name__ == "__main__":
    unittest.main()
