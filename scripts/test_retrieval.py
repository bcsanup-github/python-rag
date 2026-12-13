import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from app.retriever import Retriever

retriever = Retriever()
questions = json.loads(Path("questions.json").read_text(encoding="utf-8"))

for q in questions:
    results = retriever.search(q["question"], k=10)
    docs = [c.document for c, _ in results]
    exp = q["source_document"]
    rank = docs.index(exp) + 1 if exp in docs else None
    print(f"{q['id']}: expected doc rank = {rank}  (top score {results[0][1]:.3f})")