import json
import time
from pathlib import Path

from app.core.config import settings
from app.services.text_utils import mod_template
from app.services.trade_client import TradeAPIError, trade_client

CACHE_DIR = Path(__file__).parent.parent / "data" / "cache"
STATS_CACHE_FILE = CACHE_DIR / "trade_stats.json"


class TradeDataService:
    """Reads the trade site's list of stats and maps item text to official stat ids."""

    def __init__(self):
        self._stats: dict | None = None
        self._loaded_at = 0.0
        self._template_index: dict[str, str] | None = None

    def get_stats(self) -> dict:
        if self._stats is not None and time.time() - self._loaded_at < settings.STATS_CACHE_TTL:
            return self._stats

        stats = self._read_disk_cache()
        if stats is None:
            stats = trade_client.get("data/stats")
            self._write_disk_cache(stats)

        self._stats = stats
        self._loaded_at = time.time()
        self._template_index = None
        return stats

    def search_stats(self, keyword: str) -> dict:
        data = self.get_stats()
        keyword = keyword.lower()
        matches = []

        for group in data.get("result", []):
            for entry in group.get("entries", []):
                text = entry.get("text", "")
                if keyword in text.lower():
                    matches.append({"group": group.get("label", ""), "id": entry.get("id", ""), "text": text})

        return {"keyword": keyword, "count": len(matches), "matches": matches[:50]}

    def resolve_stat_id(self, mod_line: str, mod_type: str = "explicit") -> str | None:
        """Find the official stat id for one line of item text, or None."""
        try:
            index = self._build_index()
        except TradeAPIError:
            return None

        template = mod_template(mod_line)
        candidates = [template]
        if template.startswith("+"):
            candidates.append(template[1:])
        else:
            candidates.append("+" + template)

        for candidate in candidates:
            stat_id = index.get(f"{mod_type}|{candidate}")
            if stat_id:
                return stat_id
        return None

    def _build_index(self) -> dict[str, str]:
        stats = self.get_stats()
        if self._template_index is not None:
            return self._template_index

        index: dict[str, str] = {}
        for group in stats.get("result", []):
            for entry in group.get("entries", []):
                stat_id = entry.get("id", "")
                mod_type = stat_id.split(".", 1)[0]
                key = f"{mod_type}|{mod_template(entry.get('text', ''))}"
                index.setdefault(key, stat_id)

        self._template_index = index
        return index

    def _read_disk_cache(self) -> dict | None:
        try:
            if time.time() - STATS_CACHE_FILE.stat().st_mtime > settings.STATS_CACHE_TTL:
                return None
            with open(STATS_CACHE_FILE, encoding="utf-8") as file:
                return json.load(file)
        except (OSError, ValueError):
            return None

    def _write_disk_cache(self, stats: dict) -> None:
        try:
            CACHE_DIR.mkdir(parents=True, exist_ok=True)
            with open(STATS_CACHE_FILE, "w", encoding="utf-8") as file:
                json.dump(stats, file)
        except OSError:
            pass


trade_data_service = TradeDataService()
