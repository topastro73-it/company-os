"""Test del gancio tools/hooks/supervisor.sh: ricorda sempre, non blocca mai, non usa la rete."""
import os
import shutil
import subprocess
import sys
import tempfile
import time
import unittest

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
HOOK = os.path.join(ROOT, "tools", "hooks", "supervisor.sh")
EVENT = '{"hook_event_name":"UserPromptSubmit","prompt":"ok"}'


@unittest.skipUnless(shutil.which("bash"), "bash non disponibile")
class SupervisorHookTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp()
        os.makedirs(os.path.join(self.tmp, "config"))
        self.addCleanup(shutil.rmtree, self.tmp, True)

    def cfg(self, content, mode="w"):
        path = os.path.join(self.tmp, "config", "company.yaml")
        with open(path, mode) as f:
            f.write(content)
        return path

    def run_hook(self, stdin=EVENT, env=None, prefix=None):
        e = dict(os.environ if env is None else env)
        e["CLAUDE_PROJECT_DIR"] = self.tmp
        cmd = (prefix or []) + ["bash", HOOK]
        t = time.time()
        p = subprocess.run(cmd, input=stdin.encode(), capture_output=True, env=e,
                           cwd=self.tmp, timeout=20)
        self.assertLess(time.time() - t, 2, "il gancio deve finire in meno di 2 secondi")
        out, err = p.stdout.decode(), p.stderr.decode()
        self.assertEqual(p.returncode, 0, err)
        self.assertEqual(err, "")
        self.assertNotIn('"block"', out)
        self.assertNotIn('"continue": false', out)
        return out

    def assertDefaults(self, out):
        self.assertIn("ceo", out)
        self.assertIn("context-search", out)
        self.assertIn("Skills", out)

    def test_executable_in_repo(self):
        self.assertTrue(os.access(HOOK, os.X_OK))

    def test_no_config(self):
        self.assertDefaults(self.run_hook())

    def test_config_without_section(self):
        self.cfg("company:\n  name: Demo\n")
        self.assertDefaults(self.run_hook())

    def test_supervisor_flow_form(self):
        self.cfg("assistant: {supervisor: coo}\n")
        out = self.run_hook()
        self.assertIn("coo", out)
        self.assertNotIn("ceo", out)

    def test_supervisor_block_form(self):
        self.cfg("company:\n  name: Demo\nassistant:\n  voice: normal\n  supervisor: coo\n")
        out = self.run_hook()
        self.assertIn('"coo"', out)
        self.assertNotIn("ceo", out)

    def test_language_en(self):
        self.cfg("language: en\n")
        out = self.run_hook()
        self.assertIn("Reminder", out)
        self.assertIn("context-search", out)
        self.assertNotIn("Promemoria", out)

    def test_language_it_default(self):
        self.assertIn("Promemoria", self.run_hook())

    def test_empty_config(self):
        self.cfg("")
        self.assertDefaults(self.run_hook())

    def test_broken_yaml(self):
        self.cfg("assistant: [unclosed\n  : : :\n\t- x")
        self.assertDefaults(self.run_hook())

    def test_broken_yaml_still_reads_supervisor(self):
        self.cfg("language: en\nbroken: [\nassistant:\n  supervisor: coo\n")
        out = self.run_hook()
        self.assertIn("coo", out)
        self.assertIn("Reminder", out)

    def test_binary_config(self):
        self.cfg(bytes(range(256)) * 4, mode="wb")
        self.assertDefaults(self.run_hook())

    @unittest.skipIf(hasattr(os, "geteuid") and os.geteuid() == 0, "root legge tutto")
    def test_unreadable_config(self):
        path = self.cfg("assistant: {supervisor: coo}\n")
        os.chmod(path, 0)
        self.addCleanup(os.chmod, path, 0o600)
        self.assertDefaults(self.run_hook())

    def test_invalid_slug(self):
        self.cfg('assistant:\n  supervisor: "Ceo; rm"\n')
        out = self.run_hook()
        self.assertDefaults(out)
        self.assertNotIn("; rm", out)
        self.assertNotIn("Ceo", out)

    def _no_yaml_env(self):
        shadow = os.path.join(self.tmp, "shadow")
        os.makedirs(shadow, exist_ok=True)
        with open(os.path.join(shadow, "yaml.py"), "w") as f:
            f.write("raise ImportError('yaml forzato assente')\n")
        e = dict(os.environ)
        e["PYTHONPATH"] = shadow
        return e

    def test_yaml_syntax_both_parsers(self):
        cases = [
            ("comment line in section", "assistant:\n# scelto dal board\n  supervisor: coo\n", "coo"),
            ("commented key first", "assistant:\n  # supervisor: cfo\n  supervisor: coo\n", "coo"),
            ("trailing comment", "assistant:\n  supervisor: coo # nota\n", "coo"),
            ("blank line in section", "assistant:\n  voice: x\n\n  supervisor: coo\n", "coo"),
            ("double quoted", 'assistant:\n  supervisor: "coo"\n', "coo"),
            ("single quoted", "assistant:\n  supervisor: 'coo'  # x\n", "coo"),
            ("block scalar folded", "assistant:\n  supervisor: >-\n    coo\n", "coo"),
            ("block scalar literal", "assistant:\n  supervisor: |\n    coo\n", "coo"),
            ("key outside section", "other:\n  supervisor: cfo\nassistant:\n  voice: x\n", "ceo"),
        ]
        for mode, env in (("yaml", None), ("fallback", self._no_yaml_env())):
            for name, content, want in cases:
                with self.subTest(mode=mode, case=name):
                    self.cfg(content)
                    out = self.run_hook(env=env)
                    self.assertIn('"%s"' % want, out)

    def test_fallback_ignores_nested_keys(self):
        # solo i figli diretti di assistant: valgono; assistant.models.supervisor no
        env = self._no_yaml_env()
        cases = [
            ("nested supervisor", "assistant:\n  models:\n    supervisor: coo\n    judge: always\n", "ceo", False),
            ("nested after direct", "assistant:\n  supervisor: cfo\n  models:\n    supervisor: coo\n", "cfo", False),
            ("nested before direct", "assistant:\n  models:\n    supervisor: coo\n  supervisor: cfo\n", "cfo", False),
            ("four-space direct", "assistant:\n    supervisor: cfo\n    models:\n        supervisor: coo\n", "cfo", False),
        ]
        for name, content, want, _ in cases:
            with self.subTest(case=name):
                self.cfg(content)
                out = self.run_hook(env=env)
                self.assertIn('"%s"' % want, out)
                self.assertNotIn("always run them", out)

    def test_language_syntax_both_parsers(self):
        cases = ["# c\nlanguage: en # nota\n", 'language: "en"\n', "language: >-\n  en\n"]
        for mode, env in (("yaml", None), ("fallback", self._no_yaml_env())):
            for content in cases:
                with self.subTest(mode=mode, content=content):
                    self.cfg(content)
                    self.assertIn("Reminder", self.run_hook(env=env))

    # --- assistant.judge (ADR-015): ask (default), always, off; mai bloccante
    def judge_out(self, content, lang="it", env=None):
        body = "language: %s\n" % lang
        if content is not None:
            body += "assistant:\n  supervisor: ceo\n%s" % content
        self.cfg(body)
        return self.run_hook(env=env)

    def test_judge_ask_reminder_it_en(self):
        for mode, env in (("yaml", None), ("fallback", self._no_yaml_env())):
            for lang, marker, bad in (("it", "se passarli", "Reminder"), ("en", "whether to run", "Promemoria")):
                with self.subTest(mode=mode, lang=lang):
                    out = self.judge_out("  judge: ask\n", lang, env)
                    self.assertIn("/judge check", out)
                    self.assertIn(marker, out)
                    self.assertNotIn(bad, out)
                    self.assertIn("context-search", out)

    def test_judge_default_is_ask(self):
        for lang in ("it", "en"):
            ask = self.judge_out("  judge: ask\n", lang)
            cases = {
                "key missing": self.judge_out("  voice: normal\n", lang),
                "invalid value": self.judge_out("  judge: maybe\n", lang),
                "no assistant section": self.judge_out(None, lang),
            }
            for name, out in cases.items():
                with self.subTest(lang=lang, case=name):
                    self.assertEqual(out, ask)
            self.cfg("")
            os.remove(os.path.join(self.tmp, "config", "company.yaml"))
            if lang == "it":
                self.assertEqual(self.run_hook(), self.judge_out("  judge: ask\n", "it"))
                os.remove(os.path.join(self.tmp, "config", "company.yaml"))
                self.assertIn("/judge check", self.run_hook())

    def test_judge_always_differs_from_ask(self):
        for mode, env in (("yaml", None), ("fallback", self._no_yaml_env())):
            for lang in ("it", "en"):
                with self.subTest(mode=mode, lang=lang):
                    always = self.judge_out("  judge: always\n", lang, env)
                    ask = self.judge_out("  judge: ask\n", lang, env)
                    self.assertIn("/judge check", always)
                    self.assertNotEqual(always, ask)
                    self.assertIn("always" if lang == "en" else "sempre", always)
                    self.assertIn("context-search", always)

    def test_judge_off_has_no_judge_text(self):
        # off senza virgolette e' un booleano false in YAML 1.1: deve valere comunque off
        for mode, env in (("yaml", None), ("fallback", self._no_yaml_env())):
            for lang in ("it", "en"):
                for raw in ("off", '"off"', "'off'", "Off", "false"):
                    with self.subTest(mode=mode, lang=lang, raw=raw):
                        out = self.judge_out("  judge: %s\n" % raw, lang, env)
                        self.assertNotIn("judge", out.lower())
                        self.assertIn("context-search", out)
                        self.assertIn("Skills", out)

    def test_judge_inline_flow_form(self):
        for mode, env in (("yaml", None), ("fallback", self._no_yaml_env())):
            with self.subTest(mode=mode):
                self.cfg("assistant: {supervisor: coo, judge: off}\n")
                self.assertNotIn("judge", self.run_hook(env=env).lower())
                self.cfg("assistant: {supervisor: coo, judge: always}\n")
                self.assertIn("/judge check", self.run_hook(env=env))

    def test_judge_trailing_comment(self):
        for mode, env in (("yaml", None), ("fallback", self._no_yaml_env())):
            with self.subTest(mode=mode):
                out = self.judge_out("  judge: off  # nessuna domanda\n", "en", env)
                self.assertNotIn("judge", out.lower())

    def test_empty_and_non_json_stdin(self):
        self.assertDefaults(self.run_hook(stdin=""))
        self.assertDefaults(self.run_hook(stdin="not json {"))

    def test_no_python3(self):
        self.cfg("assistant: {supervisor: coo}\n")
        bindir = os.path.join(self.tmp, "bin")
        os.makedirs(bindir)
        for name in ("bash", "cat", "sed", "dirname", "env", "printf"):
            src = shutil.which(name)
            if src:
                os.symlink(src, os.path.join(bindir, name))
        out = self.run_hook(env={"PATH": bindir})
        self.assertDefaults(out)

    def _sandbox_prefix(self):
        if sys.platform == "darwin" and shutil.which("sandbox-exec"):
            return ["sandbox-exec", "-p", "(version 1)(allow default)(deny network*)"]
        if shutil.which("unshare"):
            probe = subprocess.run(["unshare", "-rn", "true"], capture_output=True)
            if probe.returncode == 0:
                return ["unshare", "-rn"]
        return None

    def test_same_output_without_network(self):
        prefix = self._sandbox_prefix()
        if prefix is None:
            self.skipTest("nessuna sandbox di rete disponibile")
        probe = subprocess.run(prefix + ["true"], capture_output=True)
        if probe.returncode != 0:
            self.skipTest("sandbox di rete non utilizzabile")
        for content in (None, "assistant: {supervisor: coo}\n", "assistant: [broken\n\t:"):
            cfgfile = os.path.join(self.tmp, "config", "company.yaml")
            if os.path.exists(cfgfile):
                os.remove(cfgfile)
            if content is not None:
                self.cfg(content)
            self.assertEqual(self.run_hook(), self.run_hook(prefix=prefix))


if __name__ == "__main__":
    unittest.main()
