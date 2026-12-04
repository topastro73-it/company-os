"""Selftest di `tools/core/sync.py`: manifest, check, pull da cartella e da URL.

Costruisce in cartelle temporanee un master e istanze finte e lancia lo script vero via
subprocess. Contenuti fittizi, nessun dato reale.
"""

import hashlib
import http.server
import io
import os
import shutil
import stat
import subprocess
import sys
import tarfile
import tempfile
import threading
import unittest
from functools import partial

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
SYNC = os.path.join(ROOT, "tools", "core", "sync.py")

CORE_FILES = {
    "tools/core/sync.py": "# finto sync\n",
    "tools/rag/cli.py": "def main():\n    return 0\n",
    "tools/rag/README.md": "# RAG finto\n",
    "tools/rag/rag-index.py": "#!/usr/bin/env python3\nprint('index')\n",
    "os/agents/alfa/AGENT.md": "# Alfa\n",
    "os/agents/alfa/AGENT.en.md": "# Alpha\n",
    "os/agents/AGENTS.md": "# Indice con voci d'istanza\n",
    "os/skills/beta/SKILL.md": "# Beta\n",
    "os/skills/SKILLS.md": "# Indice skill\n",
    "os/protocols/p.md": "# Protocollo\n",
    "os/protocols/README.md": "# Indice protocolli\n",
    "os/kernel/core.md": "# Kernel comune\n",
    "os/kernel/core.en.md": "# Common kernel\n",
    "tools/hooks/supervisor.sh": "#!/usr/bin/env bash\nexit 0\n",
    "os/skills/context-search/SKILL.md": "# Ricerca contesto\n",
}
EXCLUDED = ("os/agents/AGENTS.md", "os/skills/SKILLS.md", "os/protocols/README.md")
EXEC = ("tools/rag/rag-index.py", "tools/core/sync.py", "tools/hooks/supervisor.sh")


def sha(path):
    with open(path, "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()


def rd(path):
    with open(path, encoding="utf-8") as f:
        return f.read()


def write(root, rel, text):
    p = os.path.join(root, rel)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, "w", encoding="utf-8", newline="") as f:
        f.write(text)
    return p


def git(root, *args):
    subprocess.run(["git", "-C", root, *args], check=True, capture_output=True)


def make_master(tmp, version="1.2.3"):
    m = os.path.join(tmp, "master")
    os.makedirs(m)
    git(m, "init", "-q")
    for rel, text in CORE_FILES.items():
        p = write(m, rel, text)
        if rel in EXEC:
            os.chmod(p, 0o755)
    write(m, "config/rag-profile.json", '{"master": true}\n')
    write(m, "system/CHANGELOG.md", f"# Changelog\n\n## [{version}] — feat: prova\n\n- x\n\n"
                                    "## [0.0.1] — feat: vecchia\n")
    write(m, "tools/rag/untracked.py", "x = 1\n")
    write(m, "tools/rag/__pycache__/cli.pyc", "bin")
    git(m, "add", "-A")
    git(m, "rm", "-q", "--cached", "tools/rag/untracked.py", "tools/rag/__pycache__/cli.pyc")
    return m


def make_instance(tmp, name="inst"):
    i = os.path.join(tmp, name)
    os.makedirs(i)
    git(i, "init", "-q")
    write(i, "CLAUDE.md", "# Istanza finta\nRegola propria.\n")
    return i


def run(root, *args, cwd=None):
    return subprocess.run([sys.executable, SYNC, "--root", root, *args], capture_output=True,
                          text=True, cwd=cwd)


def manifest_entries(root):
    out = {}
    with open(os.path.join(root, "tools/core/MANIFEST"), encoding="utf-8") as f:
        for line in f:
            if line.strip() and not line.startswith("#"):
                d, rel = line.split(None, 1)
                out[rel.strip()] = d
    return out


def snapshot_mtimes(root, prefixes=("tools", "os")):
    out = {}
    for pre in prefixes:
        for dp, _, fs in os.walk(os.path.join(root, pre)):
            for f in fs:
                p = os.path.join(dp, f)
                out[p] = os.stat(p).st_mtime_ns
    return out


class SyncCase(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, self.tmp, True)
        self.master = make_master(self.tmp)
        r = run(self.master, "--update-manifest")
        self.assertEqual(r.returncode, 0, r.stderr)

    def pulled(self, name="inst"):
        inst = make_instance(self.tmp, name)
        r = run(inst, "--from", self.master)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        return inst


class TestBinaryCore(unittest.TestCase):
    """Un binario con byte CRLF non viene normalizzato da `git add -A` con i .gitattributes del template."""

    def test_binary_survives_add_commit_clone(self):
        tmp = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, tmp, True)
        png = "os/skills/s/assets/logo.png"
        blob = b"\x89PNG\r\n\x1a\n\r\n\x00\r\nfine"
        master = make_master(tmp)
        os.makedirs(os.path.join(master, os.path.dirname(png)))
        with open(os.path.join(master, png), "wb") as f:
            f.write(blob)
        shutil.copy(os.path.join(ROOT, ".gitattributes"), os.path.join(master, ".gitattributes"))
        git(master, "add", "-A")
        self.assertEqual(run(master, "--update-manifest").returncode, 0)
        inst = make_instance(tmp)
        shutil.copy(os.path.join(ROOT, ".gitattributes"), os.path.join(inst, ".gitattributes"))
        r = run(inst, "--from", master)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        git(inst, "add", "-A")
        git(inst, "-c", "user.name=t", "-c", "user.email=t@example.com", "commit", "-q", "-m", "sync")
        clone = os.path.join(tmp, "clone")
        git(tmp, "clone", "-q", inst, clone)
        with open(os.path.join(clone, png), "rb") as f:
            self.assertEqual(f.read(), blob)
        r = run(clone, "--check")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)


