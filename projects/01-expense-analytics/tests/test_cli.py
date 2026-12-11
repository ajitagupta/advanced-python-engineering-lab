from pathlib import Path

import pytest
from expense_analytics.cli import main

EXAMPLES = Path(__file__).parents[1] / "examples"


def test_report_for_example_file(capsys: pytest.CaptureFixture[str]) -> None:
    code = main(
        [str(EXAMPLES / "transactions.csv"), "--rules", str(EXAMPLES / "rules.csv")]
    )
    output = capsys.readouterr().out
    assert code == 0
    assert "2027-01" in output and "-229.60" in output
    assert "Skipped duplicates: T002" in output
    assert 'line 7 (T005): amount "abc" is not a number' in output


def test_missing_file_gives_error_code(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    code = main([str(tmp_path / "nope.csv"), "--rules", str(EXAMPLES / "rules.csv")])
    assert code == 1
    assert "error:" in capsys.readouterr().err
