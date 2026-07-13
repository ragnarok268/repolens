# RepoLens

Local-first repository intelligence with deterministic indexing, semantic search, architecture mapping, and citation-grounded codebase Q&A.

RepoLens is intended for developers who need an inspectable way to understand a codebase from local evidence. The project focuses on repository indexing, code search, architecture summaries, and answers that point back to cited source locations.

## Quickstart

```bash
python -m venv .venv
. .venv/Scripts/activate
pip install -e .
repolens index tests/fixtures/sample_repo --embedding-mode hash
repolens search "normalize name" --repo-path tests/fixtures/sample_repo --embedding-mode hash
repolens ask "How are names normalized?" --repo-path tests/fixtures/sample_repo --embedding-mode hash
repolens map tests/fixtures/sample_repo
```

## Commands

- `repolens index <repo_path>` scans, chunks, embeds, and stores a local index in
  `<repo_path>/.repolens/index`.
- `repolens search <query>` returns top matching chunks with scores and
  citations.
- `repolens ask <question>` returns a deterministic evidence-backed answer.
- `repolens map <repo_path>` prints a simple architecture map.

`index`, `search`, and `ask` support `--embedding-mode auto|sentence-transformers|hash`.
Use `hash` for offline demos and reviews. Use `sentence-transformers` when
`sentence-transformers/all-MiniLM-L6-v2` is already cached locally. `auto` tries
the local sentence-transformers model first and falls back to deterministic hash
embeddings when it is unavailable.

## Features

- Recursive source/text scanning with common generated and vendored directories
  ignored.
- Deterministic line-based chunking with stable hashes.
- Offline deterministic hash embeddings for reproducible demos and tests.
- Optional stronger local semantic embeddings via
  `sentence-transformers/all-MiniLM-L6-v2` when the model is cached locally.
- Local vector persistence via Chroma.
- Index metadata records the embedding mode so search and ask can detect
  mismatches clearly.
- Citation format: `path:start_line-end_line`.
- Architecture summary covering extensions, top-level folders, entry points,
  config/dependency files, and tests.
- Tests for scanning, chunking, citations, and retrieval smoke behavior.

## Architecture

RepoLens follows a compact pipeline:

`scan_repo -> chunk_files -> embed -> Chroma -> retrieve -> deterministic answer`

See [docs/DESIGN.md](docs/DESIGN.md) for the data flow and module boundaries.

## Limitations

RepoLens does not require paid services and does not call Ollama or external LLM
APIs. Its answers are intentionally conservative and evidence-bound. See
[docs/LIMITATIONS.md](docs/LIMITATIONS.md).
