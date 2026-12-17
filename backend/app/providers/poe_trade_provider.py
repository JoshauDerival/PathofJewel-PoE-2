import json

from app.core.config import settings
from app.services.cache import TTLCache
from app.services.text_utils import mod_value, strip_markup
from app.services.trade_client import trade_client

MOD_GROUPS = ("explicit", "implicit", "enchant", "rune", "fractured", "desecrated")


class PoeTradeProvider:
    """Live listings from the official Path of Exile 2 trade site."""

    name = "poe"

    def __init__(self):
        self._cache = TTLCache(settings.TRADE_CACHE_TTL)

    def clear_cache(self) -> None:
        self._cache.clear()

    # Raw API calls, kept for the debug endpoints.
    def search_raw(self, query: dict, league: str | None = None) -> dict:
        return trade_client.search(league or settings.POE_LEAGUE, query)

    def fetch(self, item_ids: list[str], query_id: str) -> dict:
        return trade_client.fetch(item_ids, query_id)

    def search(self, query: dict, league: str | None = None) -> list[dict]:
        """Search, fetch the cheapest listings and return them normalized like the mock provider's."""
        league = league or settings.POE_LEAGUE
        cache_key = league + "|" + json.dumps(query, sort_keys=True)
        return self._cache.get_or_set(cache_key, lambda: self._search_and_fetch(query, league))

    def _search_and_fetch(self, query: dict, league: str) -> list[dict]:
        search_result = self.search_raw(query, league)
        query_id = search_result.get("id")
        result_ids = search_result.get("result", [])[: settings.POE_FETCH_LIMIT]

        if not query_id or not result_ids:
            return []

        listings = []
        batch = trade_client.FETCH_BATCH_SIZE
        for start in range(0, len(result_ids), batch):
            fetched = self.fetch(result_ids[start : start + batch], query_id)
            for entry in fetched.get("result", []) or []:
                listing = self.normalize(entry)
                if listing:
                    listings.append(listing)

        return listings

    def normalize(self, entry: dict | None) -> dict | None:
        if not entry:
            return None

        listing = entry.get("listing") or {}
        price = listing.get("price") or {}
        if price.get("amount") is None or not price.get("currency"):
            return None

        item = entry.get("item") or {}
        hashes = (item.get("extended") or {}).get("hashes") or {}

        attributes = []
        mods = []
        for group in MOD_GROUPS:
            group_mods = item.get(f"{group}Mods") or []
            group_hashes = hashes.get(group) or []

            for position, mod in enumerate(group_mods):
                if isinstance(mod, dict):
                    # Current API: {"description": "13% increased [Totem] Life", "hash": "stat.explicit.stat_1", ...}
                    text = strip_markup(mod.get("description", ""))
                    stat_id = (mod.get("hash") or "").removeprefix("stat.")
                else:
                    # Older API: plain strings, with ids listed separately in extended.hashes.
                    text = strip_markup(str(mod))
                    stat_id = None
                    if len(group_hashes) == len(group_mods):
                        stat = group_hashes[position]
                        stat_id = stat[0] if isinstance(stat, list) and stat else None

                mods.append(text)
                if stat_id:
                    attributes.append({"id": stat_id, "value": mod_value(text)})

        account = listing.get("account") or {}
        return {
            "id": entry.get("id", ""),
            "price": {"amount": float(price["amount"]), "currency": price["currency"]},
            "seller": {
                "name": account.get("lastCharacterName") or account.get("name"),
                "online": bool(account.get("online")),
            },
            "item_level": item.get("ilvl"),
            "attributes": attributes,
            "mods": mods,
            "similarity": 0.0,
        }


poe_trade_provider = PoeTradeProvider()
