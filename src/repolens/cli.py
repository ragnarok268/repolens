from __future__ import annotations

from pathlib import Path

import typer
from rich.console import Console
from rich.panel import Panel
from rich.table import Table

from .answerer import answer_from_results
from .architecture import build_architecture_map
from .chunker import chunk_files
from .config import EmbeddingMode, index_dir_for, read_last_index, write_last_index
from .embeddings import create_embedding_provider
from .retrieval import retrieve
from .scanner import scan_repo
from .vector_store import ChromaVectorStore

app = typer.Typer(help="Local-first repository intelligence and deterministic RAG.")
console = Console()


def _repo_path_or_last(repo_path: Path | None) -> Path:
    if repo_path is not None:
        return repo_path
    return read_last_index(Path.cwd()) or Path(".")


@app.command()
def index(
    repo_path: Path = typer.Argument(..., help="Repository path to scan and index."),
    embedding_mode: EmbeddingMode = typer.Option(
        "auto",
        "--embedding-mode",
        help="Embedding mode: auto, sentence-transformers, or hash.",
    ),
) -> None:
    """Scan, chunk, embed, and persist a local repository index."""
    try:
        records = scan_repo(repo_path)
        chunks = chunk_files(records)
        provider, resolved_mode = create_embedding_provider(embedding_mode)
        store = ChromaVectorStore(index_dir_for(repo_path))
        store.reset()
        store.add_chunks(chunks, provider.embed([chunk.text for chunk in chunks]))
        store.save_metadata(resolved_mode)
        write_last_index(Path.cwd(), repo_path)
    except Exception as exc:
        console.print(f"[red]Index failed:[/red] {exc}")
        raise typer.Exit(1) from exc

    console.print(
        Panel.fit(
            f"Indexed [bold]{len(records)}[/bold] files and [bold]{len(chunks)}[/bold] chunks\n"
            f"Embedding mode: [bold]{resolved_mode}[/bold]\n"
            f"Index: {index_dir_for(repo_path)}",
            title="RepoLens",
        )
    )


@app.command()
def search(
    query: str = typer.Argument(..., help="Search query."),
    repo_path: Path | None = typer.Option(
        None,
        "--repo-path",
        "-r",
        help="Indexed repository path.",
    ),
    embedding_mode: EmbeddingMode = typer.Option(
        "auto",
        "--embedding-mode",
        help="Embedding mode: auto, sentence-transformers, or hash.",
    ),
    top_k: int = typer.Option(
        5,
        "--top-k",
        "-k",
        min=1,
        max=20,
        help="Number of chunks to return.",
    ),
) -> None:
    """Retrieve the most relevant indexed chunks."""
    try:
        resolved_repo_path = _repo_path_or_last(repo_path)
        results = retrieve(
            query,
            repo_path=resolved_repo_path,
            top_k=top_k,
            embedding_mode=embedding_mode,
        )
    except Exception as exc:
        console.print(f"[red]Search failed:[/red] {exc}")
        raise typer.Exit(1) from exc

    table = Table(title="Search Results")
    table.add_column("Score", justify="right")
    table.add_column("Citation")
    table.add_column("Preview")
    for result in results:
        preview = " ".join(result.chunk.text.split())[:120]
        table.add_row(f"{result.score:.3f}", result.citation, preview)
    console.print(table)


@app.command()
def ask(
    question: str = typer.Argument(..., help="Question to answer from indexed evidence."),
    repo_path: Path | None = typer.Option(
        None,
        "--repo-path",
        "-r",
        help="Indexed repository path.",
    ),
    embedding_mode: EmbeddingMode = typer.Option(
        "auto",
        "--embedding-mode",
        help="Embedding mode: auto, sentence-transformers, or hash.",
    ),
    top_k: int = typer.Option(
        5,
        "--top-k",
        "-k",
        min=1,
        max=20,
        help="Evidence chunks to inspect.",
    ),
) -> None:
    """Produce a deterministic answer backed by retrieved citations."""
    try:
        resolved_repo_path = _repo_path_or_last(repo_path)
        results = retrieve(
            question,
            repo_path=resolved_repo_path,
            top_k=top_k,
            embedding_mode=embedding_mode,
        )
        response = answer_from_results(question, results)
    except Exception as exc:
        console.print(f"[red]Ask failed:[/red] {exc}")
        raise typer.Exit(1) from exc

    console.print(Panel(str(response["answer"]), title="Answer"))
    console.print(f"[bold]Confidence:[/bold] {response['confidence']}")
    console.print("[bold]Evidence[/bold]")
    for item in response["evidence"]:
        console.print(f"- {item}")
    console.print("[bold]Citations[/bold]")
    for citation in response["citations"]:
        console.print(f"- {citation}")


@app.command("map")
def map_repo(repo_path: Path = typer.Argument(..., help="Repository path to summarize.")) -> None:
    """Print a simple deterministic architecture map."""
    try:
        arch = build_architecture_map(repo_path)
    except Exception as exc:
        console.print(f"[red]Map failed:[/red] {exc}")
        raise typer.Exit(1) from exc

    for section, value in arch.items():
        console.print(f"\n[bold]{section}[/bold]")
        if isinstance(value, dict):
            for key, count in value.items():
                console.print(f"- {key}: {count}")
        else:
            for item in value:
                console.print(f"- {item}")


def main() -> None:
    app()


if __name__ == "__main__":
    main()
