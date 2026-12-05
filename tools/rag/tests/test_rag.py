"""Test del modulo RAG comune (ADR-004, ADR-008): uguali in ogni repo, guidati da config/rag-profile.json.

Niente Ollama: si usa il FakeEmbedder deterministico, iniettato nel codice. Il test col server vero
gira solo se OLLAMA_HOST risponde (altrimenti skip). I test di cablaggio del singolo repo (gitignore,
hook pre-commit, close) stanno nel file di test del repo, che importa questo.
Lancio: python3 -m unittest discover -s scripts/audit/tests
"""
import contextlib
import importlib.util
import io
import json
import os
import shutil
import sqlite3
import subprocess
import sys
import tempfile
import time
import unittest

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
TOOLS = os.path.join(ROOT, "tools")
if TOOLS not in sys.path:
    sys.path.insert(0, TOOLS)

from rag import chunker, cli, config, keywords, privacy, store  # noqa: E402
from rag.embedder import EmbedderUnavailable, FakeEmbedder, OllamaEmbedder  # noqa: E402
from rag.hybrid import hybrid_search, rrf  # noqa: E402
from rag.profile import PROFILE_FILE, load_profile  # noqa: E402

PROFILE = load_profile(ROOT)


def load_script(name):
    spec = importlib.util.spec_from_file_location(name.replace("-", "_"), os.path.join(TOOLS, "rag", name))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


rag_index, rag_embed, rag_search, rag_refresh = (
    load_script(n) for n in ("rag-index.py", "rag-embed.py", "rag-search.py", "rag-refresh.py"))

FILES = {
    "company/clienti/acme/note.md": "---\nstatus: attivo\ntags: [acme]\n---\n# Acme\n\n"
                                    "Firmato il contratto con Acme per il rinnovo annuale del servizio.\n",
    "company/prodotto/roadmap.md": "---\nstatus: attivo\n---\n# Roadmap\n\nNuove funzioni di reportistica "
                                   "e dashboard per i partner nel trimestre.\n",
    "company/direzione/link.md": "---\nstatus: attivo\nrelated:\n  - vault/finance/cashflow.md\n"
                                 "  - company/prodotto/roadmap.md\ninputs: [vault/finance/cashflow.md]\n---\n"
                                 "# Collegamenti\n\nVedi [[roadmap]], [[vault/finance/cashflow]] e [[trattativa-zeta]].\n",
    "company/direzione/indice.md": "---\nstatus: attivo\nrelated: [company/commerciale/trattativa-zeta.md]\n---\n"
                                   "# Indice\n\nRimandi interni.\n",
    "vault/finance/cashflow.md": "---\nstatus: attivo\n---\n# Cashflow\n\nSegretissimo: liquidita zorblax.\n",
    "company/partner/private/firmato.md": "# Contratto firmato\n\nTesto riservato quuxcontratto.\n",
    "company/commerciale/offerta-signed-2026.md": "# Offerta firmata\n\nParola fnordsigned.\n",
    "company/commerciale/trattativa-zeta.md": "---\nprivacy: 🔴 RESTRICTED\n---\n# Riservato\n\nParola blargriservato.\n",
    "local/scratch.md": "# Appunti\n\nParola privatissimalocal.\n",
}
SECRET_WORDS = ("zorblax", "quuxcontratto", "fnordsigned", "blargriservato", "privatissimalocal")
N_RESTRICTED_BY_PATH = 4   # vault/, private/, -signed-, local/: non si leggono nemmeno


class CountingFake(FakeEmbedder):
    def __init__(self):
        super().__init__()
        self.calls = 0

    def embed_documents(self, texts):
        self.calls += len(texts)
        return super().embed_documents(texts)


class DownEmbedder(FakeEmbedder):
    def available(self):
        return False, "Ollama non risponde su http://127.0.0.1:9"


@contextlib.contextmanager
def env(**values):
    saved = {k: os.environ.get(k) for k in values}
    try:
        for k, v in values.items():
            if v is None:
                os.environ.pop(k, None)
            else:
                os.environ[k] = v
        yield
    finally:
        for k, v in saved.items():
            if v is None:
                os.environ.pop(k, None)
            else:
                os.environ[k] = v


