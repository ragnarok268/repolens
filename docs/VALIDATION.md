# RepoLens Validation

Validation date: 2026-07-09

These commands were run from the standalone RepoLens repository root.

| Command | Result |
| --- | --- |
| `python -m pytest` | Passed: 6 passed. |
| `python -m ruff check src tests` | Passed. |
| `python -m repolens.cli map tests\fixtures\sample_repo` | Passed. |
| `python -m repolens.cli index tests\fixtures\sample_repo --embedding-mode hash` | Passed: indexed 5 files and 5 chunks with hash embeddings. |
| `python -m repolens.cli search "database logic" --embedding-mode hash` | Passed: returned cited search results from the sample repo. |
| `python -m repolens.cli ask "Where is database logic?" --embedding-mode hash` | Passed: reported insufficient evidence with low confidence. |

## Result

The standalone RepoLens repository has zero unrelated DS2 legacy tests, files, or Ruff findings.

RepoLens-specific tests, full standalone Ruff, offline hash-mode CLI smoke, and documentation are clean for publication.
