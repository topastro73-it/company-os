"""Indice a parole chiave (tag, full-text, grafo) incrementale + ricerca.

Base: il primo rag-index.py / rag-search.py dei company-os (fix privacy 2026-11-15).
Incrementale: una cache (mtime, size) per file evita di rileggere i .md non cambiati, così
il pre-commit resta veloce. La cache si azzera se cambia `include_restricted`.
"""
import hashlib
import json
import os
from collections import defaultdict
from datetime import datetime

from .corpus import (extract_keywords, extract_wikilinks, iter_markdown_paths,
                     read_markdown)
from .privacy import is_indexable, is_restricted, normalize_link

CACHE_VERSION = 2
INDEX_FILES = ("tag-index", "text-index", "graph")
# Solo le chiavi di frontmatter che servono a indice e ricerca finiscono in cache (non `source:`,
# `inputs:`, … che possono citare file o persone 🔴).
KEEP_KEYS = ("title", "tags", "type", "status", "author", "area", "entities", "related")
# File di indici di versioni precedenti del RAG (altri repo): si cancellano.
LEGACY_FILES = ("kw-cache.json",)


def _cache_key(rel, indexable):
    """I file esclusi per frontmatter restano in cache solo come hash del percorso."""
    return rel if indexable else "h:" + hashlib.sha256(rel.encode("utf-8")).hexdigest()


def _sha(text):
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def _scrub_links(rec, hidden_paths, hidden_stems):
    """Seconda passata: toglie link (related:, inputs:, wikilink) verso file 🔴 per frontmatter,
    che il filtro sul percorso non riconosce. I file nascosti sono noti solo come hash."""
    def hidden(value):
        v = normalize_link(value).lower() if isinstance(value, str) else ""
        if not v:
            return False
        stem = os.path.splitext(os.path.basename(v))[0]
        return _sha(v) in hidden_paths or _sha(v + ".md") in hidden_paths or \
            ("/" not in v and _sha(stem) in hidden_stems)
    fm = {}
    for key, value in rec["frontmatter"].items():
        if isinstance(value, list):
            value = [x for x in value if not hidden(x)]
        elif isinstance(value, str) and "/" in value and hidden(value):
            continue
        fm[key] = value
    return dict(rec, frontmatter=fm, wikilinks=[w for w in rec["wikilinks"] if not hidden(w)])


def _is_hidden_path(value, include_restricted, root=None):
    """Un valore che punta a un file 🔴 (o local/) non indicizzabile: `vault/x`, `../vault/x`,
    `/vault/x`, `[[vault/x]]`, `vault`."""
    v = normalize_link(value)
    return bool(v) and not is_indexable(v, None, include_restricted, root)


def _clean_frontmatter(fm, include_restricted, root=None):
    """Tiene solo KEEP_KEYS e ne toglie i percorsi verso file 🔴 prima che finiscano in cache
    o nel grafo."""
    out = {}
    for key, value in fm.items():
        if not isinstance(key, str) or key.strip().lower() not in KEEP_KEYS:
            continue
        key = key.strip().lower()
        if isinstance(value, str) and key == "related":
            value = [value]
        if isinstance(value, list):
            value = [x for x in value if not (isinstance(x, str) and
                                              (not x.strip() or _is_hidden_path(x, include_restricted, root)))]
        elif isinstance(value, str) and _is_hidden_path(value, include_restricted, root):
            continue
        out[key] = value
    return out


def _record(rel, fm, body, st, include_restricted=False, root=None):
    return {
        "path": rel,
        "frontmatter": _clean_frontmatter(fm, include_restricted, root),
        "wikilinks": [w for w in extract_wikilinks(body) if not _is_hidden_path(w, include_restricted, root)],
        "keywords": extract_keywords(body),
        "size": st.st_size,
        "modified": datetime.fromtimestamp(st.st_mtime).isoformat(timespec="seconds"),
        "word_count": len(body.split()),
    }


