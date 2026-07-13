from pathlib import Path

from repolens.chunker import chunk_file
from repolens.citations import chunk_citation
from repolens.types import FileRecord

FIXTURE = Path(__file__).parent / "fixtures" / "sample_repo"


def test_citation_line_range_matches_fixture_file() -> None:
    text = (FIXTURE / "app" / "utils.py").read_text(encoding="utf-8")
    chunk = chunk_file(FileRecord(path="app/utils.py", text=text), max_lines=2, overlap=1)[0]

    assert chunk_citation(chunk) == "app/utils.py:1-2"
    assert chunk.text.splitlines() == text.splitlines()[0:2]
