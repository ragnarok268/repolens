from __future__ import annotations

from collections import Counter
from pathlib import Path

from .scanner import scan_repo

ENTRYPOINT_NAMES = {"main.py", "app.py", "cli.py", "server.py", "index.js", "main.ts"}
DEPENDENCY_FILES = {
    "package.json",
    "pyproject.toml",
    "requirements.txt",
    "poetry.lock",
    "uv.lock",
    "Pipfile",
    "Cargo.toml",
    "go.mod",
    "pom.xml",
    "build.gradle",
    "build.gradle.kts",
    "Dockerfile",
    "docker-compose.yml",
}


def build_architecture_map(repo_path: str | Path) -> dict[str, list[str] | dict[str, int]]:
    root = Path(repo_path).expanduser().resolve()
    records = scan_repo(root)
    paths = [Path(record.path) for record in records]

    extensions = Counter(path.suffix.lower() or "[no extension]" for path in paths)
    top_level = sorted({path.parts[0] for path in paths if len(path.parts) > 1})
    entry_points = sorted(
        path.as_posix()
        for path in paths
        if path.name in ENTRYPOINT_NAMES or path.name.startswith("__main__.")
    )
    dependency_files = sorted(path.as_posix() for path in paths if path.name in DEPENDENCY_FILES)
    tests = sorted(
        path.as_posix()
        for path in paths
        if "test" in path.name.lower()
        or any(part.lower() in {"test", "tests"} for part in path.parts)
    )

    return {
        "languages/extensions": dict(sorted(extensions.items())),
        "top-level folders": top_level,
        "likely entry points": entry_points,
        "dependency/config files": dependency_files,
        "test folders/files": tests,
    }
