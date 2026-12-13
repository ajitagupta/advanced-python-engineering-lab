import pytest
from race_scraper.models import RaceResult
from race_scraper.parser import parse_result

PAGE = """
<html><body>
  <h1 class="athlete">  Anna Muster </h1>
  <p class="discipline">Swim 1.5 km</p>
  <p class="time">00:24:31</p>
</body></html>
"""


def test_fields_are_read() -> None:
    assert parse_result("http://x/1", PAGE) == RaceResult(
        "http://x/1", "Anna Muster", "Swim 1.5 km", "00:24:31"
    )


def test_missing_time_is_an_error() -> None:
    page = PAGE.replace('<p class="time">00:24:31</p>', "")
    with pytest.raises(ValueError, match="missing time"):
        parse_result("http://x/1", page)


def test_page_without_any_fields_names_the_first_missing() -> None:
    with pytest.raises(ValueError, match="missing athlete"):
        parse_result("http://x/1", "<html></html>")
