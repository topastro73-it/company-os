#!/usr/bin/env python3
"""RAG Embed — livello semantico: pezzi dei .md → embedding con Ollama → SQLite.

Uso: python3 tools/rag/rag-embed.py [--rebuild|--full] [--dry-run] [--check] [--quiet] [--best-effort]

Modulo comune RAG (tools/rag/, ADR-004/ADR-008): questo script è parte della copia bloccata da
tools/core/MANIFEST, identica in ogni repo. Opzioni e guida: tools/rag/README.md, tools/rag/cli.py.
"""
import os
import sys

# tools/ sul percorso: il pacchetto `rag` sta in tools/rag/
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from rag.cli import embed_main as main  # noqa: E402

if __name__ == "__main__":
    sys.exit(main())
