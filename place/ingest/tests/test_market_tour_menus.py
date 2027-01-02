import pytest

from src import market_stores


def test_tour_menu_refresh_waits_for_every_market(monkeypatch):
    calls = []
    def request(*args, **kwargs):
        calls.append((args, kwargs))
        return {"data": {"markets": 2, "matched": 3, "failed": 1}}
    monkeypatch.setattr(market_stores.place_client, "_request", request)
    assert market_stores.refresh_tour_menus() == {"tourMenuMarkets": 2, "tourMenuMatched": 3, "tourMenuFailed": 1}
    assert calls == [(("POST", "/internal/markets/tour-menus", {}), {"timeout": 1800})]


def test_tour_menu_refresh_failure_is_not_hidden(monkeypatch):
    def request(*args, **kwargs):
        raise TimeoutError("unavailable")
    monkeypatch.setattr(market_stores.place_client, "_request", request)
    with pytest.raises(TimeoutError):
        market_stores.refresh_tour_menus()
