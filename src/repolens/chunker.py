from __future__ import annotations

import hashlib

from .types import Chunk, FileRecord


def _chunk_id(file_path: str, start_line: int, end_line: int, content_hash: str) -> str:
    raw = f"{file_path}:{start_line}:{end_line}:{content_hash}".encode()
    return hashlib.sha256(raw).hexdigest()[:24]


def chunk_file(record: FileRecord, max_lines: int = 100, overlap: int = 20) -> list[Chunk]:
    if max_lines <= 0:
        raise ValueError("max_lines must be positive")
    if overlap < 0 or overlap >= max_lines:
        raise ValueError("overlap must be non-negative and smaller than max_lines")

    lines = record.text.splitlines()
    if not lines:
        return []

    chunks: list[Chunk] = []
    start = 0
    while start < len(lines):
        end = min(start + max_lines, len(lines))
        text = "\n".join(lines[start:end])
        content_hash = hashlib.sha256(text.encode("utf-8")).hexdigest()
        start_line = start + 1
        end_line = end
        chunks.append(
            Chunk(
                id=_chunk_id(record.path, start_line, end_line, content_hash),
                file_path=record.path,
                start_line=start_line,
                end_line=end_line,
                text=text,
                content_hash=content_hash,
            )
        )
        if end == len(lines):
            break
        start = end - overlap

    return chunks


def chunk_files(records: list[FileRecord], max_lines: int = 100, overlap: int = 20) -> list[Chunk]:
    chunks: list[Chunk] = []
    for record in records:
        chunks.extend(chunk_file(record, max_lines=max_lines, overlap=overlap))
    return chunks
