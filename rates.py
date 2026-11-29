import logging
import time

import httpx

logger = logging.getLogger(__name__)

CBR_URL = "https://www.cbr-xml-daily.ru/daily_json.js"


def get_usd_rate(retries: int = 3) -> float | None:
    """Курс доллара по данным ЦБ РФ. При сбоях повторяет запрос, потом возвращает None."""
    for attempt in range(1, retries + 1):
        try:
            response = httpx.get(CBR_URL, timeout=10.0)
            response.raise_for_status()
            return float(response.json()["Valute"]["USD"]["Value"])
        except (httpx.HTTPError, KeyError, ValueError) as exc:
            logger.warning("Курс не получен (попытка %s из %s): %s", attempt, retries, exc)
            time.sleep(2 ** (attempt - 1))  # пауза растёт: 1, 2, 4 секунды
    return None