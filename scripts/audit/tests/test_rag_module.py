"""Aggancia i test del modulo RAG (tools/rag/tests/) alla discovery di scripts/audit/tests e
controlla il cablaggio del template: profilo master e regole di .gitignore."""
import os
import subprocess
import sys
import unittest

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
RAG_TESTS = os.path.join(ROOT, "tools", "rag", "tests")
if os.path.join(ROOT, "tools") not in sys.path:
    sys.path.insert(0, os.path.join(ROOT, "tools"))


def load_tests(loader, tests, pattern):
    """Protocollo load_tests: `discover -s scripts/audit/tests` esegue anche i test del modulo."""
    tests.addTests(loader.discover(RAG_TESTS, pattern="test_rag.py", top_level_dir=ROOT))
    return tests


def check_ignore(path):
    """True se git ignora `path` (exit 0), False se no (exit 1)."""
    r = subprocess.run(["git", "check-ignore", "-q", path], cwd=ROOT)
    return r.returncode == 0


class TemplateWiringTest(unittest.TestCase):
    def test_profile_is_master_without_patterns(self):
        from rag.profile import load_profile
        profile = load_profile(ROOT)
        self.assertEqual(profile.repo, "company-os")
        self.assertTrue(profile.master)
        self.assertEqual(profile.data["restricted_prefixes"], [])
        self.assertEqual(profile.data["restricted_patterns"], [])

    def test_rag_index_ignored_local_variants_not(self):
        self.assertTrue(check_ignore("system/rag/x"))
        self.assertFalse(check_ignore("os/local/x.md"))


if __name__ == "__main__":
    unittest.main()
