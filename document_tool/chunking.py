class TextChunker:
    """Splits long text into overlapping chunks."""

    def __init__(self, chunkSize: int = 500, overlap: int = 100):
        self.chunkSize = chunkSize
        self.overlap = overlap

    def chunk(self, text: str) -> list[str]:
        chunks = []
        start = 0
        while start < len(text):
            end = start + self.chunkSize
            chunks.append(text[start:end])
            start += self.chunkSize - self.overlap
        return chunks

    def chunkDocuments(self, docs: list[dict]) -> list[dict]:
        """Expands {'source'/'pageNumber', 'text'} docs into chunk-level records."""
        allChunks = []
        for doc in docs:
            for i, chunk in enumerate(self.chunk(doc["text"])):
                record = {"chunkId": i, "text": chunk}
                if "source" in doc:
                    record["source"] = doc["source"]
                allChunks.append(record)
        return allChunks


if __name__ == "__main__":
    chunker = TextChunker(chunkSize=5, overlap=2)
    assert chunker.chunk("abcdefgh") == ["abcde", "defgh", "gh"]
    assert chunker.chunk("") == []
    docs = [{"source": "a.json", "text": "abcdefgh"}]
    chunked = chunker.chunkDocuments(docs)
    assert [r["text"] for r in chunked] == ["abcde", "defgh", "gh"]
    assert all(r["source"] == "a.json" for r in chunked)
    print("selfcheck OK")