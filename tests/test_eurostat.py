import json
from datetime import date
from pathlib import Path

import pytest

from src.extraction.eurostat import parse_month, save_raw_data

@pytest.mark.parametrize("value, expected", [("2024-01", date(2024, 1, 1)), ("2024-12", date(2024, 12, 1))])
def test_parse_month_valid(value: str, expected: date) -> None:
    assert parse_month(value) == expected

@pytest.mark.parametrize("value", ["2024-1", "2024/01", "2024-01-01", "2024-00", "2024-13", ""])
def test_parse_month_invalid(value: str) -> None:
    with pytest.raises(ValueError):
        parse_month(value)

def test_save_raw_data_creates_json_file(tmp_path: Path) -> None:
    output_path = tmp_path / "2024-01.json"
    save_raw_data({"value": [10, 20]}, output_path)
    assert output_path.is_file()

def test_save_raw_data_preserves_content(tmp_path: Path) -> None:
    output_path = tmp_path / "2024-01.json"
    data = {"label": "Україна", "value": {"0": 10, "1": 20}}
    save_raw_data(data, output_path)
    with output_path.open("r", encoding="utf-8") as file:
        assert json.load(file) == data

def test_save_raw_data_creates_parent_directories(tmp_path: Path) -> None:
    output_path = tmp_path / "raw" / "eurostat" / "2024-01.json"
    save_raw_data({"value": [10, 20]}, output_path)
    assert output_path.parent.is_dir()
    assert output_path.is_file()
