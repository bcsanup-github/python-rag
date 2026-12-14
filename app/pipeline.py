from app.llm import generate_answer
from app.retriever import Retriever

MIN_SCORE = 0.75  # guard for totally off-topic questions only
MAX_SOURCES = 5


class Pipeline:
    def __init__(self):
        self.retriever = Retriever()

    def ask(self, question: str) -> dict:
        results = self.retriever.search(question)
        if not results or results[0][1] < MIN_SCORE:
            return {
                "answer": "I could not find this information in the documents.",
                "answerable": False,
                "sources": [],
            }

        chunks = [c for c, _ in results]
        out = generate_answer(question, chunks)

        sources = []
        if out["answerable"]:
            for n in out["used"]:
                if 1 <= n <= len(chunks):
                    c = chunks[n - 1]
                    sources.append({"document": c.document, "passage": c.text})
            sources = sources[:MAX_SOURCES]

        return {
            "answer": out["answer"],
            "answerable": out["answerable"],
            "sources": sources,
        }