class TestManifest(SyncCase):
    def test_1_update_manifest_lists_core_and_check_passes(self):
        entries = manifest_entries(self.master)
        self.assertEqual(set(entries), set(CORE_FILES) - set(EXCLUDED))
        for rel, digest in entries.items():
            self.assertEqual(digest, sha(os.path.join(self.master, rel)))
        text = rd(os.path.join(self.master, "tools/core/MANIFEST"))
        self.assertIn("# version 1.2.3", text)
        self.assertEqual(list(entries), sorted(entries))
        r = run(self.master, "--check")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)

    def test_2_new_changelog_entry_breaks_check_until_updated(self):
        p = os.path.join(self.master, "system/CHANGELOG.md")
        old = rd(p)
        with open(p, "w", encoding="utf-8") as f:
            f.write(old.replace("# Changelog\n", "# Changelog\n\n## [1.3.0] — feat: nuova\n", 1))
        r = run(self.master, "--check")
        self.assertEqual(r.returncode, 1)
        self.assertIn("1.3.0", r.stdout + r.stderr)
        self.assertEqual(run(self.master, "--update-manifest").returncode, 0)
        self.assertIn("# version 1.3.0",
                      rd(os.path.join(self.master, "tools/core/MANIFEST")))
        self.assertEqual(run(self.master, "--check").returncode, 0)

    def test_11_master_rules(self):
        inst = self.pulled()
        before = sha(os.path.join(inst, "tools/core/MANIFEST"))
        write(inst, "config/rag-profile.json", '{"master": false, "restricted_patterns": ["x"]}\n')
        r = run(inst, "--update-manifest")
        self.assertNotEqual(r.returncode, 0)
        self.assertEqual(sha(os.path.join(inst, "tools/core/MANIFEST")), before)
        before_m = sha(os.path.join(self.master, "tools/core/MANIFEST"))
        r = run(self.master, "--from", inst)
        self.assertNotEqual(r.returncode, 0)
        self.assertEqual(sha(os.path.join(self.master, "tools/core/MANIFEST")), before_m)

    def test_13_no_push_option(self):
        dest = os.path.join(self.tmp, "vuota")
        os.makedirs(dest)
        r = run(self.master, "--to", dest)
        self.assertNotEqual(r.returncode, 0)
        self.assertEqual(os.listdir(dest), [])
        h = run(self.master, "--help")
        self.assertEqual(h.returncode, 0)
        self.assertNotIn("--to", h.stdout)


