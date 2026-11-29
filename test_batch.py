import httpx

import rates
from batch import parse_amount


def test_parse_amount_with_spaces():
    assert parse_amount("120 000") == 120000.0


def test_parse_amount_none_and_garbage():
    assert parse_amount(None) is None
    assert parse_amount("abc") is None


class FakeResponse:
    def raise_for_status(self):
        pass

    def json(self):
        return {"Valute": {"USD": {"Value": 80.5}}}


def test_get_usd_rate_ok(monkeypatch):
    monkeypatch.setattr(rates.httpx, "get", lambda *a, **k: FakeResponse())
    assert rates.get_usd_rate() == 80.5


def test_get_usd_rate_none_after_retries(monkeypatch):
    def fail(*a, **k):
        raise httpx.ConnectError("нет сети")

    monkeypatch.setattr(rates.httpx, "get", fail)
    monkeypatch.setattr(rates.time, "sleep", lambda _s: None)
    assert rates.get_usd_rate(retries=2) is None