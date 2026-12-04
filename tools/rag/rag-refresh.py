#!/usr/bin/env python3
"""RAG Refresh — fine sessione: indice a parole chiave + embedding incrementali.

Uso: python3 tools/rag/rag-refresh.py   (esce sempre 0; i problemi diventano un avviso su stderr)

Modulo comune RAG (tools/rag/, ADR-004/ADR-008): questo script è parte della copia bloccata da
tools/core/MANIFEST, identica in ogni repo. Opzioni e guida: tools/rag/README.md, tools/rag/cli.py.
"""
import os
import sys

# tools/ sul percorso: il pacchetto `rag` sta in tools/rag/
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from rag.cli import refresh_main as main  # noqa: E402

if __name__ == "__main__":
    sys.exit(main())
