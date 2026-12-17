import json
from pathlib import Path


class MockTradeProvider:
    """Offline sample listings, for development, tests and demos."""

    name = "mock"

    def __init__(self):
        path = Path(__file__).parent.parent / "data" / "mock_trade_listings.json"

        with open(path, encoding="utf-8") as file:
            self.listings = json.load(file)

    def search(self, query: dict) -> list[dict]:
        results = []

        for index, listing in enumerate(self.listings):
            attributes = [{"id": attr, "value": None} if isinstance(attr, str) else attr for attr in listing["attributes"]]
            results.append(
                {
                    "id": f"mock-{index + 1}",
                    "price": {"amount": listing["price"], "currency": listing["currency"]},
                    "seller": {"name": "Mock Seller", "online": True},
                    "item_level": listing.get("item_level", 82),
                    "attributes": attributes,
                    "mods": [f"{attr['id']}: {attr.get('value')}" for attr in attributes],
                    "similarity": 0.0,
                }
            )

        return results


mock_trade_provider = MockTradeProvider()