def scan_files(root, include_restricted=False, cache=None):
    """Ritorna (records, new_cache, n_letti). Rilegge solo i file con mtime/size cambiati."""
    old = {}
    if cache and cache.get("version") == CACHE_VERSION and \
            cache.get("include_restricted") == include_restricted:
        old = cache.get("files", {})
    files, new_entries, n_read = [], {}, 0
    hidden_paths, hidden_stems = set(), set()
    for rel in iter_markdown_paths(root, include_restricted):
        try:
            st = os.stat(os.path.join(str(root), rel))
        except OSError:
            continue
        prev = old.get(rel) or old.get(_cache_key(rel, False))
        if prev and prev.get("mtime") == st.st_mtime_ns and prev.get("size") == st.st_size:
            rec = prev.get("record")
        else:
            got = read_markdown(root, rel)
            n_read += 1
            if got is None:
                continue
            _, fm, body = got
            rec = _record(rel, fm, body, st, include_restricted, root) \
                if is_indexable(rel, fm, include_restricted, root) else None
        entry = {"mtime": st.st_mtime_ns, "size": st.st_size, "record": rec}
        new_entries[_cache_key(rel, rec is not None)] = entry
        if rec is None:
            hidden_paths.add(_sha(rel.lower()))
            hidden_stems.add(_sha(os.path.splitext(os.path.basename(rel))[0].lower()))
        else:
            files.append(entry)
    if hidden_paths:
        for entry in files:
            entry["record"] = _scrub_links(entry["record"], hidden_paths, hidden_stems)
    files = [entry["record"] for entry in files]
    new_cache = {"version": CACHE_VERSION, "include_restricted": include_restricted,
                 "files": new_entries}
    return files, new_cache, n_read


def build_tag_index(files):
    index = defaultdict(list)
    for f in files:
        fm = f["frontmatter"]
        tags = fm.get("tags", [])
        if isinstance(tags, str):
            tags = [tags]
        if isinstance(tags, list):
            for tag in tags:
                if isinstance(tag, str) and tag.strip():
                    index[tag.lower().strip()].append(f["path"])
        for key in ("type", "status", "author", "area"):
            value = fm.get(key, "")
            if isinstance(value, str) and value:
                index[f"{key}:{value.lower()}"].append(f["path"])
        entities = fm.get("entities", {})
        if isinstance(entities, dict):
            for entity_list in entities.values():
                if isinstance(entity_list, list):
                    for entity in entity_list:
                        if isinstance(entity, str):
                            index[f"entity:{entity.lower()}"].append(f["path"])
    return dict(index)


def build_text_index(files):
    index = defaultdict(list)
    for f in files:
        for keyword, count in f["keywords"].items():
            index[keyword].append({"path": f["path"], "count": count})
    for keyword in index:
        index[keyword].sort(key=lambda x: -x["count"])
    return dict(index)


def build_graph(files, include_restricted=False, root=None):
    nodes, edges = {}, []
    name_to_path = {os.path.splitext(os.path.basename(f["path"]))[0].lower(): f["path"] for f in files}
    for f in files:
        path, fm = f["path"], f["frontmatter"]
        nodes[path] = {
            "type": fm.get("type", "unknown") if isinstance(fm.get("type"), str) else "unknown",
            "tags": fm.get("tags", []) if isinstance(fm.get("tags"), list) else [],
            "status": fm.get("status", "") if isinstance(fm.get("status"), str) else "",
            "word_count": f["word_count"],
            "modified": f["modified"],
        }
        related = fm.get("related", [])
        if isinstance(related, str):
            related = [related]
        if isinstance(related, list):
            for rel in related:
                target = normalize_link(rel) if isinstance(rel, str) else ""
                if not target:
                    continue
                # Link `related:` verso file 🔴 scartati (o local/), salvo include_restricted.
                if is_indexable(target, None, include_restricted, root):
                    edges.append({"from": path, "to": target, "type": "related"})
        for link in f["wikilinks"]:
            target = name_to_path.get(link.strip().lower())
            if target and target != path:
                edges.append({"from": path, "to": target, "type": "wikilink"})
    return {"nodes": nodes, "edges": edges}


def _dump(path, data):
    tmp = str(path) + ".tmp"
    with open(tmp, "w", encoding="utf-8") as fh:
        json.dump(data, fh, ensure_ascii=False, separators=(",", ":"))
    os.replace(tmp, path)


def build_index(root, out_dir, include_restricted=False, full=False):
    """Costruisce (in modo incrementale) gli indici in out_dir. Ritorna statistiche."""
    os.makedirs(out_dir, exist_ok=True)
    for legacy in LEGACY_FILES:
        try:
            os.remove(os.path.join(out_dir, legacy))
        except OSError:
            pass
    cache_path = os.path.join(out_dir, "files-cache.json")
    cache = None
    if not full and os.path.exists(cache_path):
        try:
            with open(cache_path, encoding="utf-8") as fh:
                cache = json.load(fh)
        except (OSError, ValueError):
            cache = None
    files, new_cache, n_read = scan_files(root, include_restricted, cache)
    tag_index = build_tag_index(files)
    text_index = build_text_index(files)
    graph = build_graph(files, include_restricted, root)
    _dump(os.path.join(out_dir, "tag-index.json"), tag_index)
    _dump(os.path.join(out_dir, "text-index.json"), text_index)
    _dump(os.path.join(out_dir, "graph.json"), graph)
    _dump(os.path.join(out_dir, "index-meta.json"), {
        "include_restricted": include_restricted,
        "built": datetime.now().isoformat(timespec="seconds"),
        "files": len(files),
    })
    _dump(cache_path, new_cache)
    stats = {"files": len(files), "keywords": len(text_index), "edges": len(graph["edges"]),
             "tag_index": tag_index}
    write_summary(out_dir, stats, include_restricted)   # sempre insieme agli indici
    return {"files": len(files), "read": n_read, "tags": len(tag_index),
            "keywords": len(text_index), "edges": len(graph["edges"]),
            "tag_index": tag_index, "text_index": text_index, "graph": graph}


