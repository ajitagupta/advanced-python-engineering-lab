def split_duplicates(urls: list[str]) -> tuple[list[str], list[str]]:
    """Split URLs into unique ones and repeats.

    Returns two lists:
    - the unique URLs, in the order they first appear
    - every repeated occurrence, in the order it appears
    """
    unique: list[str] = []
    seen: set[str] = set()
    duplicate: list[str] = []

    for url in urls:
        if url in seen:
            duplicate.append(url)
        else:
            unique.append(url)
            seen.add(url)

    return unique, duplicate
