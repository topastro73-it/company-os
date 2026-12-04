"""Test di tools/hooks/link-hook.py: collega il gancio in .claude/settings.json senza perdere nulla."""
import hashlib
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
HELPER = os.path.join(ROOT, "tools", "hooks", "link-hook.py")
EXPECTED = '"$CLAUDE_PROJECT_DIR"/tools/hooks/supervisor.sh'


class LinkHookTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, self.tmp, True)
        self.settings = os.path.join(self.tmp, ".claude", "settings.json")

    def run_helper(self):
        return subprocess.run([sys.executable, HELPER, "--root", self.tmp],
                              capture_output=True, text=True)

    def sha(self):
        with open(self.settings, "rb") as f:
            return hashlib.sha256(f.read()).hexdigest()

    def commands(self, data):
        return [h["command"] for e in data["hooks"]["UserPromptSubmit"] for h in e["hooks"]]

    def test_creates_file_with_one_hook(self):
        p = self.run_helper()
        self.assertEqual(p.returncode, 0, p.stderr)
        data = json.load(open(self.settings))
        self.assertEqual(self.commands(data), [EXPECTED])

    def test_second_run_is_identical(self):
        self.run_helper()
        first = self.sha()
        self.assertEqual(self.run_helper().returncode, 0)
        self.assertEqual(self.sha(), first)

    def test_merge_keeps_other_keys_and_hooks(self):
        os.makedirs(os.path.dirname(self.settings))
        other = {"type": "command", "command": "echo altro"}
        with open(self.settings, "w") as f:
            json.dump({"permissions": {"allow": ["Bash(ls)"]},
                       "hooks": {"UserPromptSubmit": [{"hooks": [other]}],
                                 "Stop": [{"hooks": [other]}]}}, f)
        for _ in range(2):
            self.assertEqual(self.run_helper().returncode, 0)
            data = json.load(open(self.settings))
            self.assertEqual(data["permissions"], {"allow": ["Bash(ls)"]})
            self.assertEqual(data["hooks"]["Stop"], [{"hooks": [other]}])
            self.assertEqual(self.commands(data), ["echo altro", EXPECTED])

    def test_invalid_json_fails_and_leaves_file(self):
        os.makedirs(os.path.dirname(self.settings))
        with open(self.settings, "w") as f:
            f.write("{ non json")
        before = self.sha()
        p = self.run_helper()
        self.assertNotEqual(p.returncode, 0)
        self.assertIn("JSON", p.stderr)
        self.assertEqual(self.sha(), before)

    def test_command_has_no_absolute_path(self):
        self.run_helper()
        for c in self.commands(json.load(open(self.settings))):
            self.assertNotIn(self.tmp, c)
            self.assertFalse(c.startswith("/"))


if __name__ == "__main__":
    unittest.main()
