from __future__ import annotations

from pathlib import Path

from .config import EmbeddingMode, index_dir_for
from .embeddings import EmbeddingProvider, create_embedding_provider
from .types import SearchResult
from .vector_store import ChromaVectorStore


def retrieve(
    query: str,
    repo_path: str | Path = ".",
    top_k: int = 5,
    embedding_mode: EmbeddingMode = "auto",
    embeddings: EmbeddingProvider | None = None,
    store: ChromaVectorStore | None = None,
) -> list[SearchResult]:
    vector_store = store or ChromaVectorStore(index_dir_for(repo_path))
    if embeddings is None:
        metadata = vector_store.load_metadata()
        indexed_mode = str(metadata.get("embedding_mode"))
        if embedding_mode != "auto" and embedding_mode != indexed_mode:
            raise RuntimeError(
                f"Index was built with embedding mode '{indexed_mode}', "
                f"but search requested '{embedding_mode}'. Re-index or use the matching mode."
            )
        provider, _ = create_embedding_provider(indexed_mode)  # type: ignore[arg-type]
    else:
        provider = embeddings
    query_embedding = provider.embed([query])[0]
    return vector_store.search(query_embedding, top_k=top_k)
