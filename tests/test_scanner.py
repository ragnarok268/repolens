import shutil
from pathlib import Path
from uuid import uuid4

from repolens.scanner import scan_repo

FIXTURE = Path(__file__).parent / "fixtures" / "sample_repo"


def test_scan_repo_includes_text_and_ignores_vendor_dirs() -> None:
    runtime_root = Path("tests") / "_runtime_tmp"
    repo = runtime_root / f"sample_repo_{uuid4().hex}"
    try:
        shutil.copytree(FIXTURE, repo)
        vendor_file = repo / "node_modules" / "ignored.js"
        vendor_file.parent.mkdir(exist_ok=True)
        vendor_file.write_text('console.log("should not scan");', encoding="utf-8")

        records = scan_repo(repo)
    finally:
        shutil.rmtree(repo, ignore_errors=True)

    paths = {record.path for record in records}

    assert "README.md" in paths
    assert "app/main.py" in paths
    assert "node_modules/ignored.js" not in paths