class RagTestBase(unittest.TestCase):
    """Un repo finto in una cartella temporanea, con il profilo del repo vero."""
    include_restricted = False

    def setUp(self):
        self.root = tempfile.mkdtemp(prefix="rag-test-")
        self.out = os.path.join(self.root, "system", "rag")
        self._env = env(RAG_INCLUDE_RESTRICTED=None, RAG_EMBEDDER=None)
        self._env.__enter__()
        os.makedirs(os.path.join(self.root, "config"))
        shutil.copy(os.path.join(ROOT, PROFILE_FILE), os.path.join(self.root, PROFILE_FILE))
        for rel, text in FILES.items():
            self.write(rel, text)
        self.set_config(self.include_restricted)

    def tearDown(self):
        self._env.__exit__(None, None, None)
        shutil.rmtree(self.root, ignore_errors=True)

    def write(self, rel, text):
        p = os.path.join(self.root, rel)
        os.makedirs(os.path.dirname(p), exist_ok=True)
        with open(p, "w", encoding="utf-8") as fh:
            fh.write(text)

    def set_config(self, include, literal=None):
        value = literal or ("true" if include else "false")
        self.write(PROFILE.config_file, "company:\n  short_name: Test\n\nrag:\n  include_restricted: %s\n" % value)

    def index_blob(self, skip_db=False):
        blob = ""
        for fn in os.listdir(self.out):
            if not fn.endswith((".json", ".md", ".sqlite")) or (skip_db and fn.endswith(".sqlite")):
                continue
            with open(os.path.join(self.out, fn), "rb") as fh:
                blob += fh.read().decode("utf-8", "ignore")
        return blob

    def run_quiet(self, fn, *args, **kw):
        out, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            code = fn(*args, **kw)
        return code, out.getvalue(), err.getvalue()


# --- modulo e profilo ------------------------------------------------------------------------

class ProfileTest(unittest.TestCase):
    def test_repo_has_profile(self):
        self.assertTrue(os.path.exists(os.path.join(ROOT, PROFILE_FILE)))
        self.assertTrue(PROFILE.repo)

    def test_fixed_rules_cannot_be_dropped(self):
        tmp = tempfile.mkdtemp(prefix="rag-prof-")
        try:
            os.makedirs(os.path.join(tmp, "config"))
            with open(os.path.join(tmp, PROFILE_FILE), "w", encoding="utf-8") as fh:
                json.dump({"repo": "x", "restricted_prefixes": [], "restricted_patterns": []}, fh)
            for p in ("vault/a.md", "local/a.md", "x/private/a.md", "x/a-signed-1.md", "iban-a.md", "cap-table.md"):
                self.assertTrue(privacy.is_restricted(p, None, tmp), p)
            for p in ("os/local/CLAUDE.local.md", "os/local/agents/ceo/AGENT.md"):
                self.assertFalse(privacy.is_restricted(p, None, tmp), p)
            with open(os.path.join(tmp, PROFILE_FILE), "w", encoding="utf-8") as fh:
                json.dump({"repo": "x", "include_everything": True}, fh)
            with self.assertRaises(ValueError):
                load_profile(tmp)
        finally:
            shutil.rmtree(tmp, ignore_errors=True)


class PrivacyTest(unittest.TestCase):
    def test_restricted_paths_and_frontmatter(self):
        for p in ("vault/finance/x.md", "./vault/a.md", "../vault/a.md", "/vault/a.md", "Vault/a.md",
                  "local/n.md", "company/x/offerta-signed-1.md", "company/iban-acme.md", "company/cf-bianchi.md",
                  "company/direzione/cap-table-2026.md", "company/private/x.md", "partners/acme/private/x.md"):
            self.assertTrue(privacy.is_restricted(p), p)
        for prefix in PROFILE.restricted_prefixes:
            self.assertTrue(privacy.is_restricted(prefix + "x.md"), prefix)
            self.assertTrue(privacy.is_restricted(prefix.upper() + "x.md"), prefix)
        self.assertFalse(privacy.is_restricted("company/prodotto/roadmap.md"))
        self.assertTrue(privacy.is_restricted("a.md", {"privacy": "🔴 RESTRICTED"}))
        self.assertTrue(privacy.is_restricted("a.md", {"tier": "🔴"}))
        self.assertTrue(privacy.is_restricted("a.md", {"Tier": "🔴"}))
        self.assertTrue(privacy.is_restricted("a.md", {"tier": ["🔴"]}))
        self.assertTrue(privacy.is_restricted("a.md", {"privacy-tier": "restricted"}))
        self.assertFalse(privacy.is_restricted("a.md", {"tier": "🟡"}))

    def test_local_always_excluded(self):
        self.assertFalse(privacy.is_indexable("local/x.md", None, include_restricted=True))
        self.assertTrue(privacy.is_indexable("vault/x.md", None, include_restricted=True))
        self.assertFalse(privacy.is_indexable("vault/x.md", None, include_restricted=False))

    def test_only_root_local_is_restricted(self):
        # os/local/ (varianti d'istanza: regole e agenti) entra nell'indice; local/ alla radice no.
        for p in ("os/local/CLAUDE.local.md", "os/local/agents/ceo/AGENT.md"):
            self.assertFalse(privacy.is_restricted(p), p)
            self.assertTrue(privacy.is_indexable(p, None, include_restricted=False), p)
        for p in ("local/x.md", "vault/x.md", "a/vault/x.md"):
            self.assertTrue(privacy.is_restricted(p), p)
            self.assertFalse(privacy.is_indexable(p, None, include_restricted=False), p)
        self.assertFalse(privacy.is_indexable("local/x.md", None, include_restricted=True))


