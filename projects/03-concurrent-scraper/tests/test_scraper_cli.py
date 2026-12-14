import json
from pathlib import Path

import pytest
from race_scraper.cli import main
from race_scraper.testserver import running_server


def test_scrapes_urls_from_a_file(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    urls_file = tmp_path / "urls.txt"
    output = tmp_path / "results.jsonl"
    with running_server() as base:
        urls_file.write_text(
            f"{base}/results/1\n{base}/results/1\n\n{base}/missing/2\n",
            encoding="utf-8",
        )
        assert main([str(urls_file), "--output", str(output)]) == 0

    lines = output.read_text(encoding="utf-8").splitlines()
    assert [json.loads(line)["athlete"] for line in lines] == ["Ben Keller"]
    printed = capsys.readouterr().out
    assert "Duplicate URLs skipped: 1" in printed
    assert "missing/2: HTTP 404" in printed


def test_missing_url_file_gives_error_code(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    code = main([str(tmp_path / "nope.txt"), "--output", str(tmp_path / "o.jsonl")])
    assert code == 1
    assert "error:" in capsys.readouterr().err


@pytest.mark.parametrize("option", [["--limit", "0"], ["--timeout", "0"]])
def test_impossible_options_are_rejected(tmp_path: Path, option: list[str]) -> None:
    args = [str(tmp_path / "urls.txt"), "--output", str(tmp_path / "o.jsonl")]
    with pytest.raises(SystemExit) as stop:
        main([*args, *option])
    assert stop.value.code == 2  # argparse's exit code for a usage error
