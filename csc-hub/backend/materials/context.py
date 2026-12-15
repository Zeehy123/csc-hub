"""Pick which parts of a long material to send to the AI."""
import re


def chunk(text: str, size: int = 2000):
    chunks, cur = [], ''
    for para in re.split(r'\n\s*\n', text):
        if cur and len(cur) + len(para) + 2 > size:
            chunks.append(cur)
            cur = para
        else:
            cur = f'{cur}\n\n{para}' if cur else para
        while len(cur) > size * 2:        # a huge paragraph with no breaks
            chunks.append(cur[:size])
            cur = cur[size:]
    if cur:
        chunks.append(cur)
    return chunks


def select_context(text: str, limit: int, focus: str = '') -> str:
    """Return at most ~`limit` characters.

    With a `focus` (a question or topic) the most relevant chunks are chosen.
    Without one, chunks are sampled evenly so the whole document is represented.
    """
    if len(text) <= limit:
        return text
    chunks = chunk(text)
    if focus:
        words = set(re.findall(r'[a-z0-9]{3,}', focus.lower()))
        order = sorted(range(len(chunks)), key=lambda i: (-sum(w in chunks[i].lower() for w in words), i))
    else:
        n = max(1, limit // max(1, len(text) // len(chunks)))
        step = len(chunks) / n
        order = list(dict.fromkeys(int(i * step) for i in range(n)))
    picked, total = [], 0
    for i in order:
        if total + len(chunks[i]) > limit:
            continue
        picked.append(i)
        total += len(chunks[i]) + 7
    if not picked:
        return text[:limit]
    return '\n\n[...]\n\n'.join(chunks[i] for i in sorted(picked))
