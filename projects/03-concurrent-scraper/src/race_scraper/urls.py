def split_duplicates(urls: list[str]) -> tuple[list[str], list[str]]:
    """Split URLs into unique ones and repeats.

    Returns two lists:
    - the unique URLs, in the order they first appear
    - every repeated occurrence, in the order it appears
    """
    unique: list[str] = []
    seen: set[str] = set()
    repeats: list[str] = []

    for url in urls:
        if url in seen:
            repeats.append(url)
        else:
            unique.append(url)
            seen.add(url)

    return unique, repeats