def write_summary(out_dir, stats, include_restricted):
    tag_index = stats["tag_index"]
    special = ("type:", "status:", "author:", "area:", "entity:")
    top_tags = sorted([(k, v) for k, v in tag_index.items() if not k.startswith(special)],
                      key=lambda x: -len(x[1]))[:20]

    def by(prefix):
        rows = sorted([(k, v) for k, v in tag_index.items() if k.startswith(prefix)], key=lambda x: -len(x[1]))
        return "\n".join(f"- `{k[len(prefix):]}`: {len(v)} file" for k, v in rows) or "- (nessuno)"

    summary = f"""# Riepilogo indice RAG (locale, non versionato)

**Aggiornato**: {datetime.now().isoformat(timespec="seconds")}
**File indicizzati**: {stats['files']}
**File 🔴 inclusi**: {"sì (rag.include_restricted: true)" if include_restricted else "no"}
**Parole chiave**: {stats['keywords']}
**Archi del grafo**: {stats['edges']}

## Tag principali
{chr(10).join(f'- `{t}`: {len(p)} file' for t, p in top_tags) or '- (nessuno)'}

## File per type
{by("type:")}

## File per status
{by("status:")}
"""
    with open(os.path.join(out_dir, "summary.md"), "w", encoding="utf-8") as fh:
        fh.write(summary)


# --- ricerca -----------------------------------------------------------------------------

def load_indices(out_dir):
    indices = {}
    for name in INDEX_FILES + ("index-meta",):
        path = os.path.join(out_dir, f"{name}.json")
        try:
            with open(path, encoding="utf-8") as fh:
                indices[name] = json.load(fh)
        except (OSError, ValueError):
            indices[name] = {}
    return indices


def search_tags(tag_index, query):
    q = query.lower().strip()
    return [{"path": p, "match": f"tag:{tag}", "score": 10}
            for tag, paths in tag_index.items() if q and q in tag.lower() for p in paths]


def search_text(text_index, query):
    results = defaultdict(lambda: {"score": 0, "matches": []})
    for word in [w for w in query.lower().split() if w]:
        for keyword, entries in text_index.items():
            if word == keyword or (len(word) >= 4 and word in keyword) or \
                    (len(keyword) >= 4 and keyword in word):
                weight = 3 if word == keyword else 1
                for entry in entries:
                    results[entry["path"]]["score"] += entry["count"] * weight
                    results[entry["path"]]["matches"].append(keyword)
    return [{"path": p, "match": ", ".join(sorted(set(i["matches"]))[:5]), "score": i["score"]}
            for p, i in results.items()]


def search_entities(tag_index, query):
    q = query.lower()
    return [{"path": p, "match": tag, "score": 12}
            for tag, paths in tag_index.items() if tag.startswith("entity:") and q in tag for p in paths]


def search_related(graph, file_path):
    results, seen = [], set()
    for edge in graph.get("edges", []):
        other = edge["to"] if edge["from"] == file_path else edge["from"] if edge["to"] == file_path else None
        if other and other not in seen:
            results.append({"path": other, "match": f"related ({edge['type']})", "score": 8})
            seen.add(other)
    return results


def context_search(indices, query, limit=10, include_restricted=False, root=None):
    """Tag + testo + entità, punteggi sommati per file. Filtro privacy anche a query time."""
    all_results = (search_tags(indices.get("tag-index", {}), query)
                   + search_text(indices.get("text-index", {}), query)
                   + search_entities(indices.get("tag-index", {}), query))
    by_file = defaultdict(lambda: {"score": 0, "matches": set()})
    for r in all_results:
        if not include_restricted and is_restricted(r["path"], None, root):
            continue
        by_file[r["path"]]["score"] += r["score"]
        by_file[r["path"]]["matches"].add(r["match"])
    ranked = sorted(by_file.items(), key=lambda x: (-x[1]["score"], x[0]))
    ranked = ranked[:limit] if limit else ranked   # limit=0/None: tutti
    return [{"path": p, "score": i["score"], "matches": sorted(i["matches"])} for p, i in ranked]
