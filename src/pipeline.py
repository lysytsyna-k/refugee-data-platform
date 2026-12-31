import argparse
import logging
import os
from datetime import date
from pathlib import Path

from src.extraction.eurostat import fetch_eurostat_data, get_latest_reporting_months, parse_month, save_raw_data
from src.storage.s3 import upload_to_s3

logger = logging.getLogger(__name__)


def main() -> None:
    """Download monthly Eurostat data for Ukrainian citizens."""
    parser = argparse.ArgumentParser(description=main.__doc__)
    parser.add_argument("--start-month", type=parse_month, metavar="YYYY-MM")
    parser.add_argument("--end-month", type=parse_month, metavar="YYYY-MM")
    args = parser.parse_args()

    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s: %(message)s")

    bucket_name = os.getenv("S3_BUCKET_NAME")
    if not bucket_name:
        logger.warning("S3_BUCKET_NAME is not configured. Saving files locally only.")

    if args.start_month is None and args.end_month is None:
        logger.info("Automatic mode: detecting latest reporting months")
        months = get_latest_reporting_months()
    elif args.start_month is None or args.end_month is None:
        parser.error("Both --start-month and --end-month must be provided together")
    elif args.start_month > args.end_month:
        parser.error("--start-month must be on or before --end-month")
    else:
        logger.info("Manual mode: %s to %s", args.start_month, args.end_month)
        months = []
        current = args.start_month
        while current <= args.end_month:
            months.append(current.strftime("%Y-%m"))
            if current.month == 12:
                current = date(current.year + 1, 1, 1)
            else:
                current = current.replace(month=current.month + 1)

    for month in months:
        data = fetch_eurostat_data({"citizen": "UA", "time": month})
        file_path = Path(f"data/raw/eurostat/{month}.json")
        save_raw_data(data, file_path)

        if bucket_name:
            upload_to_s3(file_path, bucket_name, f"eurostat/{month}.json")

    logger.info("Finished downloading Eurostat data for months: %s", ", ".join(months))

if __name__ == "__main__":
    main()
