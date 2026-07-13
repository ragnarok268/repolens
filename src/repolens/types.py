from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class FileRecord:
    path: str
    text: str


@dataclass(frozen=True)
class Chunk:
    id: str
    file_path: str
    start_line: int
    end_line: int
    text: str
    content_hash: str


@dataclass(frozen=True)
class SearchResult:
    chunk: Chunk
    score: float
    citation: str
