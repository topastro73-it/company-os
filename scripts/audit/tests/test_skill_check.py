"""Selftest di `scripts/audit/skill-check.py`: frontmatter, completezza, mappa e vecchi nomi."""

import os
import shutil
import subprocess
import sys
import tempfile
import unittest

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
SCRIPT = os.path.join(ROOT, "scripts", "audit", "skill-check.py")

IT = ("Questa skill serve per fare un lavoro di prova con il quale si controlla che il guardrail "
      "accetti una description completa, scritta con cura e lunga abbastanza da superare la soglia "
      "minima di caratteri richiesta per la parte italiana.")
EN = ("This skill is used for a test job with which the guardrail is checked to accept a complete "
      "description, written with care and long enough to pass the minimum threshold of characters "
      "required for the English part of the text.")


def desc(it=IT, en=EN):
    return f"IT: {it} EN: {en}"


def fm(name="demo", description=None, ambito="sistema"):
    lines = ["---"]
    if name is not None:
        lines.append(f"name: {name}")
    if description is not False:
        lines.append(f'description: "{description if description is not None else desc()}"')
    if ambito is not None:
        lines.append(f"ambito: {ambito}")
    lines.append("---")
    return "\n".join(lines) + "\n"


def write(root, rel, text):
    p = os.path.join(root, rel)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, "w", encoding="utf-8", newline="") as f:
        f.write(text)


def git(root, *args):
    subprocess.run(["git", "-C", root, *args], check=True, capture_output=True)


def run(root, *args):
    return subprocess.run([sys.executable, SCRIPT, "--root", root, *args], capture_output=True, text=True)


class Base(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, self.tmp, True)
        git(self.tmp, "init", "-q")
        self.put_skill("demo")
        self.commit()

    def put_skill(self, name, front=None, extra=None):
        front = front if front is not None else fm(name)
        write(self.tmp, f"os/skills/{name}/SKILL.md",
              front + "# Demo\n\nVedi `references/guida.md` e il comando `commands/fai.md`.\n")
        write(self.tmp, f"os/skills/{name}/SKILL.en.md",
              front + "# Demo\n\nSee `references/guida.md` and the command `commands/fai.md`.\n")
        for rel in ("references/guida.md", "references/guida.en.md", "commands/fai.md", "commands/fai.en.md"):
            write(self.tmp, f"os/skills/{name}/{rel}", "# x\n")

    def commit(self):
        git(self.tmp, "add", "-A")
        git(self.tmp, "-c", "user.email=t@example.com", "-c", "user.name=t", "commit", "-q",
            "-m", "x", "--allow-empty")

    def expect_fail(self, needle, *args):
        r = run(self.tmp, *args)
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        self.assertIn(needle, r.stderr)
        return r

    def corrupt_both(self, name, front):
        for f in ("SKILL.md", "SKILL.en.md"):
            p = os.path.join(self.tmp, f"os/skills/{name}/{f}")
            with open(p, encoding="utf-8") as fh:
                body = fh.read().split("---\n", 2)[2]
            write(self.tmp, f"os/skills/{name}/{f}", front + body)


class TestFrontmatter(Base):
    def test_clean_repo_passes(self):
        r = run(self.tmp)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)

    def test_description_cases_c3(self):
        long_it = IT + " " + "parola " * 80
        cases = {
            "1025": fm(description=desc(long_it, EN)),
            "no EN": fm(description="IT: " + IT),
            "no IT": fm(description="EN: " + EN),
            "absent": fm(description=False),
        }
        for label, front in cases.items():
            with self.subTest(label):
                self.corrupt_both("demo", front)
                self.expect_fail("demo", "--frontmatter")
        self.corrupt_both("demo", fm(description=desc("x" * 1010, EN)))
        self.expect_fail("caratteri", "--frontmatter")

    def test_language_heuristic_c3(self):
        en_with_per = ("This skill is used per seat and per project for a test job with which the "
                       "guardrail is checked to accept a complete description, written with care and "
                       "long enough to pass the minimum threshold of characters required for the text.")
        it_in_en = ("Questa skill serve per fare un lavoro di prova con il quale si controlla che il "
                    "guardrail accetti una description completa, scritta con cura e lunga abbastanza "
                    "da superare la soglia minima di caratteri richiesta per la parte inglese.")
        for label, front in (("IT half in English", fm(description=desc(en_with_per, EN))),
                             ("EN half in Italian", fm(description=desc(IT, it_in_en)))):
            with self.subTest(label):
                self.corrupt_both("demo", front)
                self.expect_fail("demo", "--frontmatter")
                self.assertIn("non sembra scritta", run(self.tmp, "--frontmatter").stderr)

    def test_real_repo_passes_c3(self):
        r = subprocess.run([sys.executable, SCRIPT, "--root", ROOT, "--frontmatter"],
                           capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)

    def test_ambito_cases_c4(self):
        for label, ambito in (("lista", "marketing"), ("assente", None), ("maiuscolo", "Vendite"),
                              ("vuoto", "")):
            with self.subTest(label):
                self.corrupt_both("demo", fm(ambito=ambito))
                self.expect_fail("demo", "--frontmatter")

    def test_name_mismatch(self):
        self.corrupt_both("demo", fm(name="altro"))
        self.expect_fail("diverso dalla cartella")

    def test_it_en_frontmatter_differ(self):
        write(self.tmp, "os/skills/demo/SKILL.en.md", fm(ambito="vendite") + "# x\n`references/guida.md` `commands/fai.md`\n")
        self.expect_fail("diverso da SKILL.md")

    def test_missing_en_twin(self):
        os.remove(os.path.join(self.tmp, "os/skills/demo/SKILL.en.md"))
        self.expect_fail("manca SKILL.en.md")

    def test_bad_names(self):
        for bad in ("Demo-Maiuscole", "a" * 65, "demo-claude", "demo-fatture"):
            with self.subTest(bad):
                self.put_skill(bad)
                self.expect_fail(bad[:20], "--frontmatter")
                shutil.rmtree(os.path.join(self.tmp, "os/skills", bad))

    def test_nested_skill_md(self):
        write(self.tmp, "os/skills/demo/references/sotto/SKILL.md", fm("sotto"))
        self.expect_fail("oltre il primo livello")

    def test_only_limits_frontmatter(self):
        self.put_skill("rotta", fm("rotta", ambito="marketing"))
        self.expect_fail("rotta", "--frontmatter")
        r = run(self.tmp, "--frontmatter", "--skill", "demo")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)

    def test_extra_key_rejected(self):
        self.corrupt_both("demo", fm().replace("ambito: sistema\n", "ambito: sistema\nstatus: attivo\n"))
        self.expect_fail("chiavi non ammesse")


