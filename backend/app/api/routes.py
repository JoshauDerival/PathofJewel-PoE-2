from fastapi import APIRouter, HTTPException, Query
from fastapi.responses import JSONResponse

from app.core.config import settings
from app.models.item_text import ItemTextRequest
from app.models.jewel import EstimateResponse, JewelRequest
from app.models.settings import FIELD_TO_SETTING, SettingsUpdate
from app.providers.poe_trade_provider import poe_trade_provider
from app.services.currency_service import currency_service
from app.services.item_parser_service import item_parser_service
from app.services.pricing_service import pricing_service
from app.services.trade_client import TradeAPIError, TradeRateLimitError, trade_client
from app.services.trade_data_service import trade_data_service
from app.services.trade_provider_service import trade_provider_service

router = APIRouter()


def trade_error_response(error: TradeAPIError) -> JSONResponse:
    headers = {}
    if isinstance(error, TradeRateLimitError):
        headers["Retry-After"] = str(error.retry_after)
    return JSONResponse(status_code=error.status_code, content={"detail": str(error)}, headers=headers)


@router.get("/")
def home():
    return {
        "message": "PoE2 Jewel Pricer API",
        "provider": trade_provider_service.name,
        "league": settings.POE_LEAGUE,
        "ui": "/ui",
        "docs": "/docs",
    }


@router.get("/health")
def health():
    return {"status": "ok"}


@router.post("/estimate", response_model=EstimateResponse)
def estimate(jewel: JewelRequest):
    try:
        return pricing_service.estimate_price(jewel)
    except TradeAPIError as error:
        return trade_error_response(error)


@router.post("/parse-jewel", response_model=JewelRequest)
def parse_jewel(request: ItemTextRequest):
    return item_parser_service.parse_jewel_text(request.item_text)


@router.post("/estimate-from-text", response_model=EstimateResponse)
def estimate_from_text(request: ItemTextRequest):
    if not request.item_text.strip():
        raise HTTPException(status_code=422, detail="item_text is empty. Paste an item copied with Ctrl+C in game.")
    try:
        jewel = item_parser_service.parse_jewel_text(request.item_text)
        return pricing_service.estimate_price(jewel)
    except TradeAPIError as error:
        return trade_error_response(error)


@router.post("/build-trade-query")
def build_trade_query(jewel: JewelRequest):
    return {"trade_query": pricing_service.build_query(jewel)}


def settings_view() -> dict:
    return {
        "provider": settings.TRADE_PROVIDER,
        "league": settings.POE_LEAGUE,
        "league_chosen": settings.league_chosen,
        "listing_status": settings.POE_LISTING_STATUS,
        "fetch_limit": settings.POE_FETCH_LIMIT,
        "poesessid_set": bool(settings.POESESSID),
        "user_agent": settings.POE_USER_AGENT,
        "settings_file": str(settings.SETTINGS_FILE),
    }


@router.get("/settings")
def get_settings():
    """Current settings. The POESESSID value itself is never returned."""
    return settings_view()


@router.put("/settings")
def update_settings(update: SettingsUpdate):
    """Change settings (league, live or sample data, ...). They apply at once and are saved for the next run."""
    changes = {FIELD_TO_SETTING[field]: value for field, value in update.model_dump(exclude_unset=True).items()}
    try:
        settings.update(changes)
    except ValueError as error:
        raise HTTPException(status_code=422, detail=str(error)) from error

    # Cached listings were found with the old settings; a new User-Agent or cookie needs a new session.
    poe_trade_provider.clear_cache()
    if {"POE_USER_AGENT", "POESESSID"} & changes.keys():
        trade_client.reset_session()
    return settings_view()


@router.get("/currency-rates")
def currency_rates():
    return currency_service.get_rates()


@router.get("/leagues")
def leagues():
    """PoE 2 leagues the trade site knows, to pick a value for POE_LEAGUE."""
    try:
        data = trade_client.get("data/leagues")
    except TradeAPIError as error:
        return trade_error_response(error)
    return {
        "configured": settings.POE_LEAGUE,
        "leagues": [league.get("id") for league in data.get("result", []) if league.get("realm", "poe2") == "poe2"],
    }


@router.get("/trade-stats")
def trade_stats():
    try:
        return trade_data_service.get_stats()
    except TradeAPIError as error:
        return trade_error_response(error)


@router.get("/trade-stats/search")
def search_trade_stats(keyword: str = Query(..., min_length=2)):
    try:
        return trade_data_service.search_stats(keyword)
    except TradeAPIError as error:
        return trade_error_response(error)


@router.post("/poe-search-test")
def poe_search_test(jewel: JewelRequest):
    """Runs one live trade search for the jewel and returns the raw result ids."""
    try:
        result = poe_trade_provider.search_raw(pricing_service.build_query(jewel))
    except TradeAPIError as error:
        return trade_error_response(error)

    return {
        "search_id": result.get("id"),
        "total_results": result.get("total", len(result.get("result", []))),
        "first_10_result_ids": result.get("result", [])[:10],
    }


@router.post("/poe-fetch-test")
def poe_fetch_test(jewel: JewelRequest):
    """Runs a live search, then fetches and normalizes the first 10 listings."""
    try:
        search_result = poe_trade_provider.search_raw(pricing_service.build_query(jewel))
        search_id = search_result.get("id")
        result_ids = search_result.get("result", [])[:10]

        if not search_id or not result_ids:
            return {"message": "No trade results found.", "search_id": search_id, "result_ids": result_ids}

        fetch_result = poe_trade_provider.fetch(result_ids, search_id)
    except TradeAPIError as error:
        return trade_error_response(error)

    results = fetch_result.get("result", []) or []
    return {
        "search_id": search_id,
        "fetched_count": len(results),
        "results": [poe_trade_provider.normalize(entry) for entry in results],
    }
