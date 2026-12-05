"""Privacy tier dell'indice RAG: quali file sono 🔴 RESTRICTED e quali restano sempre fuori.

L'indice resta sulla macchina (system/rag/ è gitignored), quindi i file 🔴 POSSONO entrare
nella ricerca locale, ma solo con `rag.include_restricted: true` nel file di config del repo.
Default: false. `local/` (scratch personale, gitignored) resta fuori in ogni caso.

Regole fisse: `vault/` a ogni profondità e `local/` alla radice (non `os/local/`). Le regole del repo (prefissi e pattern) vengono da
`config/rag-profile.json` (vedi profile.py). Ogni funzione accetta `root` per leggere il
profilo del repo giusto; senza `root` vale il repo che contiene questo modulo.
"""
from pathlib import Path

from .profile import ALWAYS_EXCLUDED_PREFIXES, load_profile

DEFAULT_ROOT = Path(__file__).resolve().parent.parent.parent
PRIVACY_KEYS = ("privacy_tier", "privacy-tier", "privacy", "tier")


def norm_path(rel_path):
    """Percorso relativo al repo: niente `./`, `../`, `/` iniziali, separatori `/`."""
    p = str(rel_path).replace("\\", "/").strip()
    while True:
        for lead in ("./", "../", "/"):
            if p.startswith(lead):
                p = p[len(lead):]
                break
        else:
            return p


def normalize_link(value):
    """Un `related:` o un wikilink come percorso: '[[vault/x|y]]' → 'vault/x'."""
    v = str(value).strip().strip("'\"").strip()
    if v.startswith("[[") and v.endswith("]]"):
        v = v[2:-2]
    v = v.split("|", 1)[0].split("#", 1)[0].strip()
    return norm_path(v)


def _privacy_values(value):
    if isinstance(value, str):
        return [value]
    if isinstance(value, (list, tuple)):
        return [v for v in value if isinstance(v, str)]
    if isinstance(value, dict):
        return [v for v in value.values() if isinstance(v, str)] + [k for k in value if isinstance(k, str)]
    return []


def restricted_by_frontmatter(frontmatter):
    for key, value in (frontmatter or {}).items():
        if not isinstance(key, str) or key.strip().lower() not in PRIVACY_KEYS:
            continue
        for v in _privacy_values(value):
            if "RESTRICTED" in v.upper() or "🔴" in v:
                return True
    return False


def is_restricted(rel_path, frontmatter=None, root=None):
    """True se il file è 🔴 RESTRICTED (cartella, nome o frontmatter) oppure in local/."""
    prof = load_profile(root or DEFAULT_ROOT)
    p = norm_path(rel_path)
    if p.lower().startswith(prof.restricted_prefixes):
        return True
    if any(rx.search(p) for rx in prof.restricted_patterns):
        return True
    return restricted_by_frontmatter(frontmatter)


def is_always_excluded(rel_path):
    p = norm_path(rel_path).lower()
    return p.startswith(ALWAYS_EXCLUDED_PREFIXES) or p.rstrip("/") in {x.rstrip("/") for x in ALWAYS_EXCLUDED_PREFIXES}


def is_indexable(rel_path, frontmatter=None, include_restricted=False, root=None):
    """True se il file può entrare nell'indice locale con la config corrente."""
    if is_always_excluded(rel_path):
        return False
    if include_restricted:
        return True
    return not is_restricted(rel_path, frontmatter, root)
