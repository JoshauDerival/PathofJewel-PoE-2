# Architecture

```
            FastAPI routes (app/api/routes.py)        Web UI (frontend/, served at /ui)
                         │
         ┌───────────────┴────────────────┐
         ▼                                ▼
  ItemParserService                 PricingService ─────────────┐
  (item text → JewelRequest)              │                     │
         │                                ├─ TradeQueryBuilder  │
         ▼                                ├─ TradeProviderService
  StatMapperService                       │     ├─ MockTradeProvider (data/mock_trade_listings.json)
  (weights, stat ids)                     │     └─ PoeTradeProvider ─ TradeClient ─ pathofexile.com/api/trade2
         │                                ├─ CurrencyService (data/currency_rates.json)
         ▼                                ├─ SimilarityService
  TradeDataService                        └─ PriceEstimatorService
  (official stat list, cached)
```

## Layers

- **`api/`**: HTTP routes. Translates trade-site errors into 429/502 responses.
- **`models/`**: Pydantic request and response models.
- **`services/`**: all the logic. Each service is a class with a module-level instance (`pricing_service`, …).
- **`providers/`**: where listings come from. Both providers return listings in one normalized shape:

  ```python
  {"id": str, "price": {"amount": float, "currency": str}, "seller": {"name": str, "online": bool},
   "item_level": int, "attributes": [{"id": str, "value": float | None}], "mods": [str]}
  ```

- **`core/config.py`**: settings from environment variables / `backend/.env`.
- **`data/`**: stat weights, currency rates, mock listings. The downloaded stat list is cached in the user data folder (`%APPDATA%\PathOfJewel\cache`, or `~/.config/PathOfJewel/cache`).

## Stat ids

Mock mode uses the readable ids in `stat_mapping.json` (`explicit.maximum_life`).
Live mode uses the trade site's ids (`explicit.stat_983749596`). `TradeDataService` downloads the site's stat
list once a day and finds the id for a mod line by comparing templates: numbers become `#`, so
`+7% increased maximum Life` and the site's `#% increased maximum Life` match.

`stat_mapping.json` is still used in live mode, for **weights**: how much buyers care about a mod. Mods it does not know get weight 1.

## Adding a provider

Write a class with `name` and `search(query: dict) -> list[dict]` returning normalized listings, then add it to `TradeProviderService.provider`.
