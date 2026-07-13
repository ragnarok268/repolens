from app.utils import normalize_name


def main() -> None:
    name = normalize_name(" RepoLens ")
    print(f"hello {name}")


if __name__ == "__main__":
    main()
