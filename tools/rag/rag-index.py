#!/usr/bin/env python3
"""RAG Index — indice a parole chiave dei .md (tag, testo, grafo), incrementale.

Uso: python3 tools/rag/rag-index.py [--full] [--quiet]   → system/rag/ (gitignored)

Modulo comune RAG (tools/rag/, ADR-004/ADR-008): questo script è parte della copia bloccata da
tools/core/MANIFEST, identica in ogni repo. Opzioni e guida: tools/rag/README.md, tools/rag/cli.py.
"""
import os
import sys

# tools/ sul percorso: il pacchetto `rag` sta in tools/rag/
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from rag.cli import index_main as main  # noqa: E402

if __name__ == "__main__":
    sys.exit(main())
