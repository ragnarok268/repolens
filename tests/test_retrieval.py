import shutil
from pathlib import Path
from uuid import uuid4

from repolens.answerer import answer_from_results
from repolens.chunker import chunk_files
from repolens.config import read_last_index, write_last_index
from repolens.embeddings import create_embedding_provider
from repolens.retrieval import retrieve
from repolens.scanner import scan_repo
from repolens.types import Chunk, SearchResult
from repolens.vector_store import MemoryVectorStore

FIXTURE = Path(__file__).parent / "fixtures" / "sample_repo"


def test_retrieval_smoke_path_returns_citations() -> None:
    records = scan_repo(FIXTURE)
    chunks = chunk_files(records, max_lines=20, overlap=5)
    embeddings, mode = create_embedding_provider("hash")
    store = MemoryVectorStore()
    store.add_chunks(chunks, embeddings.embed([chunk.text for chunk in chunks]))

    results = retrieve(
        "normalize name",
        embedding_mode=mode,  # type: ignore[arg-type]
        embeddings=embeddings,
        store=store,
        top_k=3,
    )

    assert results
    assert any(result.citation.startswith("app/utils.py:") for result in results)


def test_last_index_pointer_round_trips() -> None:
    runtime_root = Path("tests") / "_runtime_tmp" / f"last_index_{uuid4().hex}"
    repo = runtime_root / "repo"
    try:
        repo.mkdir(parents=True)

        write_last_index(runtime_root, repo)

        assert read_last_index(runtime_root) == repo.resolve()
    finally:
        shutil.rmtree(runtime_root, ignore_errors=True)


def test_answerer_reports_insufficient_evidence_for_weak_results() -> None:
    result = SearchResult(
        chunk=Chunk(
            id="weak",
            file_path="README.md",
            start_line=1,
            end_line=1,
            text="general project overview",
            content_hash="hash",
        ),
        score=0.36,
        citation="README.md:1-1",
    )

    answer = answer_from_results("Where is database logic?", [result])

    assert answer["confidence"] == "low"
    assert answer["citations"] == []
