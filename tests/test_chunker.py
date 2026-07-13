from repolens.chunker import chunk_file
from repolens.types import FileRecord


def test_chunk_file_preserves_line_ranges_and_overlap() -> None:
    text = "\n".join(f"line {index}" for index in range(1, 131))
    chunks = chunk_file(FileRecord(path="notes.txt", text=text), max_lines=100, overlap=20)

    assert [(chunk.start_line, chunk.end_line) for chunk in chunks] == [(1, 100), (81, 130)]
    assert chunks[0].content_hash != chunks[1].content_hash
    assert chunks[0].file_path == "notes.txt"
