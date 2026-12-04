"""Le quattro CLI del RAG, uguali in ogni repo (ADR-004, ADR-008). Gli script in `tools/rag/` le chiamano.

    rag-index.py   [--full] [--quiet]
    rag-embed.py   [--rebuild|--full] [--dry-run] [--check] [--quiet] [--best-effort]
    rag-search.py  [query] [--semantic] [--tag T] [--related F] [--context Q] [--limit N] [--json]
    rag-refresh.py                         # indice + embedding incrementali, mai bloccante

Ogni main() accetta `argv`, `root`, `out_dir` ed `embedder` iniettati (test). `--root` nascosto
fa lo stesso da riga di comando.
"""
import argparse
import json
import os
import sys

from .config import REPO_ROOT, embed_model, index_dir, load_rag_config, ollama_host
from .embedder import EmbedderUnavailable, get_embedder
from .hybrid import collapse_translations, hybrid_search
from .keywords import build_index, context_search, load_indices, search_related, search_tags
from .privacy import is_restricted
from .store import db_path, update_embeddings


def _paths(args, root, out_dir):
    root = root or getattr(args, "root", None) or REPO_ROOT
    return root, out_dir or index_dir(root)


def _parser(description):
    ap = argparse.ArgumentParser(description=description)
    ap.add_argument("--root", help=argparse.SUPPRESS)   # test / altro checkout
    return ap


# --- rag-index -----------------------------------------------------------------------------

def index_main(argv=None, root=None, out_dir=None):
    ap = _parser("RAG indexer (parole chiave, incrementale)")
    ap.add_argument("--full", action="store_true", help="ignora la cache e rilegge tutto")
    ap.add_argument("--quiet", action="store_true", help="nessun output (uso nel pre-commit)")
    args = ap.parse_args(argv)
    root, out_dir = _paths(args, root, out_dir)
    include_restricted = load_rag_config(root)["include_restricted"]
    stats = build_index(root, out_dir, include_restricted=include_restricted, full=args.full)
    if not args.quiet:
        print(f"RAG index: {stats['files']} file ({stats['read']} riletti), "
              f"{stats['tags']} tag, {stats['keywords']} parole chiave, {stats['edges']} archi"
              f"{' — 🔴 inclusi' if include_restricted else ''} → {out_dir}")
    return 0


# --- rag-embed -----------------------------------------------------------------------------

def embed_main(argv=None, root=None, out_dir=None, embedder=None):
    ap = _parser("RAG embed (Ollama locale, incrementale)")
    ap.add_argument("--rebuild", "--full", dest="rebuild", action="store_true",
                    help="ricalcola tutti gli embedding (--full è un alias)")
    ap.add_argument("--dry-run", action="store_true", help="mostra cosa cambierebbe, senza calcolare")
    ap.add_argument("--check", action="store_true", help="controlla solo host e modello, poi esce")
    ap.add_argument("--quiet", action="store_true", help="nessuna riga per file")
    ap.add_argument("--best-effort", action="store_true",
                    help="per il close: qualsiasi problema → avviso ed esce 0, mai bloccare")
    args = ap.parse_args(argv)
    if args.best_effort:
        try:
            code = _embed(args, root, out_dir, embedder)
        except Exception as e:  # noqa: BLE001 — il close non si blocca mai per il RAG
            print(f"⚠ rag-embed saltato ({type(e).__name__}: {e}). Il close prosegue.", file=sys.stderr)
            return 0
        if code:
            print("⚠ embedding non aggiornati: il close prosegue (rilancia rag-embed.py più tardi).",
                  file=sys.stderr)
        return 0
    return _embed(args, root, out_dir, embedder)


def _embed(args, root, out_dir, embedder):
    root, out_dir = _paths(args, root, out_dir)
    embedder = embedder or get_embedder(root=root)
    include_restricted = load_rag_config(root)["include_restricted"]
    log = (lambda *_: None) if args.quiet else print

    if args.check:
        ok, reason = embedder.available()
        print(f"RAG embed: host {ollama_host(root)}, modello {embed_model()} → "
              f"{'ok' if ok else reason}")
        return 0 if ok else 2
    if not args.dry_run:
        ok, reason = embedder.available()
        if not ok:
            print(f"⚠ {reason}. Embedding non aggiornati; la ricerca usa le sole parole chiave.",
                  file=sys.stderr)
            return 2
    try:
        stats = update_embeddings(root, out_dir, embedder, include_restricted=include_restricted,
                                  rebuild=args.rebuild, dry_run=args.dry_run, log=log)
    except EmbedderUnavailable as e:
        print(f"⚠ {e}. Il progresso fatto finora è salvato; rilancia quando Ollama risponde.",
              file=sys.stderr)
        return 2
    if not args.quiet:
        verb = "da ricalcolare" if args.dry_run else "ricalcolati"
        print(f"RAG embed ({embedder.name}): {stats['embedded']} file {verb} "
              f"({stats['chunks']} pezzi), {stats['unchanged']} invariati, "
              f"{stats['removed']} rimossi{' — 🔴 inclusi' if include_restricted else ''}"
              f" → {db_path(out_dir)}")
    return 0


