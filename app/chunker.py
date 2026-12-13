import re
from dataclasses import dataclass
from pathlib import Path

from app.config import DOCS_DIR

HEADING_RE = re.compile(r"^(#{1,3})\s+(.+?)\s*$")
DISCLAIMER_RE = re.compile(r"^\*.*(fictional|בדיונית).*\*$")


@dataclass
class Chunk:
    document: str   
    heading: str    
    text: str       

    @property
    def embed_text(self) -> str:
        """Text  embed: heading context + body."""
        return f"{self.heading}\n{self.text}"


def chunk_document(path: Path) -> list[Chunk]:
    lines = path.read_text(encoding="utf-8").splitlines()

    title = ""
    h2 = ""
    h3 = ""
    body: list[str] = []
    chunks: list[Chunk] = []

    def flush():
        text = "\n".join(body).strip()
        if text:
            parts = [p for p in (title, h2, h3) if p]
            chunks.append(Chunk(path.name, " > ".join(parts), text))
        body.clear()

    for line in lines:
        if DISCLAIMER_RE.match(line.strip()):
            continue
        m = HEADING_RE.match(line)
        if m:
            flush()
            level, name = len(m.group(1)), m.group(2)
            if level == 1:
                title, h2, h3 = name, "", ""
            elif level == 2:
                h2, h3 = name, ""
            else:
                h3 = name
        else:
            body.append(line)
    flush()
    return chunks


def load_all_chunks() -> list[Chunk]:
    chunks: list[Chunk] = []
    for path in sorted(DOCS_DIR.glob("*.md")):
        chunks.extend(chunk_document(path))
    return chunks