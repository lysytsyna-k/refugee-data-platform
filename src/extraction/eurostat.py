import argparse
from html import parser
import json
import logging
import time
from datetime import date, timedelta
from pathlib import Path

import requests

EUROSTAT_URL = "https://ec.europa.eu/eurostat/api/dissemination/statistics/1.0/data/migr_asytpsm"
MAX_ATTEMPTS = 3
RETRYABLE_STATUS = {408, 429, 500, 502, 503, 504}

logger = logging.getLogger(__name__)


def fetch_eurostat_data(params: dict) -> dict:
    """Fetch a JSON-stat dataset, retrying temporary request failures."""
    month = params.get("time", "all")
    for attempt in range(1, MAX_ATTEMPTS + 1):
        logger.info("[%s] Eurostat request attempt %d/%d", month, attempt, MAX_ATTEMPTS)
        try:
            response = requests.get(EUROSTAT_URL, params=params, timeout=30)
            response.raise_for_status()
            break
        except (requests.ConnectionError, requests.Timeout, requests.HTTPError) as exc:
            if isinstance(exc, requests.HTTPError) and response.status_code not in RETRYABLE_STATUS:
                raise
            if attempt == MAX_ATTEMPTS:
                logger.error("[%s] Eurostat request failed after %d attempts: %s", month, attempt, exc)
                raise
            delay = 2 ** (attempt - 1)
            logger.warning("[%s] %s. Retrying in %d second(s)", month, exc, delay)
            time.sleep(delay)

    data = response.json()
    if not isinstance(data, dict) or data.get("class") != "dataset":
        raise ValueError("Expected a JSON-stat dataset from Eurostat")

    required = {"id", "size", "dimension", "value"}
    missing = required.difference(data)
    if missing:
        raise ValueError(f"Missing JSON-stat fields: {sorted(missing)}")

    values = data["value"]
    if not isinstance(values, (dict, list)) or not values:
        raise ValueError("Eurostat returned invalid or empty observations")

    logger.info("[%s] HTTP %d, received %d observations", month, response.status_code, len(values))
    return data


def save_raw_data(data: dict, output_path: Path) -> None:
    """Save the complete Eurostat response as UTF-8 JSON."""
    output_path.parent.mkdir(parents=True, exist_ok=True)
    with output_path.open("w", encoding="utf-8") as file:
        json.dump(data, file, ensure_ascii=False, indent=2)
    logger.info("[%s] Saved raw data to %s", output_path.stem, output_path)


def parse_month(value: str) -> date:
    """Parse YYYY-MM as the first day of the month."""
    month = date.fromisoformat(f"{value}-01")
    if month.isoformat()[:7] != value:
        raise ValueError("Expected YYYY-MM")
    return month

def get_latest_reporting_months() -> list[str]:
    params = {"citizen": "UA", "lastTimePeriod": 2}
    data = fetch_eurostat_data(params)
    months = data["dimension"]["time"]["category"]["index"]
    available_months = sorted(months.keys())
    latest_month = available_months[-1]
    latest_date = parse_month(latest_month)
    previous_date = latest_date - timedelta(days=1)
    previous_month = previous_date.strftime("%Y-%m")
    if previous_month in available_months:
        return [previous_month, latest_month]
    logger.warning("Previous reporting month %s is unavailable", previous_month)
    return [latest_month]


def main() -> None:
    """Download monthly Eurostat data for Ukrainian citizens."""
    parser = argparse.ArgumentParser(description=main.__doc__)
    parser.add_argument("--start-month", type=parse_month, metavar="YYYY-MM")
    parser.add_argument("--end-month", type=parse_month, metavar="YYYY-MM")
    args = parser.parse_args()

    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s: %(message)s")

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
        save_raw_data(data, Path(f"data/raw/eurostat/{month}.json"))
    logger.info("Finished downloading Eurostat data for months: %s", ", ".join(months))

if __name__ == "__main__":
    main()