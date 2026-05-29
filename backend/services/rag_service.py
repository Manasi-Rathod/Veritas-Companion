from functools import lru_cache
from rag.vector_store import FaissVectorStore


@lru_cache
def get_vector_store() -> FaissVectorStore:
    return FaissVectorStore()


def retrieve_chunks(query: str, k: int = 5) -> list[dict]:
    return get_vector_store().search(query, k=k)
