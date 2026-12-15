import numpy as np
from sentence_transformers import SentenceTransformer

from app.chunker import Chunk, load_all_chunks
from app.config import EMBEDDING_MODEL, TOP_K


class Retriever:
    def __init__(self):
        self.chunks: list[Chunk] = load_all_chunks()
        self.model = SentenceTransformer(EMBEDDING_MODEL)
        texts = [f"passage: {c.embed_text}" for c in self.chunks]
        # normalized vectors: dot product == cosine similarity
        self.matrix = self.model.encode(
            texts, normalize_embeddings=True, show_progress_bar=False
        )

    def search(self, question: str, k: int = TOP_K) -> list[tuple[Chunk, float]]:
        return self.search_multi([question], k)

    def search_multi(self, queries: list[str], k: int = TOP_K) -> list[tuple[Chunk, float]]:
        """Search with several phrasings (e.g. original + translation).
        Each chunk keeps its best score across all queries."""
        best = np.full(len(self.chunks), -1.0)
        for query in queries:
            q = self.model.encode(
                [f"query: {query}"], normalize_embeddings=True
            )[0]
            best = np.maximum(best, self.matrix @ q)
        top = np.argsort(best)[::-1][:k]
        return [(self.chunks[i], float(best[i])) for i in top]