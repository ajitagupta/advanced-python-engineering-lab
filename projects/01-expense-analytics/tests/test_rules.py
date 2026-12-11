from pathlib import Path

import pytest
from expense_analytics.models import Category
from expense_analytics.rules import load_rules


def test_rules_are_loaded_in_lower_case(tmp_path: Path) -> None:
    path = tmp_path / "rules.csv"
    path.write_text("keyword,category\nMIGROS,Groceries\n", encoding="utf-8")
    assert load_rules(path) == {"migros": Category.GROCERIES}


def test_unknown_category_stops_loading(tmp_path: Path) -> None:
    path = tmp_path / "rules.csv"
    path.write_text("keyword,category\nmigros,Grocieries\n", encoding="utf-8")
    with pytest.raises(ValueError, match='unknown category "Grocieries"'):
        load_rules(path)
