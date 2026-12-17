import json
from pathlib import Path

RATES_PATH = Path(__file__).parent.parent / "data" / "currency_rates.json"

ALIASES = {
    "ex": "exalted",
    "exalt": "exalted",
    "exalted-orb": "exalted",
    "div": "divine",
    "divine-orb": "divine",
    "c": "chaos",
    "chaos-orb": "chaos",
}


class CurrencyService:
    """Converts prices to Exalted Orbs so listings in different currencies can be compared."""

    BASE_CURRENCY = "exalted"

    def __init__(self):
        with open(RATES_PATH, encoding="utf-8") as file:
            raw = json.load(file)
        self.rates = {key: float(value) for key, value in raw.items() if not key.startswith("_")}

    def normalize(self, currency: str) -> str:
        key = (currency or "").strip().lower()
        return ALIASES.get(key, key)

    def to_exalted(self, amount: float, currency: str) -> float | None:
        rate = self.rates.get(self.normalize(currency))
        if rate is None:
            return None
        return round(amount * rate, 4)

    def get_rates(self) -> dict:
        return {"base": self.BASE_CURRENCY, "rates": self.rates}


currency_service = CurrencyService()
