import csv
import logging
import re
from pathlib import Path

from dotenv import load_dotenv

from analyzer import analyze
from rates import get_usd_rate

logger = logging.getLogger(__name__)
COLUMNS = ["file", "number", "date", "amount_rub", "amount_usd", "status"]


def parse_amount(value) -> float | None:
    """'120 000' -> 120000.0; всё непонятное -> None."""
    if value is None:
        return None
    cleaned = re.sub(r"[^\d,.]", "", str(value)).replace(",", ".")
    try:
        return float(cleaned)
    except ValueError:
        return None


def process_folder(folder: str = "docs", output: str = "results.csv") -> None:
    files = sorted(Path(folder).glob("*.txt"))
    rate = get_usd_rate()
    if rate is None:
        logger.warning("Курс недоступен, столбец amount_usd останется пустым")

    rows = []
    for path in files:
        try:
            data = analyze(path.read_text(encoding="utf-8"))
            rub = parse_amount(data["amount"])
            usd = round(rub / rate, 2) if rub is not None and rate else None
            rows.append({"file": path.name, "number": data["number"], "date": data["date"],
                         "amount_rub": rub, "amount_usd": usd, "status": "ok"})
        except (OSError, ValueError) as exc:  # один плохой файл не роняет всю обработку
            logger.error("Файл %s пропущен: %s", path.name, exc)
            rows.append({"file": path.name, "status": f"error: {exc}"})

    with open(output, "w", newline="", encoding="utf-8-sig") as f:  # utf-8-sig: Excel откроет без кракозябр
        writer = csv.DictWriter(f, fieldnames=COLUMNS)
        writer.writeheader()
        writer.writerows(rows)

    ok = sum(1 for r in rows if r["status"] == "ok")
    print(f"Обработано {ok} из {len(rows)}. Результат: {output}")


if __name__ == "__main__":
    load_dotenv()
    logging.basicConfig(level=logging.INFO, format="%(levelname)s: %(message)s")
    process_folder()