class ConfigTest(RagTestBase):
    def test_default_false_and_explicit_true(self):
        self.assertFalse(config.load_rag_config(self.root)["include_restricted"])
        self.set_config(True)
        self.assertTrue(config.load_rag_config(self.root)["include_restricted"])
        for literal in ("yes", "on", "1", "True"):
            self.set_config(None, literal)
            self.assertFalse(config.load_rag_config(self.root)["include_restricted"], literal)
        os.remove(os.path.join(self.root, PROFILE.config_file))
        self.assertFalse(config.load_rag_config(self.root)["include_restricted"])

    def test_env_override_only_if_profile_allows(self):
        with env(RAG_INCLUDE_RESTRICTED="1"):
            self.assertEqual(config.load_rag_config(self.root)["include_restricted"],
                             PROFILE.env_include_restricted)
        self.set_config(True)
        with env(RAG_INCLUDE_RESTRICTED="0"):
            self.assertEqual(config.load_rag_config(self.root)["include_restricted"],
                             not PROFILE.env_include_restricted)
        with env(RAG_INCLUDE_RESTRICTED="yes"):     # mai un valore ambiguo
            self.assertTrue(config.load_rag_config(self.root)["include_restricted"])

    def test_ollama_host_normalized(self):
        with env(OLLAMA_HOST="0.0.0.0:11434"):
            self.assertEqual(config.ollama_host(self.root), "http://127.0.0.1:11434")
        with env(OLLAMA_HOST=None):
            self.assertEqual(config.ollama_host(self.root), "http://localhost:11434")

    def test_env_then_local_then_repo_config_then_default(self):
        with env(OLLAMA_HOST=None):
            self.assertEqual(config.ollama_host(self.root), "http://localhost:11434")
            self.write(PROFILE.config_file, "rag:\n  include_restricted: false\n  ollama_host: repo.example:1\n")
            self.assertEqual(config.ollama_host(self.root), "http://repo.example:1")
            self.write("local/rag.yaml", "# macchina\nollama_host: 'mini.tail.example:11434'\n")
            self.assertEqual(config.ollama_host(self.root), "http://mini.tail.example:11434")
            os.environ["OLLAMA_HOST"] = "http://127.0.0.1:5555"
            self.assertEqual(config.ollama_host(self.root), "http://127.0.0.1:5555")

    def test_default_model_is_bge_m3_without_prefixes(self):
        with env(RAG_EMBED_MODEL=None):
            self.assertEqual(config.embed_model(), "bge-m3")
            emb = OllamaEmbedder(host="http://127.0.0.1:9")
            self.assertEqual(emb.name, "ollama:bge-m3")
            self.assertEqual((emb._doc_prefix, emb._query_prefix), ("", ""))


# --- indice a parole chiave ------------------------------------------------------------------

