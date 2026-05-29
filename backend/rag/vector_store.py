from pathlib import Path
import faiss
import numpy as np
from rag.chunking import Chunk, load_grounding_documents
from rag.embeddings import EmbeddingService
from rag.pdf_bible import search_csb_pdf
from utils.settings import get_settings


class FaissVectorStore:
    def __init__(self) -> None:
        self.settings = get_settings()
        self.embedding_service = EmbeddingService()
        self.chunks: list[Chunk] = []
        self.index: faiss.IndexFlatIP | None = None
        self._load()

    def _load(self) -> None:
        docs_dir = self.settings.base_dir / "data" / "grounding_docs"
        self.chunks = load_grounding_documents(docs_dir)
        texts = [f"{chunk.title}\n{chunk.text}" for chunk in self.chunks]
        vectors = self.embedding_service.embed(texts)
        faiss.normalize_L2(vectors)
        self.index = faiss.IndexFlatIP(vectors.shape[1])
        self.index.add(vectors)

    def search(self, query: str, k: int = 5) -> list[dict]:
        if not self.index or not self.chunks:
            markdown_results = []
        else:
            query_vector = self.embedding_service.embed([query])
            faiss.normalize_L2(query_vector)
            scores, indices = self.index.search(query_vector, k)
            markdown_results = []
            for score, index in zip(scores[0], indices[0]):
                if index < 0:
                    continue
                chunk = self.chunks[int(index)]
                markdown_results.append(
                    {
                        "id": chunk.id,
                        "title": chunk.title,
                        "source": Path(chunk.source).name,
                        "text": chunk.text,
                        "score": float(score),
                    }
                )

        pdf_results = search_csb_pdf(query, k=2)
        return (markdown_results + pdf_results)[: k + len(pdf_results)]
