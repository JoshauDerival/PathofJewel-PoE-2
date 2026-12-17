import json
import os

from dotenv import load_dotenv

from app.core.paths import user_data_dir

load_dotenv()

PROVIDERS = ("mock", "poe")
LISTING_STATUSES = ("available", "securable", "any")

# Settings that can be changed while the app runs (from the web UI) and are saved between runs.
EDITABLE = ("TRADE_PROVIDER", "POE_LEAGUE", "POE_LISTING_STATUS", "POE_FETCH_LIMIT", "POESESSID", "POE_USER_AGENT")


def _int_env(name: str, default: int) -> int:
    try:
        return int(os.getenv(name, default))
    except (TypeError, ValueError):
        return default


def _normalize(key: str, value):
    """Check one editable setting and return it in canonical form, or raise ValueError."""
    if key == "TRADE_PROVIDER":
        value = str(value).strip().lower()
        if value not in PROVIDERS:
            raise ValueError(f"provider must be one of {', '.join(PROVIDERS)}")
    elif key == "POE_LISTING_STATUS":
        value = str(value).strip().lower()
        if value not in LISTING_STATUSES:
            raise ValueError(f"listing status must be one of {', '.join(LISTING_STATUSES)}")
    elif key == "POE_FETCH_LIMIT":
        value = max(1, min(int(value), 50))
    elif key in ("POE_LEAGUE", "POE_USER_AGENT"):
        value = str(value).strip()
        if not value:
            raise ValueError(f"{key} cannot be empty")
    elif key == "POESESSID":
        value = str(value).strip()
    return value


class Settings:
    """Runtime settings: defaults, then environment variables (or a .env file), then values saved from the UI."""

    def __init__(self, settings_file=None):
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

        self.SETTINGS_FILE = settings_file or user_data_dir() / "settings.json"
        # True when the league was set by the user (env or saved), not just the built-in default.
        self.league_chosen = "POE_LEAGUE" in os.environ
        self._apply(self._read_saved(), strict=False)

    def update(self, values: dict) -> None:
        """Validate and apply changed settings, then save them for the next run."""
        self._save(self._apply(values, strict=True))

    def editable(self) -> dict:
        return {key: getattr(self, key) for key in EDITABLE}

    def _apply(self, values: dict, strict: bool) -> dict:
        normalized = {}
        for key, value in values.items():
            if key not in EDITABLE or value is None:
                continue
            try:
                normalized[key] = _normalize(key, value)
            except (TypeError, ValueError):
                if strict:
                    raise
                # Ignore a bad value in a hand-edited settings file instead of failing to start.
        for key, value in normalized.items():
            setattr(self, key, value)
        if "POE_LEAGUE" in normalized:
            self.league_chosen = True
        return normalized

    def _read_saved(self) -> dict:
        try:
            with open(self.SETTINGS_FILE, encoding="utf-8") as file:
                data = json.load(file)
            return data if isinstance(data, dict) else {}
        except (OSError, ValueError):
            return {}

    def _save(self, changed: dict) -> None:
        saved = self._read_saved()
        saved.update(changed)
        try:
            self.SETTINGS_FILE.parent.mkdir(parents=True, exist_ok=True)
            with open(self.SETTINGS_FILE, "w", encoding="utf-8") as file:
                json.dump(saved, file, indent=2)
        except OSError:
            pass  # read-only location: the change still applies until restart


settings = Settings()
