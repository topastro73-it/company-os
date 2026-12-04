"""Percorsi e configurazione del RAG locale.

- Host di Ollama: env `OLLAMA_HOST`, poi `ollama_host:` in `local/rag.yaml` (config di questa
  macchina, gitignored), poi `rag.ollama_host` nel file di config del repo, poi il default.
- Modello: env `RAG_EMBED_MODEL`, default `bge-m3`.
- 🔴: `rag.include_restricted` nel file indicato da `config_file` del profilo; vale solo il
  letterale `true`. Se il profilo lo consente (`env_include_restricted`), anche
  `RAG_INCLUDE_RESTRICTED=1|true|0|false`.
"""
import os
import re
from pathlib import Path

from .profile import load_profile

REPO_ROOT = Path(__file__).resolve().parent.parent.parent
DEFAULT_OLLAMA_HOST = "http://localhost:11434"
DEFAULT_EMBED_MODEL = "bge-m3"
LOCAL_CONFIG = Path("local") / "rag.yaml"   # gitignored: impostazioni di questa macchina


def index_dir(root=None):
    return Path(root or REPO_ROOT) / "system" / "rag"


def _rag_block(text):
    m = re.search(r"^rag:[ \t]*\n((?:[ \t]+.*\n?|[ \t]*\n)*)", text, re.M)
    return m.group(1) if m else ""


def _value(block, key):
    m = re.search(r"^[ \t]+%s:[ \t]*['\"]?([^\s'\"#]+)" % re.escape(key), block, re.M)
    return m.group(1) if m else None


def _read(path):
    try:
        return path.read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError):
        return ""


def local_ollama_host(root=None):
    """`ollama_host:` da local/rag.yaml (config locale, mai nel repo), o None."""
    text = _read(Path(root or REPO_ROOT) / LOCAL_CONFIG)
    m = re.search(r"^ollama_host:[ \t]*['\"]?([^\s'\"#]+)", text, re.M)
    return m.group(1) if m else None


def repo_ollama_host(root=None):
    root = Path(root or REPO_ROOT)
    return _value(_rag_block(_read(root / load_profile(root).config_file)), "ollama_host")


def ollama_host(root=None):
    """Host di Ollama (vedi docstring del modulo). Accetta anche `host:port` senza schema."""
    host = (os.environ.get("OLLAMA_HOST") or local_ollama_host(root) or repo_ollama_host(root)
            or DEFAULT_OLLAMA_HOST).strip().rstrip("/")
    if not re.match(r"^https?://", host):
        host = "http://" + host
    # 0.0.0.0 è un indirizzo di bind del server: come client si parla con la macchina locale.
    return host.replace("://0.0.0.0", "://127.0.0.1")


def embed_model():
    return (os.environ.get("RAG_EMBED_MODEL") or DEFAULT_EMBED_MODEL).strip()


def load_rag_config(root=None):
    """Legge `rag:` dal file di config del profilo. include_restricted è vero solo se `true`."""
    root = Path(root or REPO_ROOT)
    prof = load_profile(root)
    cfg = {"include_restricted": False, "source": None, "language": "it"}
    # Un solo parser (niente PyYAML): vale solo `include_restricted: true` letterale, così
    # `yes`, `on`, `1` non accendono i 🔴 in modo diverso a seconda delle librerie installate.
    text = _read(root / prof.config_file)
    lang = re.search(r"^language:[ \t]*['\"]?([A-Za-z]+)", text, re.M)
    if lang and lang.group(1).lower() in ("it", "en"):
        cfg["language"] = lang.group(1).lower()   # lingua operativa: sceglie X.md o X.en.md
    value = _value(_rag_block(text), "include_restricted")
    if value is not None:
        cfg["include_restricted"] = value == "true"
        cfg["source"] = prof.config_file
    if prof.env_include_restricted:
        env = os.environ.get("RAG_INCLUDE_RESTRICTED", "").strip().lower()
        if env in ("1", "true"):
            cfg["include_restricted"], cfg["source"] = True, "RAG_INCLUDE_RESTRICTED"
        elif env in ("0", "false"):
            cfg["include_restricted"], cfg["source"] = False, "RAG_INCLUDE_RESTRICTED"
    return cfg
