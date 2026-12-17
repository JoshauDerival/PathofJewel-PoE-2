# API Reference

Base URL when running locally: `http://127.0.0.1:8000`. Interactive docs: `/docs`.

| Method | Path | What it does |
| --- | --- | --- |
| GET | `/` | API info: active provider, league, links |
| GET | `/health` | Liveness check, returns `{"status": "ok"}` |
| GET | `/ui` | The web interface |
| POST | `/parse-jewel` | Parse copied item text into a jewel |
| POST | `/estimate-from-text` | Parse item text and price it (main endpoint) |
| POST | `/estimate` | Price a jewel given as JSON |
| POST | `/build-trade-query` | Show the trade search that would be sent |
| GET | `/currency-rates` | Exchange rates used to convert prices to Exalted Orbs |
| GET | `/leagues` | PoE 2 leagues the trade site knows (live) |
| GET | `/trade-stats` | The trade site's full stat list (live, cached) |
| GET | `/trade-stats/search?keyword=life` | Search that list |
| POST | `/poe-search-test` | Debug: run one live search, return result ids |
| POST | `/poe-fetch-test` | Debug: live search, then fetch and normalize 10 listings |

## `POST /estimate-from-text`

Request:

```json
{ "item_text": "Item Class: Jewels\nRarity: Rare\nGhoul Cut\nRuby\n--------\nItem Level: 75\n--------\n13% increased Totem Life\n17% increased Damage with Warcries" }
```

Response (shortened):

```json
{
  "estimate": {
    "price": 1.0,
    "currency": "exalted",
    "listing_count": 9,
    "average": 1.0, "median": 1.0, "min": 1.0, "max": 1.0,
    "recommended_price": 0.95,
    "confidence": 0.92,
    "confidence_label": "high",
    "outliers_removed": 1
  },
  "matches": [
    { "id": "…", "price": 1, "currency": "exalted", "price_exalted": 1.0, "similarity": 0.84,
      "seller": "…", "item_level": 75, "mods": ["14% increased Totem Life", "…"], "outlier": false }
  ],
  "analysis": {
    "matched_stats": [ { "name": "13% increased Totem Life", "value": 13, "trade_stat_id": "explicit.stat_686254215", "weight": 1, "…": "…" } ],
    "unmatched_stats": [],
    "total_score": 30,
    "reasons": ["Found 20 listing(s); 20 share at least 50% of the jewel's weighted mods.", "…"]
  },
  "debug": { "trade_query": { "query": { "…": "…" } }, "provider": "poe", "listings_considered": 20, "similarity_ready": true },
  "note": "…"
}
```

All prices in `estimate` are in Exalted Orbs.

## `POST /estimate`

Same response, but the jewel is given directly:

```json
{
  "base_type": "Ruby",
  "item_level": 82,
  "rarity": "rare",
  "attributes": [
    { "id": "explicit.maximum_life", "name": "+7% increased Maximum Life", "value": 7 }
  ]
}
```

`id` must be a stat id for the active provider: the ids in `backend/app/data/stat_mapping.json` for mock mode, official trade ids (`explicit.stat_…`) for live mode. `/parse-jewel` fills them in for you.

## Errors

| Status | When |
| --- | --- |
| 422 | Invalid request body, or empty `item_text` |
| 429 | The PoE trade site rate-limited us. The `Retry-After` header says how long to wait |
| 502 | The PoE trade site could not be reached or returned an error |
