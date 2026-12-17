from app.services.trade_client import TradeRateLimitError


def test_home_and_health(client):
    assert client.get("/").json()["provider"] == "mock"
    assert client.get("/health").json() == {"status": "ok"}


def test_parse_jewel(client, rare_ruby_text):
    response = client.post("/parse-jewel", json={"item_text": rare_ruby_text})
    assert response.status_code == 200
    assert response.json()["base_type"] == "Ruby"


def test_estimate_from_text(client, rare_ruby_text):
    response = client.post("/estimate-from-text", json={"item_text": rare_ruby_text})
    body = response.json()

    assert response.status_code == 200
    assert body["estimate"]["price"] > 0
    assert body["estimate"]["confidence_label"] in ("low", "medium", "high")
    assert len(body["matches"]) > 0


def test_estimate_from_empty_text_is_rejected(client):
    assert client.post("/estimate-from-text", json={"item_text": "   "}).status_code == 422


def test_estimate_with_json_jewel(client):
    jewel = {
        "base_type": "Ruby",
        "item_level": 82,
        "attributes": [{"id": "explicit.maximum_life", "name": "+7% increased Maximum Life", "value": 7}],
    }
    response = client.post("/estimate", json=jewel)
    assert response.status_code == 200
    assert response.json()["estimate"]["listing_count"] > 0


def test_build_trade_query(client):
    jewel = {"base_type": "Ruby", "attributes": [{"id": "explicit.maximum_life", "name": "life", "value": 7}]}
    response = client.post("/build-trade-query", json=jewel)
    assert response.json()["trade_query"]["query"]["stats"][0]["filters"][0]["id"] == "explicit.maximum_life"


def test_currency_rates(client):
    assert client.get("/currency-rates").json()["rates"]["exalted"] == 1


def test_rate_limit_becomes_429(client, monkeypatch):
    from app.providers.poe_trade_provider import poe_trade_provider

    def limited(*args, **kwargs):
        raise TradeRateLimitError(30)

    monkeypatch.setattr(poe_trade_provider, "search_raw", limited)
    response = client.post("/poe-search-test", json={"base_type": "Ruby", "attributes": []})

    assert response.status_code == 429
    assert response.headers["Retry-After"] == "30"


def test_ui_is_served(client):
    response = client.get("/ui")
    assert response.status_code == 200
    assert "Path of Jewel" in response.text
    assert client.get("/static/app.js").status_code == 200
