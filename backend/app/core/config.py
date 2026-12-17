import os

from dotenv import load_dotenv

load_dotenv()


def _int_env(name: str, default: int) -> int:
    try:
        return int(os.getenv(name, default))
    except (TypeError, ValueError):
        return default


class Settings:
    """Runtime settings, read from environment variables (or a .env file)."""

    def __init__(self):
        self.TRADE_PROVIDER: str = os.getenv("TRADE_PROVIDER", "mock").strip().lower()
        self.POE_LEAGUE: str = os.getenv("POE_LEAGUE", "Standard")
        self.POE_REALM: str = os.getenv("POE_REALM", "poe2")
        # "available" (instant buyout or seller online), "securable" (instant buyout only) or "any"
        self.POE_LISTING_STATUS: str = os.getenv("POE_LISTING_STATUS", "available")
        self.POE_USER_AGENT: str = os.getenv(
            "POE_USER_AGENT", "PathOfJewel/1.0 (+https://github.com/JoshauDerival/PathofJewel-PoE-2)"
        )
        self.POESESSID: str = os.getenv("POESESSID", "")
        self.POE_FETCH_LIMIT: int = max(1, min(_int_env("POE_FETCH_LIMIT", 20), 50))
        self.TRADE_CACHE_TTL: int = _int_env("TRADE_CACHE_TTL", 300)
        self.STATS_CACHE_TTL: int = _int_env("STATS_CACHE_TTL", 86400)
        self.CORS_ORIGINS: list[str] = [origin.strip() for origin in os.getenv("CORS_ORIGINS", "*").split(",") if origin.strip()]


settings = Settings()