class KeywordIndexTest(RagTestBase):
    def test_restricted_never_in_index(self):
        code, _, _ = self.run_quiet(rag_index.main, ["--quiet"], root=self.root, out_dir=self.out)
        self.assertEqual(code, 0)
        blob = self.index_blob()
        for w in SECRET_WORDS:
            self.assertNotIn(w, blob)
        self.assertNotIn("vault/", blob)
        self.assertNotIn("local/", blob)
        self.assertNotIn("trattativa-zeta", blob)    # nemmeno il nome del file 🔴 per frontmatter
        self.assertNotIn("signed", blob)
        self.assertNotIn("private/", blob)
        self.assertIn("company/clienti/acme/note.md", blob)

    def test_profile_prefixes_never_in_index(self):
        for i, prefix in enumerate(PROFILE.restricted_prefixes):
            self.write(f"{prefix}profilo-{i}.md", f"# Riservato\n\nParola profilosegreto{i}.\n")
        keywords.build_index(self.root, self.out)
        for i, _ in enumerate(PROFILE.restricted_prefixes):
            self.assertNotIn(f"profilosegreto{i}", self.index_blob())

    def test_related_to_restricted_dropped(self):
        stats = keywords.build_index(self.root, self.out)
        targets = {e["to"] for e in stats["graph"]["edges"]}
        self.assertIn("company/prodotto/roadmap.md", targets)
        self.assertNotIn("vault/finance/cashflow.md", targets)

    def test_incremental(self):
        self.assertEqual(keywords.build_index(self.root, self.out)["read"], len(FILES) - N_RESTRICTED_BY_PATH)
        self.assertEqual(keywords.build_index(self.root, self.out)["read"], 0)
        self.write("company/prodotto/roadmap.md", "# Roadmap\n\nCambiata: telemetria.\n")
        self.assertEqual(keywords.build_index(self.root, self.out)["read"], 1)
        idx = keywords.load_indices(self.out)
        self.assertIn("telemetria", idx["text-index"])

    def test_include_restricted_true(self):
        self.set_config(True)
        self.run_quiet(rag_index.main, ["--quiet"], root=self.root, out_dir=self.out)
        blob = self.index_blob()
        for w in ("zorblax", "quuxcontratto", "fnordsigned", "blargriservato"):
            self.assertIn(w, blob)
        self.assertNotIn("privatissimalocal", blob)   # local/ resta fuori sempre
        self.set_config(False)                        # torna a false: i 🔴 escono dall'indice
        self.run_quiet(rag_index.main, ["--quiet"], root=self.root, out_dir=self.out)
        for w in SECRET_WORDS:
            self.assertNotIn(w, self.index_blob())

    def test_full_flag(self):
        keywords.build_index(self.root, self.out)
        code, out, _ = self.run_quiet(rag_index.main, ["--full"], root=self.root, out_dir=self.out)
        self.assertEqual(code, 0)
        self.assertIn(f"({len(FILES) - N_RESTRICTED_BY_PATH} riletti)", out)

    def test_legacy_index_files_removed(self):
        self.write("system/rag/kw-cache.json", '{"files": {"vault/x.md": 1}}')
        keywords.build_index(self.root, self.out)
        self.assertFalse(os.path.exists(os.path.join(self.out, "kw-cache.json")))


class LeakRegressionTest(RagTestBase):
    """Fughe trovate dai verifier nelle quattro copie prima del modulo comune."""

    def test_bom_and_case_and_list_tier(self):
        self.write("company/a.md", "﻿---\ntier: 🔴\n---\n# A\n\nParola bomsegreto.\n")
        self.write("company/b.md", "---\nTier: RESTRICTED\n---\n# B\n\nParola casesegreto.\n")
        self.write("company/c.md", "---\ntier: [🔴]\n---\n# C\n\nParola listasegreto.\n")
        keywords.build_index(self.root, self.out)
        blob = self.index_blob()
        for w in ("bomsegreto", "casesegreto", "listasegreto"):
            self.assertNotIn(w, blob)

    def test_symlink_to_vault_not_indexed(self):
        if not hasattr(os, "symlink"):
            self.skipTest("symlink non disponibili")
        os.symlink(os.path.join(self.root, "vault", "finance", "cashflow.md"),
                   os.path.join(self.root, "company", "link-cash.md"))
        os.symlink(os.path.join(self.root, "vault"), os.path.join(self.root, "company", "vaultlink"))
        keywords.build_index(self.root, self.out)
        self.assertNotIn("zorblax", self.index_blob())

    def test_link_variants_to_restricted_dropped(self):
        self.write("company/links.md", "---\nrelated: ../vault/finance/cashflow.md\n"
                                       "source: vault/finance/segreto-fonte.md\n---\n# L\n\n"
                                       "Vedi [[/vault/finance/cashflow]] e [[vault/finance/cashflow|cassa]].\n")
        keywords.build_index(self.root, self.out)
        blob = self.index_blob()
        self.assertNotIn("vault/", blob)
        self.assertNotIn("segreto-fonte", blob)       # chiavi non necessarie fuori dalla cache


