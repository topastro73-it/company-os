"""Divide un .md in pezzi per titolo/paragrafo (~500–800 token, con sovrapposizione)."""
import re

CHUNKER_VERSION = "1"   # cambiarlo forza il ricalcolo di tutti gli embedding
CHARS_PER_TOKEN = 4     # stima grossolana, adeguata a testo IT/EN
MAX_TOKENS = 700        # tetto del pezzo
MIN_TOKENS = 500        # un nuovo titolo chiude il pezzo solo sopra questa soglia
OVERLAP_TOKENS = 80     # coda ripetuta nel pezzo successivo (solo nei tagli per dimensione)

HEADING_RE = re.compile(r"^(#{1,6})\s+(.*?)\s*#*\s*$")


def estimate_tokens(text):
    return max(1, len(text) // CHARS_PER_TOKEN)


def split_blocks(body):
    """Paragrafi (separati da righe vuote) con il percorso dei titoli in cui stanno."""
    blocks, stack, buf, in_code = [], [], [], False

    def flush():
        text = "\n".join(buf).strip()
        if text:
            blocks.append({"heading": " > ".join(t for _, t in stack), "text": text, "is_heading": False})
        buf.clear()

    for line in body.split("\n"):
        if line.strip().startswith("```"):
            in_code = not in_code
            buf.append(line)
            continue
        m = None if in_code else HEADING_RE.match(line)
        if m:
            flush()
            level, title = len(m.group(1)), m.group(2).strip()
            while stack and stack[-1][0] >= level:
                stack.pop()
            stack.append((level, title))
            blocks.append({"heading": " > ".join(t for _, t in stack), "text": line.strip(), "is_heading": True})
        elif not in_code and not line.strip():
            flush()
        else:
            buf.append(line)
    flush()
    return blocks


def _split_long(text, max_tokens, overlap_tokens):
    """Finestre di parole entro il tetto di caratteri, con coda sovrapposta."""
    max_chars, overlap_chars = max_tokens * CHARS_PER_TOKEN, overlap_tokens * CHARS_PER_TOKEN
    words, out, i = text.split(), [], 0
    while i < len(words):
        j, size = i, 0
        while j < len(words) and (j == i or size + len(words[j]) + 1 <= max_chars):
            size += len(words[j]) + 1
            j += 1
        out.append(" ".join(words[i:j]))
        if j >= len(words):
            break
        back, k = 0, j
        while k > i + 1 and back + len(words[k - 1]) + 1 <= overlap_chars:
            k -= 1
            back += len(words[k]) + 1
        i = k
    return out


def chunk_markdown(body, max_tokens=MAX_TOKENS, min_tokens=MIN_TOKENS, overlap_tokens=OVERLAP_TOKENS):
    """Ritorna [{ord, heading, text}]."""
    chunks, cur, cur_tok = [], [], 0

    def emit():
        if any(not b["is_heading"] for b in cur):
            chunks.append({"ord": len(chunks), "heading": cur[0]["heading"],
                           "text": "\n\n".join(b["text"] for b in cur)})

    def tail():
        kept, tok = [], 0
        for b in reversed(cur):
            t = estimate_tokens(b["text"])
            if b["is_heading"] or tok + t > overlap_tokens:
                break
            kept.insert(0, b)
            tok += t
        if not kept and cur and not cur[-1]["is_heading"]:
            # paragrafo più lungo della sovrapposizione: se ne ripete la coda (parole intere)
            words, tail_words, size = cur[-1]["text"].split(), [], 0
            for w in reversed(words):
                if size + len(w) + 1 > overlap_tokens * CHARS_PER_TOKEN:
                    break
                tail_words.insert(0, w)
                size += len(w) + 1
            if tail_words:
                kept = [{"heading": cur[-1]["heading"], "text": " ".join(tail_words), "is_heading": False}]
                tok = estimate_tokens(kept[0]["text"])
        return kept, tok

    for b in split_blocks(body):
        t = estimate_tokens(b["text"])
        if t > max_tokens:
            emit()
            cur, cur_tok = [], 0
            for piece in _split_long(b["text"], max_tokens, overlap_tokens):
                chunks.append({"ord": len(chunks), "heading": b["heading"], "text": piece})
            continue
        if cur and b["is_heading"] and cur_tok >= min_tokens:
            emit()
            cur, cur_tok = [], 0
        elif cur and cur_tok + t > max_tokens:
            emit()
            cur, cur_tok = tail()
        cur.append(b)
        cur_tok += t
    emit()
    return chunks
