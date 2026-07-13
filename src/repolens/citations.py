from __future__ import annotations

from .types import Chunk


def format_citation(path: str, start_line: int, end_line: int) -> str:
    return f"{path}:{start_line}-{end_line}"


def chunk_citation(chunk: Chunk) -> str:
    return format_citation(chunk.file_path, chunk.start_line, chunk.end_line)
