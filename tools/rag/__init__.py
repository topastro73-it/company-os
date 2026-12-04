"""RAG locale di company-os: indice a parole chiave + livello semantico (Ollama).

Modulo comune del core (ADR-004, ADR-008): il master è company-os (`"master": true` in
`config/rag-profile.json`); nelle istanze è una copia identica, bloccata da `tools/core/MANIFEST`
(controllo: `python3 tools/core/sync.py --check`). Le regole del singolo repo stanno in
`config/rag-profile.json`. Solo standard library Python (SQLite incluso). L'indice vive in
`system/rag/`, gitignored. Guida: `tools/rag/README.md`.
"""
from pathlib import Path


def _version():
    """Versione del core: `# version` di tools/core/MANIFEST, altrimenti "dev"."""
    manifest = Path(__file__).resolve().parent.parent / "core" / "MANIFEST"
    try:
        for line in manifest.read_text(encoding="utf-8").splitlines():
            if line.startswith("# version "):
                return line[len("# version "):].strip()
    except OSError:
        pass
    return "dev"


VERSION = _version()
