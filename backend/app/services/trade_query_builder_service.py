import math

from app.core.config import settings
from app.models.jewel import JewelRequest

# Ask for listings whose rolls are at least this share of ours, so slightly worse
# rolls count as comparable instead of only equal-or-better ones.
ROLL_TOLERANCE = 0.8


class TradeQueryBuilderService:
    """Builds the JSON body for a PoE 2 trade search from a jewel."""

    def build_jewel_query(self, jewel: JewelRequest) -> dict:
        filters = []

        for attribute in jewel.attributes:
            if not attribute.id:
                continue
            stat_filter: dict = {"id": attribute.id, "disabled": False}
            if attribute.value > 0:
                stat_filter["value"] = {"min": math.floor(attribute.value * ROLL_TOLERANCE * 10) / 10}
            filters.append(stat_filter)

        if len(filters) >= 3:
            # Require all but one of our mods, so near-identical jewels still show up.
            stat_group = {"type": "count", "filters": filters, "value": {"min": len(filters) - 1}}
        else:
            stat_group = {"type": "and", "filters": filters}

        query: dict = {
            "status": {"option": settings.POE_LISTING_STATUS},
            "stats": [stat_group],
        }

        if jewel.base_type and jewel.base_type != "Unknown Jewel":
            query["type"] = jewel.base_type

        if jewel.rarity == "unique" and jewel.name:
            query["name"] = jewel.name

        if jewel.rarity in ("normal", "magic", "rare", "unique"):
            query["filters"] = {"type_filters": {"filters": {"rarity": {"option": jewel.rarity}}}}

        return {"query": query, "sort": {"price": "asc"}}


trade_query_builder_service = TradeQueryBuilderService()
