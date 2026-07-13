from __future__ import annotations

import json
from pathlib import Path
from typing import Literal

DEFAULT_MODEL_NAME = "sentence-transformers/all-MiniLM-L6-v2"
DEFAULT_INDEX_DIRNAME = ".repolens/index"
DEFAULT_STATE_DIRNAME = ".repolens"
LAST_INDEX_FILENAME = "last_index.json"
DEFAULT_COLLECTION = "repo_chunks"
DEFAULT_HASH_DIMENSIONS = 384
EmbeddingMode = Literal["auto", "sentence-transformers", "hash"]


def index_dir_for(repo_path: str | Path) -> Path:
    return Path(repo_path).expanduser().resolve() / DEFAULT_INDEX_DIRNAME


def write_last_index(work_dir: str | Path, repo_path: str | Path) -> None:
    state_dir = Path(work_dir).expanduser().resolve() / DEFAULT_STATE_DIRNAME
    state_dir.mkdir(parents=True, exist_ok=True)
    payload = {"repo_path": str(Path(repo_path).expanduser().resolve())}
    (state_dir / LAST_INDEX_FILENAME).write_text(
        json.dumps(payload, indent=2, sort_keys=True),
        encoding="utf-8",
    )


def read_last_index(work_dir: str | Path) -> Path | None:
    path = Path(work_dir).expanduser().resolve() / DEFAULT_STATE_DIRNAME / LAST_INDEX_FILENAME
    if not path.exists():
        return None
    data = json.loads(path.read_text(encoding="utf-8"))
    repo_path = data.get("repo_path")
    if not isinstance(repo_path, str) or not repo_path:
        return None
    return Path(repo_path)
