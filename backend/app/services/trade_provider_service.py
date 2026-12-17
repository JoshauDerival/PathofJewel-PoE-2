from app.core.config import settings
from app.providers.mock_provider import mock_trade_provider
from app.providers.poe_trade_provider import poe_trade_provider


class TradeProviderService:
    """Picks the listing source named by the TRADE_PROVIDER setting."""

    @property
    def provider(self):
        if settings.TRADE_PROVIDER == "mock":
            return mock_trade_provider
        if settings.TRADE_PROVIDER == "poe":
            return poe_trade_provider
        raise ValueError(f"Unknown trade provider: {settings.TRADE_PROVIDER!r} (use 'mock' or 'poe')")

    @property
    def name(self) -> str:
        return self.provider.name

    def search(self, query: dict) -> list[dict]:
        return self.provider.search(query)


trade_provider_service = TradeProviderService()