class TestPull(SyncCase):
    def test_3_pull_into_empty_instance(self):
        inst = make_instance(self.tmp)
        before = sha(os.path.join(inst, "CLAUDE.md"))
        r = run(inst, "--from", self.master)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("1.2.3", r.stdout)
        for rel in manifest_entries(self.master):
            with open(os.path.join(self.master, rel), "rb") as a, \
                    open(os.path.join(inst, rel), "rb") as b:
                self.assertEqual(a.read(), b.read(), rel)
        self.assertEqual(sha(os.path.join(inst, "tools/core/MANIFEST")),
                         sha(os.path.join(self.master, "tools/core/MANIFEST")))
        self.assertEqual(run(inst, "--check").returncode, 0)
        self.assertEqual(sha(os.path.join(inst, "CLAUDE.md")), before)
        for rel in EXCLUDED:
            self.assertFalse(os.path.exists(os.path.join(inst, rel)))

    def test_4_second_pull_is_noop(self):
        inst = self.pulled()
        marks = snapshot_mtimes(inst)
        gh = os.path.join(self.tmp, "gh.txt")
        rep = os.path.join(self.tmp, "report.md")
        r = run(inst, "--from", self.master, "--github-output", gh, "--report", rep)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("nessun cambiamento", r.stdout)
        self.assertEqual(snapshot_mtimes(inst), marks)
        self.assertIn("changed=false", rd(gh))
        self.assertFalse(os.path.exists(rep))

    def test_5_old_instance_realigned(self):
        inst = self.pulled()
        with open(os.path.join(inst, "os/protocols/p.md"), "a") as f:
            f.write("riga a mano\n")
        os.remove(os.path.join(inst, "tools/rag/cli.py"))
        with open(os.path.join(inst, "tools/core/MANIFEST"), "a") as f:
            f.write("# alterato\n")
        gh = os.path.join(self.tmp, "gh.txt")
        rep = os.path.join(self.tmp, "report.md")
        r = run(inst, "--from", self.master, "--github-output", gh, "--report", rep)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("os/protocols/p.md", r.stdout)
        self.assertIn("tools/rag/cli.py", r.stdout)
        out = rd(gh)
        self.assertIn("changed=true", out)
        self.assertIn("version=1.2.3", out)
        body = rd(rep)
        self.assertIn("core v1.2.3", body)
        self.assertIn("os/protocols/p.md", body)
        self.assertEqual(run(inst, "--check").returncode, 0)

    def test_7_local_variants_and_config_untouched(self):
        inst = make_instance(self.tmp, "inst7")
        write(inst, "os/local/kernel/core.md", "variante locale\n")
        write(inst, "os/local/agents/alfa/AGENT.md", "variante agente\n")
        write(inst, "config/rag-profile.json", '{"master": false, "restricted_patterns": ["p"]}\n')
        write(inst, "config/company.yaml", "name: Finta\n")
        guarded = ["os/local/kernel/core.md", "os/local/agents/alfa/AGENT.md",
                   "config/rag-profile.json", "config/company.yaml", "CLAUDE.md"]
        before = {g: sha(os.path.join(inst, g)) for g in guarded}
        files_before = sorted(os.listdir(os.path.join(inst, "config")))
        r = run(inst, "--from", self.master)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual({g: sha(os.path.join(inst, g)) for g in guarded}, before)
        self.assertEqual(sorted(os.listdir(os.path.join(inst, "config"))), files_before)
        self.assertEqual(run(inst, "--check").returncode, 0)
        write(inst, "os/local/kernel/core.md", "variante modificata\n")
        self.assertEqual(run(inst, "--check").returncode, 0)
        write(inst, "os/agents/propria/AGENT.md", "agente d'istanza\n")
        r = run(inst, "--check")
        self.assertEqual(r.returncode, 0)
        self.assertIn("os/agents/propria/AGENT.md", r.stdout + r.stderr)

    def test_8_prune(self):
        inst = self.pulled("inst8")
        os.remove(os.path.join(self.master, "os/protocols/p.md"))
        git(self.master, "rm", "-q", "--cached", "os/protocols/p.md")
        write(self.master, "os/skills/gamma/SKILL.md", "# Gamma\n")
        git(self.master, "add", "-A")
        self.assertEqual(run(self.master, "--update-manifest").returncode, 0)
        r = run(inst, "--from", self.master)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertFalse(os.path.exists(os.path.join(inst, "os/protocols/p.md")))
        self.assertTrue(os.path.exists(os.path.join(inst, "os/skills/gamma/SKILL.md")))
        # modificato in locale: resta, con avviso
        inst2 = self.pulled("inst8b")
        with open(os.path.join(inst2, "os/skills/beta/SKILL.md"), "a") as f:
            f.write("mia nota\n")
        os.remove(os.path.join(self.master, "os/skills/beta/SKILL.md"))
        git(self.master, "rm", "-q", "--cached", "os/skills/beta/SKILL.md")
        self.assertEqual(run(self.master, "--update-manifest").returncode, 0)
        r = run(inst2, "--from", self.master)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertTrue(os.path.exists(os.path.join(inst2, "os/skills/beta/SKILL.md")))
        self.assertIn("os/skills/beta/SKILL.md", r.stdout + r.stderr)

    def test_conflict_reported(self):
        inst = make_instance(self.tmp, "inst-c")
        write(inst, "os/skills/beta/SKILL.md", "# Beta d'istanza\n")
        r = run(inst, "--from", self.master)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("conflitt", r.stdout)
        self.assertIn("os/skills/beta/SKILL.md", r.stdout)
        self.assertEqual(sha(os.path.join(inst, "os/skills/beta/SKILL.md")),
                         sha(os.path.join(self.master, "os/skills/beta/SKILL.md")))

    def test_9_dry_run_writes_nothing(self):
        inst = make_instance(self.tmp, "inst9")
        r = run(inst, "--from", self.master, "--dry-run")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("tools/rag/cli.py", r.stdout)
        self.assertFalse(os.path.exists(os.path.join(inst, "tools")))
        self.assertFalse(os.path.exists(os.path.join(inst, "os")))

    def test_12_downgrade(self):
        inst = self.pulled("inst12")
        old = os.path.join(self.tmp, "master-old")
        shutil.copytree(self.master, old)
        write(old, "system/CHANGELOG.md", "# Changelog\n\n## [1.0.0] — feat: vecchia\n")
        self.assertEqual(run(old, "--update-manifest").returncode, 0)
        before = sha(os.path.join(inst, "tools/core/MANIFEST"))
        r = run(inst, "--from", old)
        self.assertNotEqual(r.returncode, 0)
        self.assertEqual(sha(os.path.join(inst, "tools/core/MANIFEST")), before)
        r = run(inst, "--from", old, "--force")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("# version 1.0.0",
                      rd(os.path.join(inst, "tools/core/MANIFEST")))

    def test_15_exec_bit(self):
        inst = self.pulled("inst15")
        for rel in EXEC:
            self.assertTrue(os.stat(os.path.join(inst, rel)).st_mode & stat.S_IXUSR, rel)

    def test_16_exec_bit_restored_when_content_unchanged(self):
        inst = self.pulled("inst16")
        for rel in EXEC:
            p = os.path.join(inst, rel)
            os.chmod(p, 0o644)
        r = run(inst, "--from", self.master)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        for rel in EXEC:
            self.assertTrue(os.stat(os.path.join(inst, rel)).st_mode & stat.S_IXUSR, rel)
        # dry-run non tocca i permessi
        os.chmod(os.path.join(inst, EXEC[0]), 0o644)
        r = run(inst, "--from", self.master, "--dry-run")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertFalse(os.stat(os.path.join(inst, EXEC[0])).st_mode & stat.S_IXUSR)

    def test_17_no_renamed_header_without_moves(self):
        inst = make_instance(self.tmp, "inst17")
        rep = os.path.join(self.tmp, "rep17.md")
        r = run(inst, "--from", self.master, "--report", rep)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        for text in (r.stdout, rd(rep)):
            self.assertNotIn("rinominati", text)
            self.assertNotIn("Rinomini", text)
        r = run(inst, "--from", self.master)
        self.assertNotIn("rinominati", r.stdout)


