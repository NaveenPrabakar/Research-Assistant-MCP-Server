import pickle

import numpy as np
import faiss

from .embeddings import EmbeddingClient


class FaissIndexBuilder:
    """Embeds records and builds/persists a cosine-similarity FAISS index."""

    def __init__(self, embedder: EmbeddingClient):
        self.embedder = embedder

    def build(self, records: list[dict]) -> faiss.Index:
        for r in records:
            r["embedding"] = self.embedder.embed(r["text"])
        dim = len(records[0]["embedding"])
        index = faiss.IndexFlatIP(dim)
        embs = np.stack([r["embedding"] / np.linalg.norm(r["embedding"]) for r in records])
        index.add(embs)
        return index

    @staticmethod
    def save(index: faiss.Index, records: list[dict], indexPath: str, metadataPath: str):
        faiss.write_index(index, indexPath)
        with open(metadataPath, "wb") as f:
            pickle.dump(records, f)