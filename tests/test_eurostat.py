import json
from datetime import date
from pathlib import Path
from unittest.mock import Mock
import requests
import pytest

from src.extraction.eurostat import fetch_eurostat_data, get_latest_reporting_months, parse_month, save_raw_data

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

@pytest.fixture
def dataset() -> dict:
    return {
        "class": "dataset",
        "version": "2.0",
        "id": ["geo", "time"],
        "size": [2, 1],
        "dimension": {
            "geo": {"category": {"index": {"DE": 0, "PL": 1}}},
            "time": {"category": {"index": {"2024-01": 0}}}},
        "value": {"0": 10, "1": 20}}

@pytest.fixture
def mock_get(monkeypatch: pytest.MonkeyPatch, dataset: dict) -> Mock:
    response = Mock(status_code=200)
    response.json.return_value = dataset
    get = Mock(return_value=response)
    monkeypatch.setattr("src.extraction.eurostat.requests.get", get)
    return get

def test_fetch_eurostat_data_valid(mock_get: Mock, dataset: dict) -> None:
    params = {"citizen": "UA", "time": "2024-01"}
    assert fetch_eurostat_data(params.copy()) == dataset
    url = "https://ec.europa.eu/eurostat/api/dissemination/statistics/1.0/data/migr_asytpsm"
    mock_get.assert_called_once_with(url, params=params, timeout=30)

def test_fetch_eurostat_data_invalid_class(mock_get: Mock, dataset: dict) -> None:
    dataset["class"] = "collection"
    with pytest.raises(ValueError, match="Expected a JSON-stat dataset"):
        fetch_eurostat_data({"citizen": "UA", "time": "2024-01"})

@pytest.mark.parametrize("field", ["id", "size", "dimension", "value"])
def test_fetch_eurostat_data_missing_field(mock_get: Mock, dataset: dict, field: str) -> None:
    del dataset[field]
    with pytest.raises(ValueError, match=f"Missing JSON-stat fields: .*'{field}'"):
        fetch_eurostat_data({"citizen": "UA", "time": "2024-01"})

@pytest.mark.parametrize("value", [{}, [], "invalid"])
def test_fetch_eurostat_data_invalid_observations(mock_get: Mock, dataset: dict, value: object) -> None:
    dataset["value"] = value
    with pytest.raises(ValueError, match="invalid or empty observations"):
        fetch_eurostat_data({"citizen": "UA", "time": "2024-01"})

def test_fetch_eurostat_data_malformed_json(mock_get: Mock) -> None:
    response = mock_get.return_value
    response.json.side_effect = requests.exceptions.JSONDecodeError("Invalid JSON", "", 0)
    with pytest.raises(requests.exceptions.JSONDecodeError):
        fetch_eurostat_data({"citizen": "UA", "time": "2026-10"})
    assert mock_get.call_count == 1

def test_fetch_eurostat_data_retry_success(mock_get: Mock, dataset: dict) -> None:
    failed_response = Mock(status_code=500)
    failed_response.raise_for_status.side_effect =requests.exceptions.HTTPError()
    successful_response = mock_get.return_value
    mock_get.side_effect = [failed_response, successful_response]
    result = fetch_eurostat_data({"citizen": "UA", "time": "2024-01"})
    assert result == dataset
    assert mock_get.call_count == 2

def test_fetch_eurostat_data_non_retryable_error(mock_get: Mock) -> None:
    response = mock_get.return_value
    response.status_code = 400
    response.raise_for_status.side_effect = requests.exceptions.HTTPError()
    with pytest.raises(requests.exceptions.HTTPError):
        fetch_eurostat_data({"citizen": "UA", "time": "2024-01"})
    assert mock_get.call_count == 1

@pytest.mark.parametrize("error", [requests.exceptions.ConnectionError, requests.exceptions.Timeout])
def test_fetch_eurostat_data_network_recovery(mock_get: Mock, dataset: dict, error: type) -> None:
    successful_response = mock_get.return_value
    mock_get.side_effect = [error(), successful_response]
    result = fetch_eurostat_data({"citizen": "UA", "time": "2024-01"})
    assert result == dataset
    assert mock_get.call_count == 2

def test_fetch_eurostat_data_exhausted_retries(mock_get: Mock, caplog: pytest.LogCaptureFixture) -> None:
    mock_get.side_effect = requests.exceptions.ConnectionError()
    with pytest.raises(requests.exceptions.ConnectionError):
        fetch_eurostat_data({"citizen": "UA", "time": "2024-01"})
    assert mock_get.call_count == 3 
    assert "Eurostat request failed after 3 attempts" in caplog.text

@pytest.mark.parametrize("index, expected", [
    ({"2024-03": 1, "2024-02": 0}, ["2024-02", "2024-03"]),
    ({"2024-01": 0, "2024-03": 1}, ["2024-03"]),
    ({"2024-03": 0}, ["2024-03"]),
    ({"2023-12": 0, "2024-01": 1}, ["2023-12", "2024-01"])])
def test_get_latest_reporting_months(monkeypatch: pytest.MonkeyPatch, dataset: dict, index: dict, expected: list[str]) -> None:
    dataset["dimension"]["time"]["category"]["index"] = index
    monkeypatch.setattr("src.extraction.eurostat.fetch_eurostat_data", Mock(return_value=dataset))
    assert get_latest_reporting_months() == expected
