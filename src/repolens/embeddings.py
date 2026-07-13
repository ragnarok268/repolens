from __future__ import annotations

import hashlib
import math
import re
from typing import Protocol

from .config import DEFAULT_HASH_DIMENSIONS, DEFAULT_MODEL_NAME, EmbeddingMode


class EmbeddingProvider(Protocol):
    def embed(self, texts: list[str]) -> list[list[float]]: ...


class SentenceTransformerEmbeddings:
    def __init__(self, model_name: str = DEFAULT_MODEL_NAME) -> None:
        try:
            from sentence_transformers import SentenceTransformer
        except ImportError as exc:
            raise RuntimeError(
                "sentence-transformers is not installed. Run `pip install -e .` first."
            ) from exc

        self.model_name = model_name
        try:
            self.model = SentenceTransformer(model_name, local_files_only=True)
        except Exception as exc:
            raise RuntimeError(
                f"Embedding model is not available locally: {model_name}. "
                "Install/cache the model before indexing; RepoLens does not download models "
                "during normal local-first operation."
            ) from exc

    def embed(self, texts: list[str]) -> list[list[float]]:
        vectors = self.model.encode(texts, normalize_embeddings=True)
        return [vector.tolist() for vector in vectors]


class HashEmbeddings:
    """Small deterministic embedding provider for offline tests and fallback demos."""

    def __init__(self, dimensions: int = DEFAULT_HASH_DIMENSIONS) -> None:
        self.dimensions = dimensions

    def embed(self, texts: list[str]) -> list[list[float]]:
        vectors: list[list[float]] = []
        for text in texts:
            vector = [0.0] * self.dimensions
            for token in re.findall(r"[a-z0-9_]+", text.lower()):
                digest = hashlib.sha256(token.encode()).digest()
                index = int.from_bytes(digest[:4], "big") % self.dimensions
                sign = 1.0 if digest[4] % 2 == 0 else -1.0
                vector[index] += sign
            norm = math.sqrt(sum(value * value for value in vector)) or 1.0
            vectors.append([value / norm for value in vector])
        return vectors


def create_embedding_provider(mode: EmbeddingMode) -> tuple[EmbeddingProvider, str]:
    if mode == "hash":
        return HashEmbeddings(), "hash"
    if mode == "sentence-transformers":
        return SentenceTransformerEmbeddings(), "sentence-transformers"

    try:
        return SentenceTransformerEmbeddings(), "sentence-transformers"
    except RuntimeError:
        return HashEmbeddings(), "hash"