class TestHooksRoot(SyncCase):
    def test_hook_pulled_checked_and_settings_untouched(self):
        inst = make_instance(self.tmp, "inst-hook")
        write(inst, ".claude/settings.json", '{"mia": 1}\n')
        before = sha(os.path.join(inst, ".claude/settings.json"))
        r = run(inst, "--from", self.master)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        hook = os.path.join(inst, "tools/hooks/supervisor.sh")
        self.assertEqual(sha(hook), sha(os.path.join(self.master, "tools/hooks/supervisor.sh")))
        self.assertTrue(os.stat(hook).st_mode & stat.S_IXUSR)
        self.assertTrue(os.path.exists(os.path.join(inst, "os/skills/context-search/SKILL.md")))
        self.assertEqual(run(inst, "--check").returncode, 0)
        self.assertEqual(sha(os.path.join(inst, ".claude/settings.json")), before)
        with open(hook, "a") as f:
            f.write("echo extra\n")
        r = run(inst, "--check")
        self.assertEqual(r.returncode, 1)
        self.assertIn("tools/hooks/supervisor.sh", r.stdout + r.stderr)
        self.assertEqual(run(inst, "--from", self.master).returncode, 0)
        self.assertEqual(sha(os.path.join(inst, ".claude/settings.json")), before)
        self.assertNotIn(".claude/", rd(os.path.join(inst, "tools/core/MANIFEST")))


class TestCheck(SyncCase):
    def test_6_check_detects_alterations(self):
        for rel, action in (("os/protocols/p.md", "append"), ("tools/rag/cli.py", "append"),
                            ("os/kernel/core.md", "append"), ("os/skills/beta/SKILL.md", "delete")):
            inst = self.pulled("i-" + rel.replace("/", "_"))
            p = os.path.join(inst, rel)
            if action == "append":
                with open(p, "a") as f:
                    f.write("riga in piu\n")
            else:
                os.remove(p)
            r = run(inst, "--check")
            self.assertEqual(r.returncode, 1, rel)
            self.assertIn(rel, r.stdout + r.stderr)
            self.assertEqual(run(inst, "--from", self.master).returncode, 0)
            self.assertEqual(run(inst, "--check").returncode, 0, rel)

    def test_6_old_file_new_manifest(self):
        inst = self.pulled("inst6b")
        write(inst, "os/protocols/p.md", "# Protocollo vecchio\n")
        r = run(inst, "--check")
        self.assertEqual(r.returncode, 1)
        self.assertIn("os/protocols/p.md", r.stdout + r.stderr)

    def test_check_without_manifest_fails(self):
        inst = make_instance(self.tmp, "vuota")
        self.assertEqual(run(inst, "--check").returncode, 1)

    def test_check_warns_when_claude_md_misses_kernel(self):
        inst = self.pulled("inst-w")
        r = run(inst, "--check")
        self.assertEqual(r.returncode, 0)
        self.assertIn("os/kernel/core.md", r.stdout + r.stderr)
        write(inst, "CLAUDE.md", "# Istanza\nVedi os/kernel/core.md\n")
        r = run(inst, "--check")
        self.assertNotIn("CLAUDE.md", r.stdout + r.stderr)


class TestRejectedSources(SyncCase):
    def forge(self, extra_lines):
        src = os.path.join(self.tmp, "forged")
        shutil.copytree(self.master, src, ignore=shutil.ignore_patterns(".git"))
        p = os.path.join(src, "tools/core/MANIFEST")
        with open(p, "a", encoding="utf-8") as f:
            for line in extra_lines:
                f.write(line + "\n")
        return src

    def test_10_bad_entries_rejected(self):
        digest = "0" * 64
        for bad in ("/abs/x", "../x", "config/x", "os/local/x", ".github/workflows/x.yml",
                    "os/agents/Alfa/AGENT.md"):
            shutil.rmtree(os.path.join(self.tmp, "forged"), True)
            src = self.forge([f"{digest}  {bad}"])
            inst = make_instance(self.tmp, "ibad")
            r = run(inst, "--from", src)
            self.assertEqual(r.returncode, 2, bad + r.stderr)
            self.assertIn(bad, r.stdout + r.stderr)
            self.assertFalse(os.path.exists(os.path.join(inst, "tools")), bad)
            self.assertFalse(os.path.exists(os.path.join(inst, "os")), bad)
            shutil.rmtree(inst)

    def test_16_hash_sentinel(self):
        src = os.path.join(self.tmp, "tampered")
        shutil.copytree(self.master, src, ignore=shutil.ignore_patterns(".git"))
        with open(os.path.join(src, "os/protocols/p.md"), "a") as f:
            f.write("alterato dopo il manifest\n")
        inst = make_instance(self.tmp, "itamp")
        r = run(inst, "--from", src)
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("os/protocols/p.md", r.stdout + r.stderr)
        self.assertFalse(os.path.exists(os.path.join(inst, "tools")))
        self.assertFalse(os.path.exists(os.path.join(inst, "os")))


def make_archive(master, dest, prefix="company-os-main", extra=None):
    with tarfile.open(dest, "w:gz") as tf:
        for rel in list(manifest_entries(master)) + ["tools/core/MANIFEST"]:
            tf.add(os.path.join(master, rel), arcname=f"{prefix}/{rel}")
        for info, data in (extra or []):
            tf.addfile(info, io.BytesIO(data) if data is not None else None)


