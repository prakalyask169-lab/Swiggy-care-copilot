import re

SECTION = re.compile(r"^## (P\d{2}) - (.+)$", re.MULTILINE)


def read_policies(path="data/raw/policies.md"):
    """Return the whole policy handbook as one string"""
    with open(path, encoding="utf-8") as f:
        return f.read()


def section_chunks(text):
    """One chunk per policy section (P01 to P12), keeping the policy ID"""
    matches = list(SECTION.finditer(text))
    chunks = []
    for i, m in enumerate(matches):
        end = matches[i + 1].start() if i + 1 < len(matches) else len(text)
        chunks.append({"chunk_id": m.group(1), "policy_id": m.group(1),
                       "text": text[m.start():end].strip(),
                       "start": m.start(), "end": end})
    return chunks


def fixed_chunks(text, size=200):
    """Cut the whole handbook into chunks of 200 characters"""
    chunks = []
    for n, start in enumerate(range(0, len(text), size), 1):
        piece = text[start:start + size]
        chunks.append({"chunk_id": "F%03d" % n, "policy_id": None,
                       "text": piece, "start": start,
                       "end": start + len(piece)})
    return chunks