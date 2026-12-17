from app.models.jewel import JewelAttribute, JewelRequest
from app.services.currency_service import currency_service
from app.services.price_estimator_service import price_estimator_service
from app.services.pricing_service import pricing_service
from app.services.similarity_service import similarity_service
from app.services.trade_query_builder_service import trade_query_builder_service


def make_jewel(*attrs):
    return JewelRequest(
        base_type="Ruby",
        item_level=82,
        rarity="rare",
        attributes=[JewelAttribute(id=i, name=n, value=v) for i, n, v in attrs],
    )


def test_similarity_rewards_shared_mods_and_close_rolls():
    target = [
        {"id": "a", "value": 10, "weight": 10},
        {"id": "b", "value": 10, "weight": 5},
    ]
    exact = {"attributes": [{"id": "a", "value": 10}, {"id": "b", "value": 10}]}
    worse_roll = {"attributes": [{"id": "a", "value": 5}, {"id": "b", "value": 10}]}
    missing_heavy = {"attributes": [{"id": "b", "value": 10}]}
    extra = {"attributes": [{"id": "a", "value": 10}, {"id": "b", "value": 10}, {"id": "c", "value": 1}]}

    assert similarity_service.compare_listing(target, exact) == 1.0
    assert similarity_service.compare_listing(target, worse_roll) < 1.0
    assert similarity_service.compare_listing(target, missing_heavy) < similarity_service.compare_listing(target, worse_roll)
    assert similarity_service.compare_listing(target, extra) < 1.0
    assert similarity_service.compare_listing([], exact) == 0.0


def test_similarity_accepts_bare_id_strings():
    target = [{"id": "a", "value": 10, "weight": 1}]
    assert similarity_service.compare_listing(target, {"attributes": ["a"]}) == 1.0


def test_currency_conversion():
    assert currency_service.to_exalted(3, "exalted") == 3
    assert currency_service.to_exalted(1, "div") == currency_service.rates["divine"]
    assert currency_service.to_exalted(1, "unknown-orb") is None


def test_estimator_removes_outliers_and_scores_confidence():
    matches = [{"price_exalted": p, "similarity": 0.9} for p in (8, 9, 10, 9, 8, 500)]
    result = price_estimator_service.estimate(matches)

    assert result["outliers_removed"] == 1
    assert matches[-1].get("outlier") is True
    assert 8 <= result["price"] <= 10
    assert result["recommended_price"] < result["price"]
    assert result["confidence_label"] in ("medium", "high")


def test_estimator_with_no_listings():
    result = price_estimator_service.estimate([])
    assert result["price"] is None
    assert result["confidence"] == 0


def test_estimator_falls_back_to_weak_matches_with_low_confidence():
    matches = [{"price_exalted": 5, "similarity": 0.2}, {"price_exalted": 6, "similarity": 0.1}]
    result = price_estimator_service.estimate(matches)
    assert result["price"] is not None
    assert result["confidence"] < 0.5


def test_query_builder():
    jewel = make_jewel(
        ("explicit.maximum_life", "+7% increased Maximum Life", 7),
        ("explicit.fire_damage", "14% increased Fire Damage", 14),
        ("explicit.critical", "10% increased Critical Hit Chance", 10),
        ("", "Some unknown mod 3", 3),
    )
    query = trade_query_builder_service.build_jewel_query(jewel)
    group = query["query"]["stats"][0]

    assert query["query"]["type"] == "Ruby"
    assert query["query"]["filters"]["type_filters"]["filters"]["rarity"]["option"] == "rare"
    assert group["type"] == "count"
    assert group["value"]["min"] == 2
    assert len(group["filters"]) == 3
    assert group["filters"][1]["value"]["min"] == 11.2


def test_pricing_pipeline_on_mock_data():
    jewel = make_jewel(
        ("explicit.maximum_life", "+7% increased Maximum Life", 7),
        ("explicit.fire_damage", "14% increased Fire Damage", 14),
        ("explicit.critical", "10% increased Critical Hit Chance", 10),
    )
    result = pricing_service.estimate_price(jewel)

    assert result["estimate"]["price"] is not None
    assert result["matches"][0]["similarity"] >= result["matches"][-1]["similarity"]
    assert result["estimate"]["outliers_removed"] >= 1  # the 2 divine listing
    assert result["debug"]["provider"] == "mock"
    assert result["analysis"]["reasons"]


def test_pricing_without_known_mods_does_not_search():
    jewel = make_jewel(("", "Something odd 5", 5))
    result = pricing_service.estimate_price(jewel)

    assert result["estimate"]["price"] is None
    assert result["matches"] == []
    assert "could be matched to a trade stat" in result["analysis"]["reasons"][0]