class TestUrl(SyncCase):
    def test_14_pull_from_url_and_file_url(self):
        arch_dir = os.path.join(self.tmp, "www")
        os.makedirs(arch_dir)
        arch = os.path.join(arch_dir, "core.tar.gz")
        make_archive(self.master, arch)
        class Quiet(http.server.SimpleHTTPRequestHandler):
            def log_message(self, *a, **k):
                pass

        handler = partial(Quiet, directory=arch_dir)
        srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), handler)
        threading.Thread(target=srv.serve_forever, daemon=True).start()
        self.addCleanup(srv.server_close)
        self.addCleanup(srv.shutdown)
        urls = [f"http://127.0.0.1:{srv.server_address[1]}/core.tar.gz", "file://" + arch]
        for n, url in enumerate(urls):
            inst = make_instance(self.tmp, f"iurl{n}")
            r = run(inst, "--from", url)
            self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
            for rel in manifest_entries(self.master):
                self.assertEqual(sha(os.path.join(inst, rel)), sha(os.path.join(self.master, rel)))
            self.assertEqual(run(inst, "--check").returncode, 0)
            for rel in EXEC:
                self.assertTrue(os.stat(os.path.join(inst, rel)).st_mode & stat.S_IXUSR, rel)

    def test_14_hostile_archives(self):
        evil = tarfile.TarInfo("company-os-main/../evil.txt")
        evil.size = 4
        link = tarfile.TarInfo("company-os-main/os/link")
        link.type = tarfile.SYMTYPE
        link.linkname = "/etc/passwd"
        for n, (info, data) in enumerate(((evil, b"evil"), (link, None))):
            arch = os.path.join(self.tmp, f"bad{n}.tar.gz")
            make_archive(self.master, arch, extra=[(info, data)])
            inst = os.path.join(self.tmp, f"ievil{n}", "inst")
            os.makedirs(inst)
            git(inst, "init", "-q")
            r = run(inst, "--from", "file://" + arch)
            self.assertNotEqual(r.returncode, 0)
            self.assertFalse(os.path.exists(os.path.join(inst, "tools")))
            self.assertFalse(os.path.exists(os.path.join(inst, "os")))
            self.assertFalse(os.path.exists(os.path.join(os.path.dirname(inst), "evil.txt")))
            self.assertFalse(os.path.exists(os.path.join(self.tmp, "evil.txt")))


