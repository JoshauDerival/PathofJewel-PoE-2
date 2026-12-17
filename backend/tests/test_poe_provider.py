from app.core.config import settings
from app.providers.poe_trade_provider import PoeTradeProvider
from app.services import trade_data_service as tds_module
from app.services.trade_data_service import TradeDataService

FETCH_ENTRY = {
    "id": "abc123",
    "listing": {
        "price": {"type": "~price", "amount": 5, "currency": "exalted"},
        "account": {"name": "Seller#1234", "lastCharacterName": "SellerChar", "online": {"league": "Standard"}},
    },
    "item": {
        "ilvl": 81,
        "baseType": "Ruby",
        "explicitMods": ["+7% increased maximum Life", "14% increased Fire Damage"],
        "extended": {"hashes": {"explicit": [["explicit.stat_1", [0]], ["explicit.stat_2", [1]]]}},
    },
}

STATS = {
    "result": [
        {
            "label": "Explicit",
            "entries": [
                {"id": "explicit.stat_1", "text": "#% increased maximum Life", "type": "explicit"},
                {"id": "explicit.stat_2", "text": "#% increased Fire Damage", "type": "explicit"},
                {"id": "explicit.stat_3", "text": "+#% to Fire Resistance", "type": "explicit"},
            ],
        },
        {"label": "Implicit", "entries": [{"id": "implicit.stat_9", "text": "#% increased Fire Damage"}]},
    ]
}


def test_normalize_live_listing():
    listing = PoeTradeProvider().normalize(FETCH_ENTRY)

    assert listing["id"] == "abc123"
    assert listing["price"] == {"amount": 5.0, "currency": "exalted"}
    assert listing["seller"] == {"name": "SellerChar", "online": True}
    assert listing["item_level"] == 81
    assert listing["attributes"] == [
        {"id": "explicit.stat_1", "value": 7.0},
        {"id": "explicit.stat_2", "value": 14.0},
    ]


def test_normalize_current_api_mod_objects():
    entry = {
        "id": "new1",
        "listing": {"price": {"amount": 1, "currency": "alch"}, "account": {"name": "X#1", "online": None}},
        "item": {
            "ilvl": 22,
            "explicitMods": [
                {"description": "13% increased [Totem] Life", "hash": "stat.explicit.stat_686254215"},
                {"description": "17% increased Damage with [Warcry|Warcries]", "hash": "stat.explicit.stat_1594812856"},
            ],
            "extended": {"hashes": {"explicit": [["explicit.stat_686254215", [0]], ["explicit.stat_1594812856", [1]]]}},
        },
    }
    listing = PoeTradeProvider().normalize(entry)

    assert listing["seller"] == {"name": "X#1", "online": False}
    assert listing["mods"] == ["13% increased Totem Life", "17% increased Damage with Warcries"]
    assert listing["attributes"] == [
        {"id": "explicit.stat_686254215", "value": 13.0},
        {"id": "explicit.stat_1594812856", "value": 17.0},
    ]


def test_normalize_skips_unpriced_listing():
    entry = {**FETCH_ENTRY, "listing": {"price": None}}
    assert PoeTradeProvider().normalize(entry) is None
    assert PoeTradeProvider().normalize(None) is None


def test_search_fetches_in_batches_and_caches(monkeypatch):
    provider = PoeTradeProvider()
    ids = [f"id{i}" for i in range(15)]
    fetch_calls = []

    monkeypatch.setattr(settings, "POE_FETCH_LIMIT", 15)
    monkeypatch.setattr(provider, "search_raw", lambda query, league=None: {"id": "q1", "result": ids})

    def fake_fetch(item_ids, query_id):
        fetch_calls.append(list(item_ids))
        return {"result": [{**FETCH_ENTRY, "id": item_id} for item_id in item_ids]}

    monkeypatch.setattr(provider, "fetch", fake_fetch)

    listings = provider.search({"query": {}})
    assert len(listings) == 15
    assert [len(call) for call in fetch_calls] == [10, 5]

    provider.search({"query": {}})
    assert len(fetch_calls) == 2  # second call came from the cache


def test_resolve_stat_id_from_trade_text(monkeypatch):
    service = TradeDataService()
    monkeypatch.setattr(tds_module.trade_client, "get", lambda endpoint: STATS)
    monkeypatch.setattr(service, "_read_disk_cache", lambda: None)
    monkeypatch.setattr(service, "_write_disk_cache", lambda stats: None)

    assert service.resolve_stat_id("+7% increased Maximum Life") == "explicit.stat_1"
    assert service.resolve_stat_id("14% increased Fire Damage") == "explicit.stat_2"
    assert service.resolve_stat_id("14% increased Fire Damage", "implicit") == "implicit.stat_9"
    assert service.resolve_stat_id("12% to Fire Resistance") == "explicit.stat_3"
    assert service.resolve_stat_id("Totally made up 5") is None
    assert service.search_stats("fire")["count"] == 3
