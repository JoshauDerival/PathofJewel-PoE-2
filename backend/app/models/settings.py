from typing import Literal

from pydantic import BaseModel, Field


class SettingsUpdate(BaseModel):
    """Settings to change. Leave a field out to keep its current value."""

    provider: Literal["mock", "poe"] | None = Field(None, description='"poe" for live trade, "mock" for sample listings')
    league: str | None = Field(None, min_length=1, description="League name exactly as the trade site shows it")
    listing_status: Literal["available", "securable", "any"] | None = None
    fetch_limit: int | None = Field(None, ge=1, le=50, description="Listings fetched per estimate")
    poesessid: str | None = Field(None, description="POESESSID cookie; an empty string clears it")
    user_agent: str | None = Field(None, min_length=1)


# API field name -> Settings attribute
FIELD_TO_SETTING = {
    "provider": "TRADE_PROVIDER",
    "league": "POE_LEAGUE",
    "listing_status": "POE_LISTING_STATUS",
    "fetch_limit": "POE_FETCH_LIMIT",
    "poesessid": "POESESSID",
    "user_agent": "POE_USER_AGENT",
}
