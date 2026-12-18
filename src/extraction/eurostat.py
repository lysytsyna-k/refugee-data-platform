import json
import logging
import time
from pathlib import Path

import requests

EUROSTAT_URL = "https://ec.europa.eu/eurostat/api/dissemination/statistics/1.0/data/migr_asytpsm"
MAX_ATTEMPTS = 3
RETRYABLE_STATUS = {408, 429, 500, 502, 503, 504}

logger = logging.getLogger(__name__)


def fetch_eurostat_data(params: dict) -> dict:
    """Fetch a JSON-stat dataset, retrying temporary request failures."""
    for attempt in range(1, MAX_ATTEMPTS + 1):
        logger.info("Eurostat request attempt %d/%d", attempt, MAX_ATTEMPTS)
        try:
            response = requests.get(EUROSTAT_URL, params=params, timeout=30)
            response.raise_for_status()
            break
        except (requests.ConnectionError, requests.Timeout, requests.HTTPError) as exc:
            if isinstance(exc, requests.HTTPError) and response.status_code not in RETRYABLE_STATUS:
                raise
            if attempt == MAX_ATTEMPTS:
                raise
            delay = 2 ** (attempt - 1)
            logger.warning("%s. Retrying in %d second(s)", exc, delay)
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

    logger.info("HTTP %d, received %d observations", response.status_code, len(values))
    return data


def save_raw_data(data: dict, output_path: Path) -> None:
    """Save the complete Eurostat response as UTF-8 JSON."""
    output_path.parent.mkdir(parents=True, exist_ok=True)
    with output_path.open("w", encoding="utf-8") as file:
        json.dump(data, file, ensure_ascii=False, indent=2)
    logger.info("Saved raw data to %s", output_path)


def main() -> None:
    """Save January 2024 totals for Ukrainian citizens across all reporting areas."""
    logging.basicConfig(level=logging.INFO, format="%(levelname)s: %(message)s")
    params = {"citizen": "UA", "time": "2024-01", "sex": "T", "age": "TOTAL"}
    data = fetch_eurostat_data(params)
    save_raw_data(data, Path("data/raw/eurostat/2024-01.json"))


if __name__ == "__main__":
    main()
