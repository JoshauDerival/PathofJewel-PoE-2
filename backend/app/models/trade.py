from pydantic import BaseModel, Field


class TradePrice(BaseModel):
    amount: float
    currency: str


class TradeSeller(BaseModel):
    name: str | None = None
    online: bool = False


class ListingAttribute(BaseModel):
    id: str
    value: float | None = None


class TradeListing(BaseModel):
    """A listing normalized to one shape, whichever provider it came from."""

    id: str
    price: TradePrice
    seller: TradeSeller | None = None
    item_level: int | None = None
    attributes: list[ListingAttribute] = Field(default_factory=list)
    mods: list[str] = Field(default_factory=list)
    similarity: float = 0.0


class TradeSearchResult(BaseModel):
    listings: list[TradeListing]
    total_results: int