class TestRenames(unittest.TestCase):
    """Mappa dei rinomini: il pull sposta i file locali e segnala i riferimenti (nomi sintetici)."""

    V1 = {
        "tools/core/sync.py": "# finto sync\n",
        "os/skills/vecchia-skill/SKILL.md": "# Skill\n",
        "os/skills/vecchia-skill/references/r.md": "# Ref\n",
        "os/kernel/core.md": "# Kernel\n",
    }
    V2 = {
        "tools/core/sync.py": "# finto sync\n",
        "os/skills/nuova-skill/SKILL.md": "# Skill\n",
        "os/skills/nuova-skill/references/r.md": "# Ref\n",
        "os/kernel/core.md": "# Kernel\n",
        "tools/core/RENAMES": "# mappa\nvecchia-skill nuova-skill\n",
    }

    def master(self, name, files, version):
        m = os.path.join(self.tmp, name)
        os.makedirs(m)
        git(m, "init", "-q")
        for rel, text in files.items():
            write(m, rel, text)
        write(m, "config/rag-profile.json", '{"master": true}\n')
        write(m, "system/CHANGELOG.md", f"# Changelog\n\n## [{version}] — feat: x\n")
        git(m, "add", "-A")
        r = run(m, "--update-manifest")
        self.assertEqual(r.returncode, 0, r.stderr)
        return m

    def setUp(self):
        self.tmp = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, self.tmp, True)
        self.m1 = self.master("m1", self.V1, "1.0.0")
        self.m2 = self.master("m2", self.V2, "1.1.0")

    def instance(self, name="inst"):
        inst = make_instance(self.tmp, name)
        r = run(inst, "--from", self.m1)
        self.assertEqual(r.returncode, 0, r.stderr)
        return inst

    @staticmethod
    def tree_hash(root):
        out = {}
        for dp, _, fs in os.walk(root):
            if ".git" in dp.split(os.sep):
                continue
            for f in fs:
                p = os.path.join(dp, f)
                out[os.path.relpath(p, root)] = sha(p)
        return out

    def test_clean_instance_moves_to_new_name(self):
        inst = self.instance()
        r = run(inst, "--from", self.m2)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertFalse(os.path.exists(os.path.join(inst, "os/skills/vecchia-skill")))
        for rel in ("SKILL.md", "references/r.md"):
            self.assertEqual(sha(os.path.join(inst, "os/skills/nuova-skill", rel)),
                             sha(os.path.join(self.m2, "os/skills/nuova-skill", rel)))
        self.assertEqual(run(inst, "--check").returncode, 0)

    def test_local_file_moves_byte_identical(self):
        inst = self.instance()
        write(inst, "os/skills/vecchia-skill/note.md", "# Note locali\r\nbyte\n")
        before = sha(os.path.join(inst, "os/skills/vecchia-skill/note.md"))
        r = run(inst, "--from", self.m2)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertEqual(sha(os.path.join(inst, "os/skills/nuova-skill/note.md")), before)
        self.assertFalse(os.path.exists(os.path.join(inst, "os/skills/vecchia-skill")))
        self.assertIn("os/skills/nuova-skill/note.md", r.stdout)

    def test_references_reported_not_modified(self):
        inst = self.instance()
        files = {
            "CLAUDE.md": "regola\nvedi os/skills/vecchia-skill/SKILL.md\n",
            "os/local/regole.md": "usa vecchia-skill sempre\nma non vecchia-skill-extra\n",
            "zones/x/CLAUDE.md": "skill `vecchia-skill`\n",
            "config/company.yaml": "skill: vecchia-skill\n",
            "config/company.example.yaml": "skill: vecchia-skill\n",
        }
        for rel, text in files.items():
            write(inst, rel, text)
        before = {rel: sha(os.path.join(inst, rel)) for rel in files}
        rep = os.path.join(self.tmp, "rep.md")
        r = run(inst, "--from", self.m2, "--report", rep)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        for rel in files:
            self.assertEqual(sha(os.path.join(inst, rel)), before[rel], rel)
        for text in (r.stdout, rd(rep)):
            self.assertIn("CLAUDE.md:2", text)
            self.assertIn("os/local/regole.md:1", text)
            self.assertIn("zones/x/CLAUDE.md:1", text)
            self.assertIn("config/company.yaml:1", text)
            self.assertNotIn("company.example.yaml:", text)
            self.assertNotIn("regole.md:2", text)
            self.assertIn("vecchia-skill → nuova-skill", text)

    def test_modified_core_file_stays_with_warning(self):
        inst = self.instance()
        write(inst, "os/skills/vecchia-skill/SKILL.md", "# Modificata\n")
        r = run(inst, "--from", self.m2)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("modificato in locale", r.stdout)
        self.assertEqual(rd(os.path.join(inst, "os/skills/vecchia-skill/SKILL.md")), "# Modificata\n")

    def test_collisions_never_overwrite(self):
        inst = self.instance()
        write(inst, "os/skills/vecchia-skill/SKILL.md.bak", "vecchio\n")
        write(inst, "os/skills/vecchia-skill/references/r.md", "# Ref locale\n")
        write(inst, "os/skills/vecchia-skill/x.md", "x\n")
        write(inst, "os/local/skills/nuova-skill/SKILL.md", "# Locale\n")
        # destinazione già presente non del core
        write(inst, "os/skills/nuova-skill/x.md", "gia qui\n")
        r = run(inst, "--from", self.m2)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("collisione", r.stdout)
        self.assertIn("os/local/skills/nuova-skill", r.stdout)
        self.assertEqual(rd(os.path.join(inst, "os/skills/nuova-skill/x.md")), "gia qui\n")
        self.assertEqual(rd(os.path.join(inst, "os/skills/vecchia-skill/x.md")), "x\n")
        self.assertEqual(rd(os.path.join(inst, "os/skills/nuova-skill/SKILL.md.bak")), "vecchio\n")
        self.assertEqual(rd(os.path.join(inst, "os/local/skills/nuova-skill/SKILL.md")), "# Locale\n")

    def test_dry_run_lists_move_and_writes_nothing(self):
        inst = self.instance()
        write(inst, "os/skills/vecchia-skill/note.md", "n\n")
        write(inst, "CLAUDE.md", "os/skills/vecchia-skill/SKILL.md\n")
        before = self.tree_hash(inst)
        r = run(inst, "--from", self.m2, "--dry-run")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("os/skills/nuova-skill/note.md", r.stdout)
        self.assertIn("CLAUDE.md:1", r.stdout)
        self.assertEqual(self.tree_hash(inst), before)

    def test_second_pull_is_empty(self):
        inst = self.instance()
        write(inst, "os/skills/vecchia-skill/note.md", "n\n")
        self.assertEqual(run(inst, "--from", self.m2).returncode, 0)
        after = self.tree_hash(inst)
        gh = os.path.join(self.tmp, "gh.txt")
        r = run(inst, "--from", self.m2, "--github-output", gh)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("changed=false", rd(gh))
        self.assertIn("nessun cambiamento", r.stdout)
        self.assertEqual(self.tree_hash(inst), after)

    def test_invalid_maps_rejected_nothing_written(self):
        bad = {
            "maiuscole": "Vecchia-Skill nuova-skill\n",
            "ripetuto": "vecchia-skill nuova-skill\nvecchia-skill altra-skill\n",
            "catena": "vecchia-skill nuova-skill\nnuova-skill terza-skill\n",
            "se-stessa": "vecchia-skill vecchia-skill\n",
            "nuovo-ripetuto": "vecchia-skill nuova-skill\naltra-skill nuova-skill\n",
        }
        for label, text in bad.items():
            with self.subTest(label):
                files = dict(self.V2)
                files["tools/core/RENAMES"] = text
                m = self.master("bad-" + label, files, "1.1.0")
                inst = self.instance("inst-" + label)
                before = self.tree_hash(inst)
                r = run(inst, "--from", m)
                self.assertEqual(r.returncode, 2, r.stdout + r.stderr)
                self.assertEqual(self.tree_hash(inst), before)

    def test_source_without_renames_behaves_as_before(self):
        files = dict(self.V2)
        del files["tools/core/RENAMES"]
        m = self.master("norenames", files, "1.1.0")
        inst = self.instance()
        write(inst, "os/skills/vecchia-skill/note.md", "n\n")
        r = run(inst, "--from", m)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertTrue(os.path.isfile(os.path.join(inst, "os/skills/vecchia-skill/note.md")))
        self.assertFalse(os.path.exists(os.path.join(inst, "os/skills/vecchia-skill/SKILL.md")))


