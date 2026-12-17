import json
from pathlib import Path

from app.core.config import settings
from app.services.text_utils import strip_mod_tags


class StatMapperService:
    """Maps a modifier line to a keyword, a weight (how much buyers value it) and a stat id."""

    def __init__(self):
        mapping_path = Path(__file__).parent.parent / "data" / "stat_mapping.json"

        with open(mapping_path, encoding="utf-8") as file:
            mapping = json.load(file)

        # Longest keyword first, so "maximum energy shield" wins over a shorter, looser match.
        self.stat_mapping = dict(sorted(mapping.items(), key=lambda item: -len(item[0])))

    def map_stat(self, stat_name: str) -> dict:
        stat_name_lower = strip_mod_tags(stat_name).lower()

        for keyword, data in self.stat_mapping.items():
            if keyword in stat_name_lower:
                return {
                    "matched": True,
                    "keyword": keyword,
                    "trade_stat_id": data["id"],
                    "weight": data["weight"],
                }

        return {"matched": False, "keyword": None, "trade_stat_id": None, "weight": 1}

    def weight_for_id(self, stat_id: str) -> float:
        for data in self.stat_mapping.values():
            if data["id"] == stat_id:
                return data["weight"]
        return 1

    def resolve_trade_id(self, mod_line: str, mod_type: str = "explicit") -> str:
        """The stat id the active trade provider understands, or '' if there is none."""
        if settings.TRADE_PROVIDER == "poe":
            from app.services.trade_data_service import trade_data_service

            return trade_data_service.resolve_stat_id(mod_line, mod_type) or ""

        return self.map_stat(mod_line)["trade_stat_id"] or ""


stat_mapper_service = StatMapperService()
