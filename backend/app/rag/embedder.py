"""Dense vector embedder with TF-IDF+SVD projection (deterministic & offline-ready)."""

import numpy as np
from sklearn.decomposition import TruncatedSVD
from sklearn.feature_extraction.text import TfidfVectorizer
from app.utils.logger import get_logger

logger = get_logger(__name__)


class DocumentEmbedder:
    """Generate L2-normalized dense embeddings for document chunks and queries."""

    def __init__(self, target_dim: int = 256) -> None:
        self.target_dim = target_dim
        self.vectorizer = TfidfVectorizer(
            ngram_range=(1, 2),
            max_features=8192,
            stop_words="english",
            sublinear_tf=True,
        )
        self.svd: TruncatedSVD | None = None
        self.is_fitted = False
        self.embedding_dim = target_dim

    def fit_transform_chunks(self, chunks: list[dict]) -> np.ndarray:
        """Fit dense projection on corpus chunks and return L2-normalized vectors."""
        contents = [c["content"] for c in chunks]
        if not contents:
            return np.zeros((0, self.target_dim), dtype="float32")

        tfidf_matrix = self.vectorizer.fit_transform(contents)
        n_samples, n_features = tfidf_matrix.shape
        effective_dim = min(self.target_dim, n_samples - 1, n_features - 1)

        if effective_dim >= 8:
            self.svd = TruncatedSVD(n_components=effective_dim, random_state=42)
            dense = self.svd.fit_transform(tfidf_matrix).astype("float32")
            self.embedding_dim = effective_dim
        else:
            dense = tfidf_matrix.toarray().astype("float32")
            self.svd = None
            self.embedding_dim = dense.shape[1]

        self.is_fitted = True
        return self._l2_normalize(dense)

    def embed_query(self, query: str) -> np.ndarray:
        """Transform a query string into the fitted dense embedding space."""
        if not self.is_fitted:
            return np.zeros(self.embedding_dim, dtype="float32")

        tfidf_vec = self.vectorizer.transform([query])
        if self.svd is not None:
            dense = self.svd.transform(tfidf_vec).astype("float32")
        else:
            dense = tfidf_vec.toarray().astype("float32")

        return self._l2_normalize(dense)[0]

    @staticmethod
    def _l2_normalize(vectors: np.ndarray) -> np.ndarray:
        norms = np.linalg.norm(vectors, axis=1, keepdims=True)
        norms = np.where(norms == 0, 1.0, norms)
        return (vectors / norms).astype("float32")
