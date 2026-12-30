from pathlib import Path
from unittest.mock import Mock
import pytest
from boto3.exceptions import S3UploadFailedError
from botocore.exceptions import BotoCoreError, ClientError

from src.storage.s3 import upload_to_s3

@pytest.fixture
def mock_s3_client(monkeypatch: pytest.MonkeyPatch) -> Mock:
    client = Mock()
    monkeypatch.setattr("src.storage.s3.boto3.client", Mock(return_value=client))
    return client

@pytest.fixture
def json_file(tmp_path: Path) -> Path:
    file_path = tmp_path / "2026-11.json"
    file_path.write_text('{"value": 100}', encoding="utf-8")
    return file_path

def test_upload_to_s3_success(mock_s3_client: Mock, json_file: Path) -> None:
    bucket_name = "test-bucket"
    object_key = "eurostat/2026-11.json"
    upload_to_s3(json_file, bucket_name, object_key)
    mock_s3_client.upload_file.assert_called_once_with(str(json_file), bucket_name, object_key)

def test_upload_to_s3_missing_file(mock_s3_client: Mock, tmp_path: Path) -> None:
    file_path = tmp_path / "missing.json"
    with pytest.raises(FileNotFoundError, match="File not found"):
        upload_to_s3(file_path, "test-bucket", "eurostat/missing.json")
    mock_s3_client.upload_file.assert_not_called()