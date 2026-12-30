import logging
from pathlib import Path

import boto3
from boto3.exceptions import S3UploadFailedError
from botocore.exceptions import BotoCoreError, ClientError

logger = logging.getLogger(__name__)

def upload_to_s3(file_path: Path, bucket_name: str, object_key: str) -> None:
    """Upload a local file to an S3 bucket."""
    if not file_path.is_file():
        raise FileNotFoundError(f"File not found: {file_path}")
    if file_path.stat().st_size == 0:
        raise ValueError(f"File is empty: {file_path}")
    try:
        s3_client = boto3.client("s3")
        s3_client.upload_file(str(file_path), bucket_name, object_key)
    except (BotoCoreError, ClientError, S3UploadFailedError):
        logger.exception("Failed to upload %s to S3", file_path)
        raise

    logger.info("Uploaded %s to s3://%s/%s", file_path, bucket_name, object_key)
