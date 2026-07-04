from .loaders import DocumentLoader
from .chunking import TextChunker
from .indexing import FaissIndexBuilder


class IngestionPipeline:
    """
    Wires loader -> (optional) chunker -> index builder.

    Pass chunker=None to index loader output directly (the PDF/page-level
    case); pass a TextChunker to chunk first (the JSON-folder case). New
    sources or a new index backend just mean a new loader/builder, not a
    change here.
    """

    def __init__(self, loader: DocumentLoader, indexBuilder: FaissIndexBuilder, chunker: TextChunker = None):
        self.loader = loader
        self.chunker = chunker
        self.indexBuilder = indexBuilder

    def run(self, sourcePath: str, indexPath: str, metadataPath: str):
        docs = self.loader.load(sourcePath)
        records = self.chunker.chunkDocuments(docs) if self.chunker else docs
        index = self.indexBuilder.build(records)
        self.indexBuilder.save(index, records, indexPath, metadataPath)
        print(f"Ingested {len(records)} record(s) into FAISS index with dim {index.d}.")
        return index, records