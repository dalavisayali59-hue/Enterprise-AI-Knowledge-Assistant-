import numpy as np

class EmbeddingManager:
    """
    Sentence Transformers Embedding Manager for vectorizing text chunks.
    Includes robust fallback vectorizer when PyTorch/SentenceTransformers is building.
    """
    def __init__(self, model_name="all-MiniLM-L6-v2"):
        self.model_name = model_name
        self.model = None
        self._init_model()

    def _init_model(self):
        try:
            from sentence_transformers import SentenceTransformer
            self.model = SentenceTransformer(self.model_name)
        except Exception as e:
            print(f"[INFO] SentenceTransformer loading error ({e}). Using dense hash-embedding fallback.")
            self.model = None

    def embed_documents(self, texts):
        """Generate embedding vectors for a list of document texts."""
        if self.model is not None:
            embeddings = self.model.encode(texts, show_progress_bar=False)
            return embeddings.tolist() if isinstance(embeddings, np.ndarray) else embeddings
        else:
            return [self._hash_vector(t) for t in texts]

    def embed_query(self, text):
        """Generate embedding vector for a single query text."""
        if self.model is not None:
            embedding = self.model.encode(text, show_progress_bar=False)
            return embedding.tolist() if isinstance(embedding, np.ndarray) else embedding
        else:
            return self._hash_vector(text)

    def _hash_vector(self, text, dim=384):
        """Fallback deterministic 384-dim normalized vector based on character frequencies."""
        vec = np.zeros(dim, dtype=np.float32)
        for i, char in enumerate(text.lower()):
            idx = (ord(char) * (i + 1)) % dim
            vec[idx] += 1.0
        norm = np.linalg.norm(vec)
        if norm > 0:
            vec = vec / norm
        return vec.tolist()
