import numpy as np
import faiss
from openai import OpenAI

from .embeddings import EmbeddingClient


class Retriever:
    """Adaptive top-k similarity search against a FAISS index."""

    def __init__(self, index: faiss.Index, records: list[dict], embedder: EmbeddingClient):
        self.index = index
        self.records = records
        self.embedder = embedder

    def search(self, question: str, topK: int) -> list[dict]:
        qemb = self.embedder.embed(question)
        qnorm = qemb / np.linalg.norm(qemb)
        scores, indices = self.index.search(np.array([qnorm]), topK)
        return [self.records[idx] for idx in indices[0]]


class PromptBuilder:
    """Builds the catalog-assistant prompt from retrieved hits."""

    def build(self, question: str, hits: list[dict]) -> str:

        context = "".join(
            f"[{h.get('pageNumber', h.get('source'))}]\n{h['text']}\n\n---\n" for h in hits
        )
        return f"""
You are a catalog assistant responsible for retrieving accurate information from the provided catalog pages.

Use ONLY the catalog pages below to answer the user's request.
If information appears across multiple pages, combine it.
Do NOT add outside knowledge or assumptions.

Always cite the page number in parentheses after each fact.
If the requested information is not found in the catalog, say "Not found in catalog."

Catalog pages:
{context}

User request:
{question}

Provide a clear and concise response with appropriate page citations.
"""


class CatalogAssistant:
    """Adaptive retrieval + answer synthesis over a catalog FAISS index."""

    NOTFOUND = "Not found in catalog."

    def __init__(self, retriever: Retriever, llmClient: OpenAI, model: str, promptBuilder: PromptBuilder = None, debug: bool = False):
        self.retriever = retriever
        self.llmClient = llmClient
        self.model = model
        self.promptBuilder = promptBuilder or PromptBuilder()
        self.debug = debug

    def ask(self, question: str, startK: int = 5, maxK: int = 80, step: int = 10) -> str:
        topK = startK
        while topK <= maxK:
            answer = self.runQuery(question, topK)
            if self.NOTFOUND not in answer:
                return answer
            topK += step
        return "Not found in catalog after searching up to top_k=60."

    def runQuery(self, question: str, topK: int) -> str:
        hits = self.retriever.search(question, topK)
        if self.debug:
            self.printDebug(topK, hits)
        prompt = self.promptBuilder.build(question, hits)
        resp = self.llmClient.chat.completions.create(
            model=self.model,
            messages=[
                {"role": "system", "content": "You are a precise, citation-minded assistant."},
                {"role": "user", "content": prompt},
            ],
        )
        return resp.choices[0].message.content

    def printDebug(self, topK, hits):
        print(f"\nRetrieval with topK={topK}")
        for h in hits:
            print(f"=== {h.get('pageNumber', h.get('source'))} ===")
            print(h["text"][:500], "\n---\n")