from pathlib import Path
import json
import faiss
import numpy as np
from rag.chunking import load_grounding_documents
from rag.embeddings import EmbeddingService
from rag.pdf_bible import build_csb_page_cache
from utils.settings import get_settings


def build_faiss_artifacts() -> dict:
    settings = get_settings()
    docs_dir = settings.base_dir / "data" / "grounding_docs"
    index_dir = settings.base_dir / "data" / "faiss_index"
    index_dir.mkdir(parents=True, exist_ok=True)

    chunks = load_grounding_documents(docs_dir)
    texts = [f"{chunk.title}\n{chunk.text}" for chunk in chunks]
    vectors = EmbeddingService().embed(texts)
    faiss.normalize_L2(vectors)

    index = faiss.IndexFlatIP(vectors.shape[1])
    index.add(vectors)
    faiss.write_index(index, str(index_dir / "veritas.faiss"))

    metadata = [
        {"id": chunk.id, "source": Path(chunk.source).name, "title": chunk.title, "text": chunk.text}
        for chunk in chunks
    ]
    (index_dir / "chunks.json").write_text(json.dumps(metadata, indent=2), encoding="utf-8")
    return {"chunks": len(chunks), "index": str(index_dir / "veritas.faiss")}


if __name__ == "__main__":
    result = build_faiss_artifacts()
    print(f"Built FAISS index with {result['chunks']} chunks: {result['index']}")
    pdf_result = build_csb_page_cache()
    print(f"Built CSB PDF cache with {pdf_result['pages']} pages: {pdf_result['cache']}")