class FlipBackTest(RagTestBase):
    """include_restricted true → false senza ricostruire a mano: i 🔴 non devono uscire."""

    def test_search_rebuilds_after_flag_off(self):
        self.set_config(True)
        self.run_quiet(rag_index.main, ["--quiet"], root=self.root, out_dir=self.out)
        store.update_embeddings(self.root, self.out, FakeEmbedder(), include_restricted=True)
        self.set_config(False)
        for argv in (["blargriservato"], ["--semantic", "blargriservato"], ["--tag", "status"],
                     ["--related", "company/direzione/indice.md"], ["--context", "zorblax"]):
            code, out, err = self.run_quiet(rag_search.main, argv, root=self.root, out_dir=self.out,
                                            embedder=FakeEmbedder())
            self.assertEqual(code, 0)
            self.assertNotIn("trattativa-zeta", out, argv)
            self.assertNotIn("vault/", out, argv)
        self.assertNotIn("blargriservato", self.index_blob(skip_db=True))   # i vettori: rag-embed

    def test_summary_rewritten_after_flag_off(self):
        self.write("company/commerciale/trattativa-zeta.md",
                   "---\nprivacy: 🔴 RESTRICTED\ntags: [exitdeal]\n---\n# Riservato\n\nParola blargriservato.\n")
        self.set_config(True)
        self.run_quiet(rag_index.main, ["--quiet"], root=self.root, out_dir=self.out)
        with open(os.path.join(self.out, "summary.md"), encoding="utf-8") as fh:
            self.assertIn("exitdeal", fh.read())
        self.set_config(False)
        self.run_quiet(rag_search.main, ["roadmap"], root=self.root, out_dir=self.out)
        self.assertNotIn("exitdeal", self.index_blob(skip_db=True))

    def test_file_newly_marked_restricted_hidden_at_once(self):
        self.run_quiet(rag_index.main, ["--quiet"], root=self.root, out_dir=self.out)
        self.write("company/prodotto/roadmap.md", "---\ntier: 🔴\n---\n# Roadmap\n\nParola quokkaword.\n")
        _, out, _ = self.run_quiet(rag_search.main, ["quokkaword"], root=self.root, out_dir=self.out)
        self.assertNotIn("roadmap.md", out)

    def test_semantic_hides_file_marked_restricted_after_embed(self):
        self.run_quiet(rag_index.main, ["--quiet"], root=self.root, out_dir=self.out)
        store.update_embeddings(self.root, self.out, FakeEmbedder())
        self.write("company/prodotto/roadmap.md", "---\ntier: 🔴\n---\n# Roadmap\n\nParola quokkaword.\n")
        _, out, _ = self.run_quiet(rag_search.main, ["--semantic", "--json", "reportistica dashboard"],
                                   root=self.root, out_dir=self.out, embedder=FakeEmbedder())
        self.assertNotIn("company/prodotto/roadmap.md", [r["path"] for r in json.loads(out)])

    def test_vectors_text_wiped_from_disk(self):
        store.update_embeddings(self.root, self.out, FakeEmbedder(), include_restricted=True)
        store.update_embeddings(self.root, self.out, FakeEmbedder(), include_restricted=False)
        with open(store.db_path(self.out), "rb") as fh:
            raw = fh.read()
        for w in (b"zorblax", b"blargriservato", b"quuxcontratto"):
            self.assertNotIn(w, raw)

    def test_links_to_frontmatter_restricted_dropped(self):
        stats = keywords.build_index(self.root, self.out)
        self.assertNotIn("company/commerciale/trattativa-zeta.md", {e["to"] for e in stats["graph"]["edges"]})
        with open(os.path.join(self.out, "files-cache.json"), encoding="utf-8") as fh:
            self.assertNotIn("trattativa-zeta", fh.read())


# --- rete: solo OLLAMA_HOST ------------------------------------------------------------------

class NoProxyTest(unittest.TestCase):
    """Le richieste a Ollama non passano da http_proxy: vanno solo a OLLAMA_HOST."""

    def test_proxy_env_ignored(self):
        import http.server
        import threading
        hits = {"ollama": 0, "proxy": 0}

        def handler(kind):
            class H(http.server.BaseHTTPRequestHandler):
                def log_message(self, *a):
                    pass

                def _reply(self, payload):
                    hits[kind] += 1
                    body = json.dumps(payload).encode()
                    self.send_response(200)
                    self.send_header("Content-Type", "application/json")
                    self.send_header("Content-Length", str(len(body)))
                    self.end_headers()
                    self.wfile.write(body)

                def do_GET(self):
                    self._reply({"models": [{"name": "bge-m3:latest"}]})

                def do_POST(self):
                    n = int(self.headers.get("Content-Length", 0))
                    req = json.loads(self.rfile.read(n) or b"{}")
                    self._reply({"embeddings": [[1.0, 0.0, 0.0] for _ in req.get("input", [])]})
            return H

        servers = {k: http.server.HTTPServer(("127.0.0.1", 0), handler(k)) for k in hits}
        for srv in servers.values():
            threading.Thread(target=srv.serve_forever, daemon=True).start()
        proxy = "http://127.0.0.1:%d" % servers["proxy"].server_port
        try:
            with env(http_proxy=proxy, HTTP_PROXY=proxy, no_proxy=None, NO_PROXY=None):
                emb = OllamaEmbedder(host="http://127.0.0.1:%d" % servers["ollama"].server_port)
                self.assertEqual(emb.available(), (True, ""))
                self.assertEqual(len(emb.embed_documents(["a", "b"])), 2)
            self.assertEqual(hits["proxy"], 0)
            self.assertGreaterEqual(hits["ollama"], 2)
        finally:
            for srv in servers.values():
                srv.shutdown()
                srv.server_close()


