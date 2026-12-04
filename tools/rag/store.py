"""Store dei vettori in SQLite (system/rag/vectors.sqlite) + aggiornamento incrementale."""
import hashlib
import os
import sqlite3
from array import array
from datetime import datetime

from .chunker import CHUNKER_VERSION, chunk_markdown
from .corpus import iter_markdown
from .privacy import is_always_excluded, is_restricted

DB_NAME = "vectors.sqlite"
# Store di versioni precedenti del RAG (altri repo): possono contenere testo, si cancellano.
LEGACY_DB_NAMES = ("embeddings.sqlite", "embeddings.sqlite-journal", "embeddings.sqlite-wal")
SCHEMA = """
CREATE TABLE IF NOT EXISTS meta (key TEXT PRIMARY KEY, value TEXT);
CREATE TABLE IF NOT EXISTS files (
    path TEXT PRIMARY KEY, hash TEXT NOT NULL, restricted INTEGER NOT NULL,
    n_chunks INTEGER NOT NULL, updated TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS chunks (
    path TEXT NOT NULL, ord INTEGER NOT NULL, heading TEXT, text TEXT NOT NULL,
    dim INTEGER NOT NULL, vec BLOB NOT NULL, PRIMARY KEY (path, ord));
"""


def db_path(out_dir):
    return os.path.join(str(out_dir), DB_NAME)


def connect(out_dir):
    os.makedirs(str(out_dir), exist_ok=True)
    for legacy in LEGACY_DB_NAMES:
        try:
            os.remove(os.path.join(str(out_dir), legacy))
        except OSError:
            pass
    conn = sqlite3.connect(db_path(out_dir))
    conn.execute("PRAGMA secure_delete = ON")   # i dati cancellati vengono azzerati sul disco
    conn.executescript(SCHEMA)
    return conn


def content_hash(content):
    return hashlib.sha256((CHUNKER_VERSION + "\0" + content).encode("utf-8")).hexdigest()


def _pack(vec):
    return array("f", vec).tobytes()


def _unpack(blob):
    a = array("f")
    a.frombytes(blob)
    return a


def _meta(conn, key, value=None):
    if value is None:
        row = conn.execute("SELECT value FROM meta WHERE key=?", (key,)).fetchone()
        return row[0] if row else None
    conn.execute("INSERT OR REPLACE INTO meta(key, value) VALUES (?, ?)", (key, str(value)))


def _embed_text(rel, fm, chunk):
    title = fm.get("title") if isinstance(fm.get("title"), str) else ""
    head = " — ".join(x for x in (title, chunk["heading"]) if x)
    return (head + "\n\n" if head else "") + chunk["text"]


def update_embeddings(root, out_dir, embedder, include_restricted=False, rebuild=False,
                      dry_run=False, batch_size=16, log=None):
    """Ricalcola solo i file con hash cambiato; toglie file spariti o non più indicizzabili."""
    log = log or (lambda *_: None)
    conn = connect(out_dir)
    stats = {"embedded": 0, "unchanged": 0, "removed": 0, "chunks": 0}
    try:
        purged = False
        if rebuild or _meta(conn, "embedder") not in (None, embedder.name) \
                or _meta(conn, "chunker") not in (None, CHUNKER_VERSION):
            if not dry_run:
                purged = True
                conn.execute("DELETE FROM chunks")
                conn.execute("DELETE FROM files")
        known = dict(conn.execute("SELECT path, hash FROM files").fetchall())
        seen = set()
        for rel, content, fm, body in iter_markdown(root, include_restricted):
            seen.add(rel)
            h = content_hash(content)
            if known.get(rel) == h:
                stats["unchanged"] += 1
                continue
            chunks = chunk_markdown(body)
            stats["embedded"] += 1
            stats["chunks"] += len(chunks)
            log(f"  embed {rel} ({len(chunks)} pezzi)")
            if dry_run:
                continue
            vecs = []
            texts = [_embed_text(rel, fm, c) for c in chunks]
            for i in range(0, len(texts), batch_size):
                vecs.extend(embedder.embed_documents(texts[i:i + batch_size]))
            conn.execute("DELETE FROM chunks WHERE path=?", (rel,))
            conn.executemany(
                "INSERT INTO chunks(path, ord, heading, text, dim, vec) VALUES (?,?,?,?,?,?)",
                [(rel, c["ord"], c["heading"], c["text"], len(v), _pack(v)) for c, v in zip(chunks, vecs)])
            conn.execute("INSERT OR REPLACE INTO files(path, hash, restricted, n_chunks, updated) "
                         "VALUES (?,?,?,?,?)",
                         (rel, h, int(is_restricted(rel, fm, root)), len(chunks),
                          datetime.now().isoformat(timespec="seconds")))
            conn.commit()   # progresso salvato file per file
        gone = [p for p in conn.execute("SELECT path FROM files").fetchall() if p[0] not in seen]
        stats["removed"] = len(gone)
        if not dry_run:
            for (p,) in gone:
                conn.execute("DELETE FROM chunks WHERE path=?", (p,))
                conn.execute("DELETE FROM files WHERE path=?", (p,))
            _meta(conn, "embedder", embedder.name)
            _meta(conn, "chunker", CHUNKER_VERSION)
            _meta(conn, "include_restricted", int(include_restricted))
            conn.commit()
            if gone or purged:
                conn.execute("VACUUM")   # niente testo di file tolti nelle pagine libere
    finally:
        conn.close()
    return stats


def semantic_search(out_dir, embedder, query, top_k=50, include_restricted=False, root=None):
    """Coseno (vettori normalizzati → prodotto scalare). Un risultato per file: il pezzo migliore."""
    if not os.path.exists(db_path(out_dir)):
        return []
    conn = sqlite3.connect(db_path(out_dir))
    try:
        stored = _meta(conn, "embedder")
        if stored and stored != embedder.name:
            raise ValueError(f"store calcolato con {stored}, query con {embedder.name}: "
                             f"rilancia rag-embed.py --rebuild")
        q = embedder.embed_query(query)
        best = {}
        rows = conn.execute("SELECT c.path, c.heading, c.text, c.vec, f.restricted "
                            "FROM chunks c JOIN files f ON f.path = c.path")
        for path, heading, text, blob, restricted in rows:
            if is_always_excluded(path) or (not include_restricted and (restricted or is_restricted(path, None, root))):
                continue
            v = _unpack(blob)
            if len(v) != len(q):
                continue
            score = sum(a * b for a, b in zip(q, v))
            if path not in best or score > best[path]["score"]:
                best[path] = {"path": path, "score": score, "heading": heading or "",
                              "snippet": " ".join(text.split())[:160]}
    finally:
        conn.close()
    return sorted(best.values(), key=lambda r: (-r["score"], r["path"]))[:top_k]
