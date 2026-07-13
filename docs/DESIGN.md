# RepoLens Design

RepoLens is a local-first repository intelligence CLI. The MVP keeps the data
flow explicit and deterministic:

1. `scanner.py` walks a repository and reads only likely text/source files.
2. `chunker.py` creates stable line-based chunks with file path, line range, and
   SHA-256 content hashes.
3. `embeddings.py` converts chunk text into vectors using either deterministic
   hash embeddings or a locally cached
   `sentence-transformers/all-MiniLM-L6-v2` model.
4. `vector_store.py` persists chunks and vectors in local Chroma under
   `.repolens/index`, along with index metadata such as embedding mode.
5. `retrieval.py` embeds a query, searches Chroma, and returns scored chunks
   with citations.
6. `answerer.py` produces a deterministic evidence-backed response without
   calling an LLM.
7. `architecture.py` summarizes repository shape from scanned files.

The CLI exposes this through `repolens index`, `repolens search`,
`repolens ask`, and `repolens map`.
