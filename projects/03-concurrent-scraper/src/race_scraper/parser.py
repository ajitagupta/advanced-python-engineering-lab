from bs4 import BeautifulSoup

from race_scraper.models import RaceResult


def parse_result(url: str, html: str) -> RaceResult:
    """Read athlete, discipline and time from one result page.

    Raises ValueError if one of the three fields is missing,
    for example "missing time".
    """
    soup = BeautifulSoup(html, "html.parser")

    athlete = soup.select_one(".athlete")
    if athlete is None:
        raise ValueError("missing athlete")
    discipline = soup.select_one(".discipline")
    if discipline is None:
        raise ValueError("missing discipline")
    time = soup.select_one(".time")
    if time is None:
        raise ValueError("missing time")
    return RaceResult(
        url=url,
        athlete=athlete.get_text(strip=True),
        discipline=discipline.get_text(strip=True),
        time=time.get_text(strip=True),
    )
