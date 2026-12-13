from race_scraper.urls import split_duplicates


def test_repeats_are_split_off() -> None:
    unique, repeats = split_duplicates(["a", "b", "a", "c", "a"])
    assert unique == ["a", "b", "c"]
    assert repeats == ["a", "a"]


def test_no_duplicates() -> None:
    assert split_duplicates(["a", "b"]) == (["a", "b"], [])


def test_empty_list() -> None:
    assert split_duplicates([]) == ([], [])
