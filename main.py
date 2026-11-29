import json
import logging
from pathlib import Path

from dotenv import load_dotenv

from analyzer import analyze


def read_document(path: str) -> str:
    return Path(path).read_text(encoding="utf-8")



def main() -> None:
    load_dotenv()
    logging.basicConfig(level=logging.INFO, format="%(levelname)s: %(message)s")
    text = read_document("docs/sample_doc.txt")   
    print(json.dumps(analyze(text), ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()