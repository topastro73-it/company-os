"""Scansione dei .md del repo con filtro privacy (base: il primo rag-index.py dei company-os)."""
import os
import re
from collections import defaultdict

from .privacy import is_always_excluded, is_indexable, is_restricted

EXCLUDED_DIRS = {
    ".git", ".obsidian", "node_modules", ".env", ".venv", "venv",
    "system/rag", ".claude", ".vscode", ".github", ".astrocode", "__pycache__",
}
EXCLUDED_FILES = {"README.md"}


def parse_frontmatter(content):
    """Frontmatter YAML minimale, senza dipendenze. Ritorna (dict, body)."""
    content = content.lstrip("\ufeff")   # BOM prima del frontmatter
    if not content.startswith("---"):
        return {}, content
    end = content.find("\n---", 3)
    if end == -1:
        return {}, content
    fm_text = content[3:end].strip()
    body = content[end + 4:].strip()

    fm = {}
    current_key = None
    current_list = None
    for raw_line in fm_text.split("\n"):
        line = raw_line.rstrip()
        if not line or line.lstrip().startswith("#"):
            continue
        if line.lstrip().startswith("- ") and current_key:
            if current_list is None:
                current_list = []
                fm[current_key] = current_list
            current_list.append(line.lstrip()[2:].strip().strip("'\""))
            continue
        if line.startswith((" ", "\t")) and current_key and isinstance(fm.get(current_key), dict):
            sub = line.strip()
            if ":" in sub:
                k, _, v = sub.partition(":")
                k, v = k.strip(), v.strip()
                if v.startswith("[") and v.endswith("]"):
                    fm[current_key][k] = [x.strip().strip("'\"") for x in v[1:-1].split(",") if x.strip()]
                else:
                    fm[current_key][k] = v.strip("'\"") if v else None
            continue
        if ":" in line and not line.startswith((" ", "\t")):
            key, _, value = line.partition(":")
            key, value = key.strip(), value.strip()
            current_key = key
            current_list = None
            if value:
                if value.startswith("[") and value.endswith("]"):
                    fm[key] = [v.strip().strip("'\"") for v in value[1:-1].split(",") if v.strip()]
                else:
                    fm[key] = value.strip("'\"")
            else:
                fm[key] = {}
    return fm, body


def extract_wikilinks(content):
    return re.findall(r"\[\[([^\]|#]+)(?:[#|][^\]]*)?\]\]", content)


STOPWORDS = {
    'il', 'lo', 'la', 'le', 'gli', 'un', 'una', 'uno', 'di', 'da', 'in', 'a',
    'con', 'su', 'per', 'tra', 'fra', 'del', 'della', 'delle', 'dei', 'degli',
    'al', 'alla', 'alle', 'ai', 'nel', 'nella', 'nelle', 'nei', 'che', 'non',
    'come', 'sono', 'essere', 'questo', 'questa', 'questi', 'queste', 'anche',
    'piu', 'ogni', 'solo', 'puo', 'deve', 'fatto', 'fare', 'quando', 'dove',
    'cosa', 'quale', 'quali', 'tutto', 'tutti', 'molto', 'sempre', 'prima',
    'dopo', 'perche', 'senza', 'proprio', 'altro', 'altri',
    'the', 'an', 'is', 'are', 'was', 'were', 'be', 'been', 'being',
    'have', 'has', 'had', 'does', 'did', 'will', 'would', 'could',
    'should', 'may', 'might', 'must', 'shall', 'can', 'need',
    'to', 'of', 'for', 'on', 'with', 'at', 'by', 'from', 'as',
    'into', 'through', 'during', 'before', 'after', 'above', 'below',
    'and', 'but', 'or', 'nor', 'not', 'so', 'yet', 'both', 'either',
    'this', 'that', 'these', 'those', 'what', 'which', 'who', 'whom',
    'here', 'there', 'then', 'than', 'just', 'also', 'some', 'any',
    'all', 'each', 'every', 'other', 'such', 'only', 'own', 'same',
    'about', 'against', 'between', 'up', 'down', 'out', 'off', 'over',
    'under', 'again', 'further', 'once', 'more', 'most', 'very',
}


def extract_keywords(text, min_length=4, top_n=30):
    text = re.sub(r"```[\s\S]*?```", " ", text)
    text = re.sub(r"`[^`]*`", " ", text)
    text = re.sub(r"https?://\S+", " ", text)
    text = re.sub(r"[#*_`\[\](){}|><=+\-/\\:;,.!?\"']", " ", text)
    words = text.lower().split()
    freq = defaultdict(int)
    for w in words:
        if len(w) >= min_length and w not in STOPWORDS and w.isalpha():
            freq[w] += 1
    return dict(sorted(freq.items(), key=lambda x: -x[1])[:top_n])


def is_excluded(rel_path):
    parts = rel_path.replace("\\", "/").split("/")
    for exc in EXCLUDED_DIRS:
        exc_parts = exc.split("/")
        if parts[:len(exc_parts)] == exc_parts or exc in parts:
            return True
    return False


def _symlink_escapes(root, rel, include_restricted):
    """Un link simbolico che punta fuori dal repo o a un file non indicizzabile (es. vault/)."""
    full = os.path.join(str(root), rel)
    if not os.path.islink(full):
        return False
    real_root = os.path.realpath(str(root))
    target = os.path.relpath(os.path.realpath(full), real_root).replace("\\", "/")
    return target.startswith("../") or target == ".." or \
        not is_indexable(target, None, include_restricted, root)


def iter_markdown_paths(root, include_restricted=False):
    """Percorsi relativi dei .md candidati (filtro per cartella/nome; il frontmatter dopo)."""
    root = str(root)
    for dirpath, dirs, filenames in os.walk(root):   # followlinks=False: niente cartelle-link
        rel_root = os.path.relpath(dirpath, root).replace("\\", "/")
        if rel_root != ".":
            if is_excluded(rel_root) or is_always_excluded(rel_root + "/") or \
                    (not include_restricted and is_restricted(rel_root + "/", None, root)):
                dirs[:] = []
                continue
        dirs[:] = sorted(d for d in dirs if not d.startswith(".") and d not in {"node_modules", "venv"})
        for fname in sorted(filenames):
            if not fname.endswith(".md") or fname in EXCLUDED_FILES:
                continue
            rel = fname if rel_root == "." else f"{rel_root}/{fname}"
            if is_excluded(rel) or not is_indexable(rel, None, include_restricted, root):
                continue
            if _symlink_escapes(root, rel, include_restricted):
                continue
            yield rel


def read_markdown(root, rel):
    """Ritorna (content, frontmatter, body) oppure None se il file non è leggibile."""
    try:
        with open(os.path.join(str(root), rel), "r", encoding="utf-8") as f:
            content = f.read()
    except (OSError, UnicodeDecodeError):
        return None
    fm, body = parse_frontmatter(content)
    return content, fm, body


def iter_markdown(root, include_restricted=False):
    """Yield (rel, content, frontmatter, body) dei file indicizzabili, frontmatter compreso."""
    for rel in iter_markdown_paths(root, include_restricted):
        got = read_markdown(root, rel)
        if got is None:
            continue
        content, fm, body = got
        if is_indexable(rel, fm, include_restricted, root):
            yield rel, content, fm, body
