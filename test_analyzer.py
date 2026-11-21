import pytest

import analyzer
from analyzer import analyze, analyze_rules, parse_llm_json

SAMPLE = """АКТ выполненных работ № 15 от 12.03.2026
Сумма: 120 000 руб."""


def test_rules_extract_fields():
    result = analyze_rules(SAMPLE)
    assert result == {"number": "15", "date": "12.03.2026", "amount": "120 000"}


def test_parse_plain_json():
    raw = '{"number": "15", "date": "12.03.2026", "amount": "120 000"}'
    assert parse_llm_json(raw)["number"] == "15"


def test_parse_json_in_code_block():
    raw = '```json\n{"number": "7", "date": null, "amount": null}\n```'
    assert parse_llm_json(raw)["number"] == "7"


def test_parse_bad_json_raises():
    with pytest.raises(ValueError):
        parse_llm_json("это не JSON")


def test_fallback_without_key(monkeypatch):
    monkeypatch.delenv("LLM_API_KEY", raising=False)
    assert analyze(SAMPLE)["number"] == "15"


def test_fallback_when_llm_fails(monkeypatch):
    monkeypatch.setenv("LLM_API_KEY", "fake")

    def broken(_text):
        raise ValueError("сбой")

    monkeypatch.setattr(analyzer, "analyze_llm", broken)
    assert analyze(SAMPLE)["number"] == "15"

def test_parse_converts_numbers_to_strings():
    raw = '{"number": 15, "date": "12.03.2026", "amount": 120000}'
    result = parse_llm_json(raw)
    assert result["number"] == "15"
    assert result["amount"] == "120000" 