class TestAgentRenames(unittest.TestCase):
    """Mappa dei rinomini degli agenti: il pull sposta i file locali e segnala i riferimenti."""

    V1 = {
        "tools/core/sync.py": "# finto sync\n",
        "os/agents/alfa/AGENT.md": "# Alfa\n",
        "os/kernel/core.md": "# Kernel\n",
    }
    V2 = {
        "tools/core/sync.py": "# finto sync\n",
        "os/agents/alfa/AGENT.md": "# Alfa\n",
        "os/agents/beta/AGENT.md": "# Beta\n",
        "os/kernel/core.md": "# Kernel\n",
        "tools/core/RENAMES-AGENTS": "# mappa\nvecchio-agente alfa\nvecchio beta\n",
    }
    master = TestRenames.master
    tree_hash = staticmethod(TestRenames.tree_hash)

    def setUp(self):
        self.tmp = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, self.tmp, True)
        self.m1 = self.master("m1", self.V1, "1.0.0")
        self.m2 = self.master("m2", self.V2, "1.1.0")

    def instance(self, name="inst"):
        inst = make_instance(self.tmp, name)
        r = run(inst, "--from", self.m1)
        self.assertEqual(r.returncode, 0, r.stderr)
        return inst

    def populated(self):
        inst = self.instance()
        write(inst, "os/agents/vecchio-agente/AGENT.md", "# Locale che collide\n")
        write(inst, "os/agents/vecchio-agente/commands/locale.md", "# Locale\r\nbyte\n")
        write(inst, "os/agents/vecchio/commands/x.md", "# X\n")
        write(inst, "os/agents/estraneo/AGENT.md", "# Estraneo\n")
        write(inst, "CLAUDE.md", "regola\nvedi os/agents/vecchio-agente/AGENT.md\n"
                                 "agente `[vecchio]` risponde\n")
        write(inst, "os/local/regole.md", "lancia /vecchio qui\nusa vecchio-agente sempre\n"
                                          "ma non vecchio-agente-extra\n")
        return inst

    def test_dry_run_lists_moves_and_writes_nothing(self):
        inst = self.populated()
        before = self.tree_hash(inst)
        r = run(inst, "--from", self.m2, "--dry-run")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("os/agents/alfa/commands/locale.md", r.stdout)
        self.assertIn("os/agents/beta/commands/x.md", r.stdout)
        self.assertEqual(self.tree_hash(inst), before)

    def test_pull_moves_reports_and_keeps_collisions(self):
        inst = self.populated()
        local_sha = sha(os.path.join(inst, "os/agents/vecchio-agente/commands/locale.md"))
        x_sha = sha(os.path.join(inst, "os/agents/vecchio/commands/x.md"))
        ref_files = ("CLAUDE.md", "os/local/regole.md")
        ref_before = {rel: sha(os.path.join(inst, rel)) for rel in ref_files}
        estraneo = sha(os.path.join(inst, "os/agents/estraneo/AGENT.md"))
        rep = os.path.join(self.tmp, "rep.md")
        r = run(inst, "--from", self.m2, "--report", rep)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertEqual(sha(os.path.join(inst, "os/agents/alfa/commands/locale.md")), local_sha)
        self.assertEqual(sha(os.path.join(inst, "os/agents/beta/commands/x.md")), x_sha)
        self.assertFalse(os.path.exists(os.path.join(inst, "os/agents/vecchio")))
        self.assertFalse(os.path.exists(
            os.path.join(inst, "os/agents/vecchio-agente/commands")))
        # collisione: il file del core non è sovrascritto, il locale resta
        self.assertEqual(rd(os.path.join(inst, "os/agents/alfa/AGENT.md")), "# Alfa\n")
        self.assertEqual(rd(os.path.join(inst, "os/agents/vecchio-agente/AGENT.md")),
                         "# Locale che collide\n")
        self.assertEqual(sha(os.path.join(inst, "os/agents/estraneo/AGENT.md")), estraneo)
        for text in (r.stdout, rd(rep)):
            self.assertIn("Agenti rinominati", text)
            self.assertIn("collisione", text)
            self.assertIn("CLAUDE.md:2", text)
            self.assertIn("CLAUDE.md:3", text)
            self.assertIn("os/local/regole.md:1", text)
            self.assertIn("os/local/regole.md:2", text)
            self.assertNotIn("regole.md:3", text)
            self.assertIn("vecchio-agente → alfa", text)
            self.assertIn("vecchio → beta", text)
        for rel in ref_files:
            self.assertEqual(sha(os.path.join(inst, rel)), ref_before[rel], rel)
        self.assertEqual(run(inst, "--check").returncode, 0)

    def test_second_pull_is_empty(self):
        inst = self.populated()
        self.assertEqual(run(inst, "--from", self.m2).returncode, 0)
        after = self.tree_hash(inst)
        gh = os.path.join(self.tmp, "gh.txt")
        r = run(inst, "--from", self.m2, "--github-output", gh)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("changed=false", rd(gh))
        self.assertEqual(self.tree_hash(inst), after)

    def test_local_agent_folder_warns(self):
        inst = self.instance()
        write(inst, "os/local/agents/alfa/AGENT.md", "# Locale\n")
        write(inst, "os/agents/vecchio-agente/commands/locale.md", "# L\n")
        r = run(inst, "--from", self.m2)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("os/local/agents/alfa", r.stdout)

    def test_invalid_maps_rejected_nothing_written(self):
        bad = {
            "catena": "vecchio-agente alfa\nalfa beta\n",
            "ripetuto": "vecchio-agente alfa\nvecchio-agente beta\n",
            "maiuscole": "Vecchio-Agente alfa\n",
        }
        for label, text in bad.items():
            with self.subTest(label):
                files = dict(self.V2)
                files["tools/core/RENAMES-AGENTS"] = text
                m = self.master("bad-" + label, files, "1.1.0")
                inst = self.instance("inst-" + label)
                before = self.tree_hash(inst)
                r = run(inst, "--from", m)
                self.assertEqual(r.returncode, 2, r.stdout + r.stderr)
                self.assertEqual(self.tree_hash(inst), before)

    def test_map_outside_manifest_rejected(self):
        m = self.master("fuori", self.V2, "1.1.0")
        path = os.path.join(m, "tools/core/MANIFEST")
        with open(path, encoding="utf-8") as f:
            lines = [ln for ln in f if "RENAMES-AGENTS" not in ln]
        with open(path, "w", encoding="utf-8") as f:
            f.writelines(lines)
        inst = self.instance()
        before = self.tree_hash(inst)
        r = run(inst, "--from", m)
        self.assertEqual(r.returncode, 2, r.stdout + r.stderr)
        self.assertEqual(self.tree_hash(inst), before)

    def test_source_without_agent_map_behaves_as_before(self):
        files = dict(self.V2)
        del files["tools/core/RENAMES-AGENTS"]
        m = self.master("nomap", files, "1.1.0")
        inst = self.instance()
        write(inst, "os/agents/vecchio/commands/x.md", "# X\n")
        r = run(inst, "--from", m)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertTrue(os.path.isfile(os.path.join(inst, "os/agents/vecchio/commands/x.md")))