# --- rag-search ----------------------------------------------------------------------------

def format_results(results, json_output=False):
    if json_output:
        print(json.dumps(results, indent=2, ensure_ascii=False))
        return
    if not results:
        print("Nessun risultato.")
        return
    print(f"\n{len(results)} file rilevanti:\n")
    for i, r in enumerate(results, 1):
        matches = r.get("matches")
        match_str = ", ".join(matches[:6]) if isinstance(matches, list) else r.get("match", "")
        print(f"  {i}. {r['path']}")
        print(f"     Score: {r['score']} | Match: {match_str}")
        if r.get("heading"):
            print(f"     § {r['heading']}")
    print()


def search_main(argv=None, root=None, out_dir=None, embedder=None):
    ap = _parser("RAG Search — ricerca nell'indice locale")
    ap.add_argument("query", nargs="*", help="testo da cercare")
    ap.add_argument("--semantic", action="store_true", help="ricerca ibrida parole chiave + significato")
    ap.add_argument("--tag", help="cerca per tag")
    ap.add_argument("--related", help="file collegati a un file")
    ap.add_argument("--context", help="ricerca combinata (tag + testo + entità)")
    ap.add_argument("--limit", type=int, default=10)
    ap.add_argument("--json", action="store_true", help="output JSON")
    args = ap.parse_args(argv)
    root, out_dir = _paths(args, root, out_dir)
    cfg = load_rag_config(root)
    include_restricted, language = cfg["include_restricted"], cfg["language"]

    # Prima di rispondere si aggiorna l'indice a parole chiave (incrementale, ~0,2 s): un file
    # appena marcato 🔴, o un cambio di rag.include_restricted, non esce mai da un indice vecchio.
    try:
        build_index(root, out_dir, include_restricted=include_restricted)
    except OSError as e:
        print(f"⚠ indice non aggiornabile ({e}): cerco nell'ultimo indice salvato", file=sys.stderr)
    if not os.path.exists(os.path.join(out_dir, "tag-index.json")):
        print("Indice assente. Lancia prima: python3 tools/rag/rag-index.py", file=sys.stderr)
        return 1
    indices = load_indices(out_dir)
    allowed = set(indices.get("graph", {}).get("nodes", {}))

    def visible(results):
        return [r for r in results if (include_restricted or not is_restricted(r["path"], None, root))
                and r["path"] in allowed]

    query = args.context or " ".join(args.query)
    if args.tag:
        results = collapse_translations(visible(search_tags(indices["tag-index"], args.tag)), allowed,
                                        language)[:max(args.limit, 50)]
    elif args.related:
        results = visible(search_related(indices["graph"], args.related))
    elif args.semantic and query:
        results, _mode, warn = hybrid_search(indices, out_dir, embedder or get_embedder(root=root), query,
                                             limit=args.limit, include_restricted=include_restricted,
                                             root=root, language=language)
        if warn:
            print(f"⚠ {warn}", file=sys.stderr)
    elif query:
        results = collapse_translations(
            context_search(indices, query, limit=0, include_restricted=include_restricted, root=root),
            allowed, language)[:args.limit]
    else:
        ap.print_help()
        return 0
    format_results(results, args.json)
    return 0


# --- rag-refresh ---------------------------------------------------------------------------

def refresh_main(argv=None, root=None, out_dir=None, embedder=None):
    """Fine sessione: indice a parole chiave + embedding incrementali. Esce sempre 0."""
    ap = _parser("RAG refresh — indice e embedding, mai bloccante")
    args = ap.parse_args(argv)
    root, out_dir = _paths(args, root, out_dir)
    try:
        index_main(["--quiet"], root=root, out_dir=out_dir)
    except Exception as e:  # noqa: BLE001
        print(f"⚠ rag-index non aggiornato ({type(e).__name__}: {e}). Si prosegue.", file=sys.stderr)
    return embed_main(["--best-effort", "--quiet"], root=root, out_dir=out_dir, embedder=embedder)
