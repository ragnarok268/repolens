# RepoLens Sample Output

Captured from the offline hash-mode smoke path.

```text
$ python -m repolens.cli map tests\fixtures\sample_repo

languages/extensions
- .md: 1
- .py: 3
- .toml: 1

top-level folders
- app
- tests

likely entry points
- app/main.py

dependency/config files
- pyproject.toml

test folders/files
- tests/example_utils.py
```

```text
$ python -m repolens.cli index tests\fixtures\sample_repo --embedding-mode hash

RepoLens
Indexed 5 files and 5 chunks
Embedding mode: hash
Index: C:\Users\Brandon Caylor\Documents\New project\RepoLens\tests\fixtures\sample_repo\.repolens\index
```

```text
$ python -m repolens.cli search "database logic" --embedding-mode hash

Search Results
Score  Citation                   Preview
0.360  README.md:1-6              # Sample Repo This fixture is a small local application used by RepoLens tests...
0.333  app/main.py:1-10           from app.utils import normalize_name def main() -> None...
0.333  app/utils.py:1-3           def normalize_name(value: str) -> str: """Return a lowercase...
0.333  pyproject.toml:1-3         name = "sample-repo" version = "0.1.0"
0.333  tests/example_utils.py:1-5 from app.utils import normalize_name def example_normalize_name()...
```

```text
$ python -m repolens.cli ask "Where is database logic?" --embedding-mode hash

Answer
Insufficient evidence in the indexed repository to answer this question.

Confidence: low
Evidence
Citations
```

```text
$ python -m repolens.cli ask "Where is database logic?" --embedding-mode sentence-transformers

Ask failed: Index was built with embedding mode 'hash', but search requested
'sentence-transformers'. Re-index or use the matching mode.
```
