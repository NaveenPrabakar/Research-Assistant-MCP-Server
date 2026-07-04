import numpy as np
from openai import OpenAI


class EmbeddingClient:
    """Wraps OpenAI embedding calls."""

    def __init__(self, client: OpenAI, model: str = "text-embedding-3-small"):
        self.client = client
        self.model = model

    def embed(self, text: str) -> np.ndarray:
        resp = self.client.embeddings.create(model=self.model, input=text)
        return np.array(resp.data[0].embedding, dtype="float32")