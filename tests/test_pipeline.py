import json
import logging
from pathlib import Path
from unittest.mock import Mock, call
import pytest
from boto3.exceptions import S3UploadFailedError

from src.pipeline import main

OUTPUT_PATH = Path("data/raw/eurostat")

@pytest.fixture
def mock_pipeline(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> tuple[Mock, Mock, Mock]:
    monkeypatch.chdir(tmp_path)
    monkeypatch.setenv("S3_BUCKET_NAME", "test-bucket")
    monkeypatch.setattr("sys.argv", ["pipeline.py"])
    latest_months = Mock(return_value=["2024-01", "2024-02"])
    fetch = Mock(side_effect=[{"value": 10}, {"value": 20}, {"value": 30}])
    upload = Mock()
    monkeypatch.setattr("src.pipeline.get_latest_reporting_months", latest_months)
    monkeypatch.setattr("src.pipeline.fetch_eurostat_data", fetch)
    monkeypatch.setattr("src.pipeline.upload_to_s3", upload)
    return latest_months, fetch, upload

def test_pipeline_with_s3(mock_pipeline: tuple[Mock, Mock, Mock]) -> None:
    _, _, upload = mock_pipeline

    def check_file(file_path: Path, bucket_name: str, object_key: str) -> None:
        assert file_path.is_file()

    upload.side_effect = check_file
    main()

    for month, value in [("2024-01", 10), ("2024-02", 20)]:
        with (OUTPUT_PATH / f"{month}.json").open("r", encoding="utf-8") as file:
            assert json.load(file) == {"value": value}
    assert upload.call_args_list == [
        call(OUTPUT_PATH / "2024-01.json", "test-bucket", "eurostat/2024-01.json"),
        call(OUTPUT_PATH / "2024-02.json", "test-bucket", "eurostat/2024-02.json")]

def test_pipeline_without_s3(monkeypatch: pytest.MonkeyPatch, mock_pipeline: tuple[Mock, Mock, Mock], 
                            caplog: pytest.LogCaptureFixture) -> None:
    monkeypatch.delenv("S3_BUCKET_NAME")
    _, _, upload = mock_pipeline
    main()

    for month in ["2024-01", "2024-02"]:
        assert (OUTPUT_PATH / f"{month}.json").is_file()
    upload.assert_not_called()
    warning = "S3_BUCKET_NAME is not configured. Saving files locally only."
    assert caplog.record_tuples.count(("src.pipeline", logging.WARNING, warning)) == 1

def test_pipeline_upload_failure(mock_pipeline: tuple[Mock, Mock, Mock], caplog: pytest.LogCaptureFixture) -> None:
    _, fetch, upload = mock_pipeline
    error = S3UploadFailedError("Upload failed")
    upload.side_effect = error
    caplog.set_level(logging.INFO)
    with pytest.raises(S3UploadFailedError) as exc_info:
        main()

    assert exc_info.value is error
    with (OUTPUT_PATH / "2024-01.json").open("r", encoding="utf-8") as file:
        assert json.load(file) == {"value": 10}
    fetch.assert_called_once_with({"citizen": "UA", "time": "2024-01"})
    upload.assert_called_once()
    assert not (OUTPUT_PATH / "2024-02.json").exists()
    assert "Finished downloading Eurostat data" not in caplog.text

def test_pipeline_manual_date_range(monkeypatch: pytest.MonkeyPatch, mock_pipeline: tuple[Mock, Mock, Mock]) -> None:
    monkeypatch.delenv("S3_BUCKET_NAME")
    monkeypatch.setattr("sys.argv", ["pipeline.py", "--start-month", "2025-12", "--end-month", "2026-02"])
    latest_months, fetch, upload = mock_pipeline
    main()

    latest_months.assert_not_called()
    months = ["2025-12", "2026-01", "2026-02"]
    assert fetch.call_args_list == [call({"citizen": "UA", "time": month}) for month in months]
    for month in months:
        assert (OUTPUT_PATH / f"{month}.json").is_file()
    upload.assert_not_called()

@pytest.mark.parametrize("args", [
    ["--start-month", "2026-01"],
    ["--end-month", "2026-02"],
    ["--start-month", "2026-02", "--end-month", "2026-01"],
    ["--start-month", "2026/01", "--end-month", "2026-02"],
    ["--start-month", "2026-01", "--end-month", "2026-13"]])
def test_pipeline_invalid_arguments(monkeypatch: pytest.MonkeyPatch, mock_pipeline: tuple[Mock, Mock, Mock], args: list[str]) -> None:
    monkeypatch.setattr("sys.argv", ["pipeline.py", *args])
    latest_months, fetch, upload = mock_pipeline
    with pytest.raises(SystemExit) as exc_info:
        main()

    assert exc_info.value.code == 2
    latest_months.assert_not_called()
    fetch.assert_not_called()
    upload.assert_not_called()
