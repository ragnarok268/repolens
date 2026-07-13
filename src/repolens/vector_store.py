from __future__ import annotations

import json
from pathlib import Path

from .citations import chunk_citation
from .config import DEFAULT_COLLECTION, DEFAULT_MODEL_NAME
from .types import Chunk, SearchResult


class ChromaVectorStore:
    def __init__(self, persist_dir: str | Path, collection_name: str = DEFAULT_COLLECTION) -> None:
        try:
            import chromadb
        except ImportError as exc:
            raise RuntimeError("chromadb is not installed. Run `pip install -e .` first.") from exc

        self.persist_dir = Path(persist_dir)
        self.persist_dir.mkdir(parents=True, exist_ok=True)
        self.client = chromadb.PersistentClient(path=str(self.persist_dir))
        self.collection = self.client.get_or_create_collection(collection_name)
        self.metadata_path = self.persist_dir / "repolens_index.json"

    def reset(self) -> None:
        self.client.delete_collection(self.collection.name)
        self.collection = self.client.get_or_create_collection(self.collection.name)

    def add_chunks(self, chunks: list[Chunk], embeddings: list[list[float]]) -> None:
        if not chunks:
            return
        self.collection.upsert(
            ids=[chunk.id for chunk in chunks],
            documents=[chunk.text for chunk in chunks],
            embeddings=embeddings,
            metadatas=[
                {
                    "file_path": chunk.file_path,
                    "start_line": chunk.start_line,
                    "end_line": chunk.end_line,
                    "content_hash": chunk.content_hash,
                }
                for chunk in chunks
            ],
        )

    def save_metadata(self, embedding_mode: str) -> None:
        metadata = {
            "embedding_mode": embedding_mode,
            "model_name": DEFAULT_MODEL_NAME if embedding_mode == "sentence-transformers" else None,
            "collection": self.collection.name,
        }
        self.metadata_path.write_text(
            json.dumps(metadata, indent=2, sort_keys=True),
            encoding="utf-8",
        )

    def load_metadata(self) -> dict[str, str | None]:
        if not self.metadata_path.exists():
            raise RuntimeError(
                "RepoLens index metadata is missing. Re-run `repolens index` for this repo."
            )
        return json.loads(self.metadata_path.read_text(encoding="utf-8"))

    def search(self, query_embedding: list[float], top_k: int = 5) -> list[SearchResult]:
        result = self.collection.query(
            query_embeddings=[query_embedding],
            n_results=top_k,
            include=["documents", "metadatas", "distances"],
        )
        output: list[SearchResult] = []
        ids = result.get("ids", [[]])[0]
        documents = result.get("documents", [[]])[0]
        metadatas = result.get("metadatas", [[]])[0]
        distances = result.get("distances", [[]])[0]
        for chunk_id, document, metadata, distance in zip(
            ids,
            documents,
            metadatas,
            distances,
            strict=True,
        ):
            chunk = Chunk(
                id=chunk_id,
                file_path=str(metadata["file_path"]),
                start_line=int(metadata["start_line"]),
                end_line=int(metadata["end_line"]),
                text=document,
                content_hash=str(metadata["content_hash"]),
            )
            score = 1.0 / (1.0 + float(distance))
            output.append(SearchResult(chunk=chunk, score=score, citation=chunk_citation(chunk)))
        return output


class MemoryVectorStore:
    def __init__(self) -> None:
        self.items: list[tuple[Chunk, list[float]]] = []

    def add_chunks(self, chunks: list[Chunk], embeddings: list[list[float]]) -> None:
        self.items.extend(zip(chunks, embeddings, strict=True))

    def search(self, query_embedding: list[float], top_k: int = 5) -> list[SearchResult]:
        def cosine(vector: list[float]) -> float:
            return sum(a * b for a, b in zip(query_embedding, vector, strict=True))

        ranked = sorted(self.items, key=lambda item: cosine(item[1]), reverse=True)[:top_k]
        return [
            SearchResult(
                chunk=chunk,
                score=max(0.0, cosine(vector)),
                citation=chunk_citation(chunk),
            )
            for chunk, vector in ranked
        ]
