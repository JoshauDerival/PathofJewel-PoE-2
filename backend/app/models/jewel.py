from pydantic import BaseModel, Field


class JewelAttribute(BaseModel):
    id: str = ""
    name: str
    value: float = 0.0
    type: str = "explicit"


class JewelRequest(BaseModel):
    base_type: str
    item_level: int = 0
    rarity: str | None = None
    name: str | None = None
    attributes: list[JewelAttribute] = Field(default_factory=list)


class PriceEstimate(BaseModel):
    price: float | None
    currency: str
    listing_count: int
    average: float | None = None
    median: float | None = None
    min: float | None = None
    max: float | None = None
    recommended_price: float | None = None
    confidence: float = 0.0
    confidence_label: str = "none"
    outliers_removed: int = 0


class TradeMatch(BaseModel):
    id: str = ""
    price: float
    currency: str
    price_exalted: float | None = None
    similarity: float
    seller: str | None = None
    item_level: int | None = None
    mods: list[str] = Field(default_factory=list)
    outlier: bool = False


class EstimateAnalysis(BaseModel):
    matched_stats: list[dict]
    unmatched_stats: list[dict]
    total_score: float = 0.0
    reasons: list[str] = Field(default_factory=list)


class EstimateDebug(BaseModel):
    trade_query: dict
    similarity_ready: bool
    provider: str = "mock"
    listings_considered: int = 0


class EstimateResponse(BaseModel):
    estimate: PriceEstimate
    matches: list[TradeMatch]
    analysis: EstimateAnalysis
    debug: EstimateDebug
    note: str
