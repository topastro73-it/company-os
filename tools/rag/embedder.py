"""Embedder: Ollama locale (reale) e finto deterministico (test). Iniettabili.

Nessuna chiamata di rete fuori da OLLAMA_HOST: l'unico client HTTP del modulo è qui.
"""
import hashlib
import json
import math
import os
import re
import urllib.error
import urllib.request

from .config import embed_model, ollama_host


# Client HTTP senza proxy: http_proxy/https_proxy o il proxy di sistema non devono deviare le
# richieste (che portano testo delle note) verso host diversi da OLLAMA_HOST.
_OPENER = urllib.request.build_opener(urllib.request.ProxyHandler({}))


class EmbedderUnavailable(Exception):
    """Il motore di embedding non risponde o non ha il modello."""


def _normalize(vec):
    n = math.sqrt(sum(x * x for x in vec))
    return [x / n for x in vec] if n else vec


class OllamaEmbedder:
    """Ollama su OLLAMA_HOST. Prova `/api/embed` (batch), poi `/api/embeddings` (legacy)."""

    def __init__(self, host=None, model=None, timeout=120):
        self.host = host or ollama_host()
        self.model = model or embed_model()
        self.timeout = timeout
        self.name = f"ollama:{self.model}"
        # Solo i modelli nomic vogliono i prefissi di task; bge-m3 (default) no.
        self._doc_prefix, self._query_prefix = ("search_document: ", "search_query: ") \
            if "nomic" in self.model else ("", "")

    def _request(self, path, payload=None, timeout=None):
        url = self.host + path
        data = json.dumps(payload).encode() if payload is not None else None
        req = urllib.request.Request(url, data=data, method="POST" if data else "GET",
                                     headers={"Content-Type": "application/json"})
        with _OPENER.open(req, timeout=timeout or self.timeout) as resp:
            return json.loads(resp.read().decode("utf-8"))

    def available(self):
        """(ok, motivo). Controllo rapido: server raggiungibile e modello presente."""
        try:
            tags = self._request("/api/tags", timeout=3)
        except (urllib.error.URLError, OSError, ValueError) as e:
            return False, f"Ollama non risponde su {self.host} ({getattr(e, 'reason', e)})"
        names = {m.get("name", "") for m in tags.get("models", [])}
        if not any(n == self.model or n.split(":")[0] == self.model.split(":")[0] for n in names):
            return False, f"modello '{self.model}' assente su {self.host} (ollama pull {self.model})"
        return True, ""

    def _embed(self, texts):
        try:
            out = self._request("/api/embed", {"model": self.model, "input": texts})
            vecs = out.get("embeddings")
            if vecs and len(vecs) == len(texts):
                return [_normalize(v) for v in vecs]
        except urllib.error.HTTPError as e:
            if e.code != 404:
                raise EmbedderUnavailable(f"Ollama {e.code} su /api/embed: {e.reason}") from e
        except (urllib.error.URLError, OSError, ValueError) as e:
            raise EmbedderUnavailable(f"Ollama non risponde su {self.host}: {e}") from e
        vecs = []
        for t in texts:   # Ollama < 0.3: un testo per chiamata
            try:
                out = self._request("/api/embeddings", {"model": self.model, "prompt": t})
            except (urllib.error.URLError, OSError, ValueError) as e:
                raise EmbedderUnavailable(f"Ollama non risponde su {self.host}: {e}") from e
            if not out.get("embedding"):
                raise EmbedderUnavailable(f"risposta senza embedding dal modello {self.model}")
            vecs.append(_normalize(out["embedding"]))
        return vecs

    def embed_documents(self, texts):
        return self._embed([self._doc_prefix + t for t in texts])

    def embed_query(self, text):
        return self._embed([self._query_prefix + text])[0]


# Gruppi di sinonimi del finto embedder: parole dello stesso gruppo → stessa dimensione.
FAKE_SYNONYMS = (
    ("contratto", "contratti", "accordo", "accordi", "intesa", "agreement"),
    ("cliente", "clienti", "committente", "customer", "customers"),
    ("fattura", "fatture", "fatturazione", "invoice", "invoices"),
    ("riunione", "riunioni", "incontro", "meeting", "call"),
    ("prezzo", "prezzi", "listino", "tariffa", "tariffe", "pricing"),
    ("vendita", "vendite", "commerciale", "sales"),
    ("sicurezza", "cybersecurity", "security", "protezione"),
    ("collaboratore", "collaboratori", "dipendente", "dipendenti", "employee", "staff"),
    ("automobile", "auto", "macchina", "vettura", "car"),
)


class FakeEmbedder:
    """Embedder deterministico per i test: bag-of-words con hashing e gruppi di sinonimi.

    Due testi che usano sinonimi dello stesso gruppo finiscono vicini; nessuna rete.
    """

    def __init__(self, dim=256, synonyms=FAKE_SYNONYMS):
        self.dim = dim
        self.name = f"fake:{dim}"
        self.model = "fake"
        self._canon = {w: group[0] for group in synonyms for w in group}

    def available(self):
        return True, ""

    def _vec(self, text):
        v = [0.0] * self.dim
        for w in re.findall(r"[a-zàèéìòù0-9]+", text.lower()):
            if len(w) < 3:
                continue
            c = self._canon.get(w, w)
            h = hashlib.sha256(c.encode()).digest()
            v[int.from_bytes(h[:4], "big") % self.dim] += 1.0 if h[4] & 1 else -1.0
        return _normalize(v)

    def embed_documents(self, texts):
        return [self._vec(t) for t in texts]

    def embed_query(self, text):
        return self._vec(text)


def get_embedder(kind=None, root=None):
    """`RAG_EMBEDDER=fake` attiva il finto embedder (test e prove senza Ollama)."""
    kind = (kind or os.environ.get("RAG_EMBEDDER") or "ollama").lower()
    return FakeEmbedder() if kind == "fake" else OllamaEmbedder(host=ollama_host(root))
