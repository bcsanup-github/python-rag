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
        q = self.model.encode(
            [f"query: {question}"], normalize_embeddings=True
        )[0]
        scores = self.matrix @ q
        top = np.argsort(scores)[::-1][:k]
        return [(self.chunks[i], float(scores[i])) for i in top]