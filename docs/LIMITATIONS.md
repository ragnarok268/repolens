# RepoLens Limitations

- No paid services, Ollama, or external LLM calls are made.
- Answers are extractive and deterministic; they do not synthesize beyond the
  retrieved evidence.
- `--embedding-mode hash` is deterministic and fully offline, but less semantic
  than `sentence-transformers`.
- `--embedding-mode sentence-transformers` requires the model to already be
  cached locally.
- Chunks are simple line windows, not AST-aware semantic units.
- Binary, generated, vendored, and ignored directories are skipped by heuristics.
- Repository maps are best-effort summaries based on filenames and extensions.
- Multi-repo workspaces should be indexed one repository at a time.