# --- pezzi, store, ricerca ibrida ------------------------------------------------------------

class ChunkerTest(unittest.TestCase):
    def test_sizes_overlap_and_headings(self):
        para = " ".join(f"parola{i}" for i in range(60))          # ~120 token
        body = "# A\n\n" + "\n\n".join(f"{para} p{i}" for i in range(12)) + "\n\n## B\n\nCoda finale."
        chunks = chunker.chunk_markdown(body)
        self.assertGreater(len(chunks), 1)
        for c in chunks:
            self.assertLessEqual(chunker.estimate_tokens(c["text"]), 800)
        self.assertTrue(any(c["heading"].startswith("A") for c in chunks))
        tail_of_first = chunks[0]["text"].split()[-5:]
        head_of_second = chunks[1]["text"].split("\n\n")[0].split()[-5:]
        self.assertEqual(head_of_second, tail_of_first)

    def test_small_sections_are_merged(self):
        body = "\n\n".join(f"## S{i}\n\nTesto breve della sezione {i}." for i in range(30))
        chunks = chunker.chunk_markdown(body)
        self.assertLess(len(chunks), 5, "le sezioni piccole vanno unite, non un pezzo per titolo")

    def test_long_paragraph_split(self):
        body = " ".join("x" * 9 for _ in range(2000))
        chunks = chunker.chunk_markdown(body)
        self.assertGreater(len(chunks), 3)
        for c in chunks:
            self.assertLessEqual(chunker.estimate_tokens(c["text"]), 800)

    def test_empty(self):
        self.assertEqual(chunker.chunk_markdown(""), [])


class EmbedStoreTest(RagTestBase):
    def test_only_changed_files_are_embedded(self):
        emb = CountingFake()
        s1 = store.update_embeddings(self.root, self.out, emb)
        self.assertEqual(s1["embedded"], 4)
        calls = emb.calls
        s2 = store.update_embeddings(self.root, self.out, emb)
        self.assertEqual((s2["embedded"], s2["unchanged"]), (0, 4))
        self.assertEqual(emb.calls, calls)
        self.write("company/prodotto/roadmap.md", "# Roadmap\n\nAltro testo.\n")
        self.assertEqual(store.update_embeddings(self.root, self.out, emb)["embedded"], 1)
        os.remove(os.path.join(self.root, "company/direzione/link.md"))
        self.assertEqual(store.update_embeddings(self.root, self.out, emb)["removed"], 1)

    def test_restricted_purged_when_flag_off(self):
        store.update_embeddings(self.root, self.out, FakeEmbedder(), include_restricted=True)
        self.assertTrue(store.semantic_search(self.out, FakeEmbedder(), "zorblax liquidita",
                                              include_restricted=True, root=self.root))
        hits = store.semantic_search(self.out, FakeEmbedder(), "zorblax liquidita", root=self.root)
        self.assertFalse(any(h["path"].startswith("vault/") for h in hits))   # filtro a query time
        store.update_embeddings(self.root, self.out, FakeEmbedder(), include_restricted=False)
        conn = sqlite3.connect(store.db_path(self.out))
        n = conn.execute("SELECT count(*) FROM chunks WHERE text LIKE '%zorblax%'").fetchone()[0]
        conn.close()
        self.assertEqual(n, 0)

    def test_legacy_store_removed(self):
        self.write("system/rag/embeddings.sqlite", "testo zorblax di una versione vecchia")
        store.update_embeddings(self.root, self.out, FakeEmbedder())
        self.assertFalse(os.path.exists(os.path.join(self.out, "embeddings.sqlite")))

    def test_cli_embed_down_returns_2_without_crash(self):
        code, _, err = self.run_quiet(rag_embed.main, ["--quiet"], root=self.root, out_dir=self.out,
                                      embedder=DownEmbedder())
        self.assertEqual(code, 2)
        self.assertIn("Ollama non risponde", err)

    def test_cli_options(self):
        code, out, _ = self.run_quiet(rag_embed.main, ["--dry-run"], root=self.root, out_dir=self.out,
                                      embedder=FakeEmbedder())
        self.assertEqual(code, 0)
        self.assertIn("4 file da ricalcolare", out)
        self.assertFalse(os.path.exists(store.db_path(self.out)) and
                         sqlite3.connect(store.db_path(self.out)).execute("SELECT count(*) FROM chunks").fetchone()[0])
        self.assertEqual(self.run_quiet(rag_embed.main, ["--quiet"], root=self.root, out_dir=self.out,
                                        embedder=FakeEmbedder())[0], 0)
        for flag in ("--rebuild", "--full"):
            _, out, _ = self.run_quiet(rag_embed.main, [flag], root=self.root, out_dir=self.out,
                                       embedder=FakeEmbedder())
            self.assertIn("4 file ricalcolati", out, flag)
        self.assertEqual(self.run_quiet(rag_embed.main, ["--check"], root=self.root, out_dir=self.out,
                                        embedder=FakeEmbedder())[0], 0)
        self.assertEqual(self.run_quiet(rag_embed.main, ["--check"], root=self.root, out_dir=self.out,
                                        embedder=DownEmbedder())[0], 2)

    def test_root_option(self):
        code, out, _ = self.run_quiet(rag_index.main, ["--root", self.root])
        self.assertEqual(code, 0)
        self.assertIn(self.out, out)


