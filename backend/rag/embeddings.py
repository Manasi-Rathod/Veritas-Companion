import hashlib
import re
import numpy as np
from openai import OpenAI
from utils.settings import get_settings


class EmbeddingService:
    def __init__(self) -> None:
        self.settings = get_settings()
        self.client = OpenAI(api_key=self.settings.openai_api_key) if self.settings.openai_api_key else None
        self.dimension = 1536

    def embed(self, texts: list[str]) -> np.ndarray:
        if self.client:
            try:
                response = self.client.embeddings.create(
                    model=self.settings.openai_embedding_model,
                    input=texts,
                )
                vectors = [item.embedding for item in response.data]
                return np.array(vectors, dtype="float32")
            except Exception:
                self.client = None

        return np.array([self._local_embedding(text) for text in texts], dtype="float32")

    def _local_embedding(self, text: str) -> list[float]:
        vector = np.zeros(self.dimension, dtype="float32")
        for token in re.findall(r"[a-z0-9]+", text.lower()):
            digest = hashlib.sha256(token.encode("utf-8")).digest()
            index = int.from_bytes(digest[:4], "big") % self.dimension
            vector[index] += 1.0
        norm = np.linalg.norm(vector)
        if norm > 0:
            vector = vector / norm
        return vector.tolist()
