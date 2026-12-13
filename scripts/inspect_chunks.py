import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from app.chunker import load_all_chunks

chunks = load_all_chunks()
print(f"Total chunks: {len(chunks)}\n")
for c in chunks[:6]:
    print(f"[{c.document}] {c.heading}")
    print(c.text[:150].replace("\n", " "))
    print("-" * 40)

names = sorted({c.document for c in chunks})
print(f"\n{len(names)} documents:")
for n in names:
    print(" ", n)