class HybridSearchTest(RagTestBase):
    def setUp(self):
        super().setUp()
        keywords.build_index(self.root, self.out)

    def test_acceptance_synonym_query_finds_file(self):
        """Accettazione: 'accordo' (sinonimo di 'contratto', presente nel testo) trova il file."""
        target = "company/clienti/acme/note.md"
        idx = keywords.load_indices(self.out)
        self.assertNotIn(target, [r["path"] for r in keywords.context_search(idx, "accordo", root=self.root)])
        store.update_embeddings(self.root, self.out, FakeEmbedder())
        results, mode, warn = hybrid_search(idx, self.out, FakeEmbedder(), "accordo", root=self.root)
        self.assertEqual(mode, "hybrid")
        self.assertIsNone(warn)
        self.assertEqual(results[0]["path"], target)

    def test_cli_semantic_json_and_limit(self):
        store.update_embeddings(self.root, self.out, FakeEmbedder())
        code, out, _ = self.run_quiet(rag_search.main, ["--semantic", "--json", "--limit", "1", "accordo"],
                                      root=self.root, out_dir=self.out, embedder=FakeEmbedder())
        self.assertEqual(code, 0)
        results = json.loads(out)
        self.assertEqual(len(results), 1)
        self.assertEqual(results[0]["path"], "company/clienti/acme/note.md")

    def test_fallback_when_ollama_down(self):
        store.update_embeddings(self.root, self.out, FakeEmbedder())
        code, out, err = self.run_quiet(rag_search.main, ["--semantic", "roadmap"],
                                        root=self.root, out_dir=self.out, embedder=DownEmbedder())
        self.assertEqual(code, 0)
        self.assertIn("solo le parole chiave", err)
        self.assertIn("company/prodotto/roadmap.md", out)

    def test_fallback_real_client_unreachable_port(self):
        emb = OllamaEmbedder(host="http://127.0.0.1:9", model="nomic-embed-text")
        store.update_embeddings(self.root, self.out, FakeEmbedder())
        results, mode, warn = hybrid_search(keywords.load_indices(self.out), self.out, emb, "roadmap",
                                            root=self.root)
        self.assertEqual(mode, "keyword")
        self.assertIn("127.0.0.1:9", warn)
        self.assertTrue(results)

    def test_fallback_when_no_vector_store(self):
        _, mode, warn = hybrid_search(keywords.load_indices(self.out), self.out, FakeEmbedder(), "roadmap",
                                      root=self.root)
        self.assertEqual(mode, "keyword")
        self.assertIn("rag-embed.py", warn)

    def test_rrf(self):
        s = rrf([["a", "b"], ["b", "c"]])
        self.assertGreater(s["b"], s["a"])
        self.assertGreater(s["a"], s["c"])


class TranslationTest(RagTestBase):
    """Di una coppia X.md / X.en.md si mostra solo il file nella lingua operativa."""

    def setUp(self):
        super().setUp()
        self.write("os/report.md", "---\nstatus: attivo\n---\n# Report\n\nIl fatturato del gruppo, ricavi.\n")
        self.write("os/report.en.md", "---\nstatus: attivo\n---\n# Report\n\nThe revenue of the group, ricavi.\n")
        self.write("os/solo-inglese.en.md", "---\nstatus: attivo\n---\n# Only\n\nRevenue notes, ricavi.\n")

    def _search(self, language, *argv):
        self.write(PROFILE.config_file, f"language: {language}\nrag:\n  include_restricted: false\n")
        store.update_embeddings(self.root, self.out, FakeEmbedder())
        _, out, _ = self.run_quiet(rag_search.main, [*argv, "--json", "ricavi"], root=self.root,
                                   out_dir=self.out, embedder=FakeEmbedder())
        return [r["path"] for r in json.loads(out)]

    def test_italian_keeps_base_file(self):
        for argv in ([], ["--semantic"]):
            paths = self._search("it", *argv)
            self.assertIn("os/report.md", paths, argv)
            self.assertNotIn("os/report.en.md", paths, argv)
            self.assertIn("os/solo-inglese.en.md", paths, argv)   # nessuna variante italiana: resta
            self.assertEqual(len(paths), len(set(paths)))

    def test_english_keeps_en_file(self):
        for argv in ([], ["--semantic"]):
            paths = self._search("en", *argv)
            self.assertIn("os/report.en.md", paths, argv)
            self.assertNotIn("os/report.md", paths, argv)

    def test_collapse_takes_best_rank(self):
        from rag.hybrid import collapse_translations
        ranked = [{"path": "a.en.md"}, {"path": "b.md"}, {"path": "a.md", "x": 1}]
        out = collapse_translations(ranked, {"a.md", "a.en.md", "b.md"}, "it")
        self.assertEqual(out, [{"path": "a.md", "x": 1}, {"path": "b.md"}])
        out = collapse_translations([{"path": "c.en.md", "s": 2}], {"c.md", "c.en.md"}, "it")
        self.assertEqual(out, [{"path": "c.md", "s": 2}])


