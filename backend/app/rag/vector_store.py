"""Fast dense vector store with cosine similarity search and disk persistence."""

import pickle
from pathlib import Path
import numpy as np
from app.utils.logger import get_logger

logger = get_logger(__name__)


class DenseVectorStore:
    """In-memory + disk-persisted dense vector store for sub-10ms similarity search."""

    def __init__(self) -> None:
        self.embeddings: np.ndarray | None = None
        self.chunks_metadata: list[dict] = []

    def build(self, embeddings: np.ndarray, chunks: list[dict]) -> None:
        """Index normalized embeddings and chunk metadata."""
        self.embeddings = embeddings.astype("float32")
        self.chunks_metadata = list(chunks)
        logger.info("Indexed %d dense vectors (dim=%s).", len(chunks), embeddings.shape[1] if len(embeddings) else 0)

    def search(self, query_embedding: np.ndarray, k: int = 5) -> list[tuple[dict, float]]:
        """Return top-k (chunk, cosine_similarity) pairs."""
        if self.embeddings is None or len(self.chunks_metadata) == 0:
            return []

        q = query_embedding.astype("float32").reshape(-1)
        scores = self.embeddings @ q
        top_k = min(k, len(scores))
        top_indices = np.argsort(scores)[::-1][:top_k]

        results: list[tuple[dict, float]] = []
        for idx in top_indices:
            sim = float(np.clip((scores[idx] + 1.0) / 2.0, 0.0, 1.0))
            results.append((self.chunks_metadata[int(idx)], sim))
        return results

    def save(self, directory: str | Path) -> None:
        """Persist vector store to disk."""
        path = Path(directory)
        path.mkdir(parents=True, exist_ok=True)
        with open(path / "vector_store.pkl", "wb") as fh:
            pickle.dump(
                {"embeddings": self.embeddings, "chunks": self.chunks_metadata}, fh
            )

    def load(self, directory: str | Path) -> None:
        """Load vector store from disk."""
        with open(Path(directory) / "vector_store.pkl", "rb") as fh:
            data = pickle.load(fh)
        self.embeddings = data["embeddings"]
        self.chunks_metadata = data["chunks"]
