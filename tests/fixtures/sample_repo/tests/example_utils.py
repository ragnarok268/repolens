from app.utils import normalize_name


def example_normalize_name() -> None:
    assert normalize_name(" RepoLens ") == "repolens"
