import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from app.llm import translate_question
from app.retriever import Retriever

question = sys.argv[1]
translated = translate_question(question)
print("Original  :", question)
print("Translated:", translated)
print()

retriever = Retriever()
for chunk, score in retriever.search_multi([question, translated], k=8):
    print(f"{score:.3f}  {chunk.document}  |  {chunk.heading}")