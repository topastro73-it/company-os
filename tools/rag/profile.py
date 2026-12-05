"""Profilo del repo: le sole parti del RAG che cambiano da un repo all'altro (ADR-004, ADR-008).

Il modulo `tools/rag/` è identico in ogni repo (copia bloccata dal MANIFEST). Ciò che è
specifico del repo vive in `config/rag-profile.json`, fuori dal modulo:

    {
      "repo": "nome-del-repo",
      "master": false,                       # true solo nel repo master del modulo
      "restricted_prefixes": ["company/finance/"],
      "restricted_patterns": ["(^|/)private/", "-signed-"],
      "config_file": "config/company.yaml",  # dove sta `rag: include_restricted: true`
      "env_include_restricted": false        # true = vale anche RAG_INCLUDE_RESTRICTED=1|0
    }

Sono 🔴 in ogni repo e non si possono togliere (il profilo può solo aggiungerne): ogni cartella
`vault/` a qualunque profondità, `local/` solo alla radice del repo (lo scratch personale,
gitignorato) e gli altri pattern di BASE_RESTRICTED_PATTERNS (private/, -signed-, iban-, cf-,
cap-table). Una cartella `local/` più in basso, per esempio `os/local/` (varianti d'istanza:
regole e agenti), non è 🔴 e si indicizza. Prefissi e pattern valgono senza distinzione di maiuscole.
"""
import json
import re
from pathlib import Path

PROFILE_FILE = Path("config") / "rag-profile.json"

# Fissi, non sovrascrivibili dal profilo.
BASE_RESTRICTED_PREFIXES = ("vault/", "local/")
BASE_RESTRICTED_PATTERNS = (
    r"(^|/)vault(/|$)",         # vault/ a qualunque profondità
    r"^local(/|$)",             # local/ solo alla radice (scratch personale); os/local/ si indicizza
    r"(^|/)private(/|$)",       # cartelle private (es. partners/*/private/)
    r"-signed-",                # documenti firmati
    r"(^|/)iban-",
    r"(^|/)cf-",
    r"cap-table",
)
ALWAYS_EXCLUDED_PREFIXES = ("local/",)   # fuori anche con include_restricted: true

DEFAULTS = {
    "repo": "",
    "master": False,
    "restricted_prefixes": [],
    "restricted_patterns": [],
    "config_file": "config/company.yaml",
    "env_include_restricted": False,
}

_CACHE = {}


class Profile:
    def __init__(self, data):
        self.data = data
        self.repo = data["repo"]
        self.master = data["master"] is True
        self.config_file = data["config_file"]
        self.env_include_restricted = data["env_include_restricted"] is True
        extra = tuple(str(p).strip().lower() for p in data["restricted_prefixes"] if str(p).strip())
        self.restricted_prefixes = BASE_RESTRICTED_PREFIXES + tuple(
            p if p.endswith("/") else p + "/" for p in extra)
        self.restricted_patterns = tuple(
            re.compile(p, re.I) for p in BASE_RESTRICTED_PATTERNS + tuple(data["restricted_patterns"]))


def load_profile(root):
    """Profilo del repo in `root`. File assente → solo le regole fisse (vault/, local/ alla radice)."""
    path = Path(root) / PROFILE_FILE
    try:
        key = (str(path.resolve()), path.stat().st_mtime_ns)
    except OSError:
        key = (str(path), None)
    if key not in _CACHE:
        data = dict(DEFAULTS)
        if key[1] is not None:
            loaded = json.loads(path.read_text(encoding="utf-8"))
            if not isinstance(loaded, dict):
                raise ValueError(f"{PROFILE_FILE}: atteso un oggetto JSON")
            unknown = set(loaded) - set(DEFAULTS)
            if unknown:
                raise ValueError(f"{PROFILE_FILE}: chiavi sconosciute {sorted(unknown)}")
            data.update(loaded)
        _CACHE[key] = Profile(data)
    return _CACHE[key]