class TestCompleteness(Base):
    def test_missing_reference(self):
        os.remove(os.path.join(self.tmp, "os/skills/demo/references/guida.md"))
        self.expect_fail("references/guida.md", "--frontmatter")

    def test_reference_relative_to_citing_file(self):
        # una cartella interna con i propri assets: la citazione e' relativa al file che cita
        write(self.tmp, "os/skills/demo/report/README.md", "# r\n\nIl logo e' in `assets/logo.png`.\n")
        write(self.tmp, "os/skills/demo/report/README.en.md", "# r\n\nThe logo is in `assets/logo.png`.\n")
        write(self.tmp, "os/skills/demo/report/assets/logo.png", "x")
        r = run(self.tmp, "--frontmatter")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        os.remove(os.path.join(self.tmp, "os/skills/demo/report/assets/logo.png"))
        self.expect_fail("assets/logo.png", "--frontmatter")

    def test_orphan_file(self):
        write(self.tmp, "os/skills/demo/commands/orfano.md", "# o\n")
        write(self.tmp, "os/skills/demo/commands/orfano.en.md", "# o\n")
        self.expect_fail("commands/orfano.md", "--frontmatter")

    def test_cited_by_name_without_extension(self):
        write(self.tmp, "os/skills/demo/commands/citato.md", "# c\n")
        write(self.tmp, "os/skills/demo/commands/citato.en.md", "# c\n")
        with open(os.path.join(self.tmp, "os/skills/demo/SKILL.md"), "a", encoding="utf-8") as f:
            f.write("Il comando citato serve.\n")
        r = run(self.tmp, "--frontmatter")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)


class TestRenames(Base):
    def setUp(self):
        super().setUp()
        self.put_skill("nuova-skill")
        write(self.tmp, "tools/core/RENAMES", "# c\nvecchia-skill nuova-skill\n")
        self.commit()

    def test_clean(self):
        r = run(self.tmp, "--renames")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)

    def test_key_still_a_folder(self):
        self.put_skill("vecchia-skill")
        self.expect_fail("vecchia-skill", "--renames")

    def test_value_missing(self):
        write(self.tmp, "tools/core/RENAMES", "vecchia-skill non-esiste\n")
        self.expect_fail("non-esiste", "--renames")

    def test_invalid_map(self):
        write(self.tmp, "tools/core/RENAMES", "a b\nb c\n")
        self.expect_fail("catena", "--renames")

    def test_old_name_in_tracked_file(self):
        write(self.tmp, "os/protocols/x.md", "vedi os/skills/vecchia-skill/SKILL.md\n")
        self.commit()
        r = self.expect_fail("os/protocols/x.md:1", "--renames")
        self.assertIn("vecchia-skill", r.stderr)

    def test_old_token_in_tracked_file(self):
        write(self.tmp, "zones/a.md", "linea\nusa la skill vecchia-skill qui\n")
        self.commit()
        self.expect_fail("zones/a.md:2", "--renames")

    def test_ignored_locations(self):
        for rel in ("system/CHANGELOG.md", "system/wiki/x.md", ".astrocode/y.md"):
            write(self.tmp, rel, "skills/vecchia-skill/ e vecchia-skill\n")
        self.commit()
        r = run(self.tmp, "--renames")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)

    def test_renames_skips_frontmatter(self):
        self.put_skill("rotta", fm("rotta", ambito="marketing"))
        self.commit()
        self.assertEqual(run(self.tmp, "--renames").returncode, 0)
        self.assertEqual(run(self.tmp, "--frontmatter").returncode, 1)


if __name__ == "__main__":
    unittest.main()
