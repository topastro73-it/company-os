"""Ricerca ibrida: Reciprocal Rank Fusion tra parole chiave e similarità coseno."""
import os
from .embedder import EmbedderUnavailable
from .keywords import context_search
from .store import db_path, semantic_search

RRF_K = 60


def _translation_stem(path):
    """'a/X.en.md' → ('a/X', 'en'); 'a/X.md' → ('a/X', 'base'); altro → (path, None)."""
    if path.endswith(".en.md"):
        return path[:-6], "en"
    if path.endswith(".md"):
        return path[:-3], "base"
    return path, None


def collapse_translations(results, indexed, language="it"):
    """Un solo file per coppia X.md / X.en.md, nella lingua operativa: `it` → X.md, `en` → X.en.md.
    La coppia prende il rango migliore dei due; se il file preferito non è indicizzato (es. esiste
    solo X.en.md) il risultato resta com'è."""
    by_path = {r["path"]: r for r in results}
    out, seen = [], set()
    for r in results:
        stem, kind = _translation_stem(r["path"])
        if kind is None:
            out.append(r)
            continue
        preferred = stem + (".en.md" if language == "en" else ".md")
        if preferred not in indexed:
            out.append(r)
            continue
        if stem in seen:
            continue
        seen.add(stem)
        out.append(by_path.get(preferred) or dict(r, path=preferred))
    return out


def rrf(rankings, k=RRF_K):
    """rankings: liste di path in ordine di rilevanza → {path: punteggio RRF}."""
    scores = {}
    for ranking in rankings:
        for rank, path in enumerate(ranking, 1):
            scores[path] = scores.get(path, 0.0) + 1.0 / (k + rank)
    return scores


def hybrid_search(indices, out_dir, embedder, query, limit=10, include_restricted=False, pool=50, root=None,
                  language="it"):
    """Ritorna (risultati, modo, avviso). modo: 'hybrid' oppure 'keyword' (fallback)."""
    indexed = set(indices.get("graph", {}).get("nodes", {}))
    kw = collapse_translations(context_search(indices, query, limit=pool, include_restricted=include_restricted,
                                              root=root), indexed, language)

    if not os.path.exists(db_path(out_dir)):
        warn = "indice semantico assente (lancia tools/rag/rag-embed.py): uso solo le parole chiave"
        return kw[:limit], "keyword", warn
    ok, reason = embedder.available()
    if not ok:
        return kw[:limit], "keyword", f"{reason}: uso solo le parole chiave"
    try:
        sem = semantic_search(out_dir, embedder, query, top_k=pool, include_restricted=include_restricted,
                              root=root)
    except (EmbedderUnavailable, ValueError) as e:
        return kw[:limit], "keyword", f"{e}: uso solo le parole chiave"
    # Solo file presenti nell'indice a parole chiave appena aggiornato: un file marcato 🔴
    # dopo l'ultimo rag-embed.py è già uscito da lì, anche se lo store ha ancora i suoi vettori.
    sem = collapse_translations([r for r in sem if r["path"] in indexed], indexed, language)
    fused = rrf([[r["path"] for r in kw], [r["path"] for r in sem]])
    kw_by, sem_by = {r["path"]: r for r in kw}, {r["path"]: r for r in sem}
    results = []
    for path, score in sorted(fused.items(), key=lambda x: (-x[1], x[0]))[:limit]:
        r = {"path": path, "score": round(score, 5), "matches": list(kw_by.get(path, {}).get("matches", []))}
        if path in sem_by:
            s = sem_by[path]
            r["matches"].append(f"semantic:{s['score']:.3f}")
            r["heading"], r["snippet"] = s["heading"], s["snippet"]
        results.append(r)
    return results, "hybrid", None