# --- close / refresh: mai bloccanti ----------------------------------------------------------

class CloseNeverBlocksTest(RagTestBase):
    """Il close lancia rag-embed.py --best-effort (o rag-refresh.py): con Ollama giù non blocca mai."""

    def _cli(self, script, host, *extra):
        e = dict(os.environ, OLLAMA_HOST=host)
        e.pop("RAG_EMBEDDER", None)
        t0 = time.monotonic()
        r = subprocess.run([sys.executable, os.path.join(TOOLS, "rag", script), "--root", self.root, *extra],
                           cwd=self.root, env=e, capture_output=True, text=True, timeout=60)
        return r, time.monotonic() - t0

    def test_cli_ollama_down_exits_zero_with_warning(self):
        for script, extra in (("rag-embed.py", ("--best-effort", "--quiet")), ("rag-refresh.py", ())):
            r, secs = self._cli(script, "http://127.0.0.1:9", *extra)          # porta chiusa
            self.assertEqual(r.returncode, 0, r.stderr)
            self.assertIn("⚠", r.stderr)
            self.assertIn("close prosegue", r.stderr)
            self.assertLess(secs, 20)
        self.assertTrue(os.path.exists(os.path.join(self.out, "tag-index.json")))   # refresh: indice fatto

    def test_cli_unreachable_host_is_bounded(self):
        r, secs = self._cli("rag-embed.py", "http://10.255.255.1:11434", "--best-effort", "--quiet")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertLess(secs, 20, "il controllo di disponibilità deve avere un timeout breve")

    def test_without_best_effort_still_signals(self):
        code, _, _ = self.run_quiet(rag_embed.main, ["--quiet"], root=self.root, out_dir=self.out,
                                    embedder=OllamaEmbedder(host="http://127.0.0.1:9"))
        self.assertEqual(code, 2)

    def test_failure_mid_run_does_not_block(self):
        class Flaky(FakeEmbedder):
            def embed_documents(self, texts):
                raise EmbedderUnavailable("Ollama caduto a metà")

        class Broken(FakeEmbedder):
            def embed_documents(self, texts):
                raise RuntimeError("errore inatteso")

        for emb in (Flaky(), Broken()):
            for fn, argv in ((rag_embed.main, ["--best-effort", "--quiet"]), (rag_refresh.main, [])):
                code, _, err = self.run_quiet(fn, argv, root=self.root, out_dir=self.out, embedder=emb)
                self.assertEqual(code, 0, err)
                self.assertIn("⚠", err)

    def test_refresh_embeds_when_up(self):
        code, _, err = self.run_quiet(rag_refresh.main, [], root=self.root, out_dir=self.out,
                                      embedder=FakeEmbedder())
        self.assertEqual(code, 0, err)
        conn = sqlite3.connect(store.db_path(self.out))
        self.assertEqual(conn.execute("SELECT count(*) FROM files").fetchone()[0], 4)
        conn.close()


def _ollama_up():
    ok, _ = OllamaEmbedder(host=config.ollama_host(ROOT)).available()
    return ok


@unittest.skipUnless(os.environ.get("OLLAMA_HOST") and _ollama_up(), "OLLAMA_HOST non risponde")
class RealOllamaTest(RagTestBase):
    def test_real_embeddings_roundtrip(self):
        emb = OllamaEmbedder()
        keywords.build_index(self.root, self.out)
        store.update_embeddings(self.root, self.out, emb)
        results, mode, _ = hybrid_search(keywords.load_indices(self.out), self.out, emb,
                                         "accordo firmato con il cliente", root=self.root)
        self.assertEqual(mode, "hybrid")
        self.assertIn("company/clienti/acme/note.md", [r["path"] for r in results[:3]])


if __name__ == "__main__":
    unittest.main()