class TestParseRenames(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        import importlib.util
        spec = importlib.util.spec_from_file_location("core_sync_mod", SYNC)
        cls.mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(cls.mod)

    def test_valid_with_comments_and_blank_lines(self):
        out = self.mod.parse_renames("# c\n\na b\n  # altro\nc-d e-f\n")
        self.assertEqual(out, {"a": "b", "c-d": "e-f"})

    def test_empty_is_valid(self):
        self.assertEqual(self.mod.parse_renames("# solo commento\n"), {})

    def test_invalid(self):
        for text in ("A b\n", "a a\n", "a b\na c\n", "a b\nc b\n", "a b\nb c\n", "a\n",
                     "a b c\n", "a_b c\n"):
            with self.subTest(text), self.assertRaises(self.mod.SyncError) as cm:
                self.mod.parse_renames(text)
            self.assertEqual(cm.exception.code, 2)


class TestRealRepo(unittest.TestCase):
    """Controlli sul repo vero: il MANIFEST generato da t7 e la parità con export-template."""

    @classmethod
    def setUpClass(cls):
        cls.entries = manifest_entries(ROOT)
        with open(os.path.join(ROOT, "tools/core/MANIFEST"), encoding="utf-8") as f:
            cls.version = next(l.split()[2] for l in f if l.startswith("# version "))

    @staticmethod
    def changelog_version(name):
        import re
        with open(os.path.join(ROOT, "system", name), encoding="utf-8") as f:
            m = re.search(r"^## \[(\d+\.\d+\.\d+)\]", f.read(), re.M)
        return m.group(1)

    def test_check_passes(self):
        r = run(ROOT, "--check")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)

    def test_version_matches_both_changelogs(self):
        self.assertEqual(self.version, self.changelog_version("CHANGELOG.md"))
        self.assertEqual(self.version, self.changelog_version("CHANGELOG.en.md"))

    def test_entries_tracked_and_not_ignored(self):
        tracked = set(subprocess.run(["git", "-C", ROOT, "ls-files"], capture_output=True, text=True).stdout.split("\n"))
        for rel in self.entries:
            self.assertIn(rel, tracked, rel)
        r = subprocess.run(["git", "check-ignore", "--stdin"], cwd=ROOT, input="\n".join(self.entries),
                           capture_output=True, text=True)
        self.assertEqual(r.stdout.strip(), "", "voci ignorate da git")

    def test_no_forbidden_paths_or_personal_paths(self):
        for rel in self.entries:
            for bad in ("config/", "os/local/", ".github/"):
                self.assertFalse(rel.startswith(bad), rel)
        with open(os.path.join(ROOT, "tools/core/MANIFEST"), encoding="utf-8") as f:
            text = f.read()
        for bad in ("/Users/", "/home/", "C:\\Users"):
            self.assertNotIn(bad, text)

    def test_every_entry_is_template_owned_for_export(self):
        sys.path.insert(0, os.path.join(ROOT, "tools", "osctl"))
        from lib.export_template import CORE_OWNED, _match, core_paths  # noqa: E402
        paths = core_paths(ROOT)
        self.assertEqual(paths, set(self.entries))
        owned = CORE_OWNED + sorted(paths)
        for rel in self.entries:
            self.assertTrue(_match(rel, owned), rel)

    def test_core_areas_present(self):
        for area in ("tools/rag/", "os/agents/", "os/skills/", "os/protocols/", "os/kernel/core.md",
                     "tools/core/sync.py", "tools/hooks/", "os/skills/context-search/"):
            self.assertTrue(any(r.startswith(area) for r in self.entries), area)


if __name__ == "__main__":
    unittest.main()
