# Configuration

Copy `backend/.env.example` to `backend/.env` and edit it. Every setting is optional.

| Variable | Default | Meaning |
| --- | --- | --- |
| `TRADE_PROVIDER` | `mock` | `mock` for sample listings (offline), `poe` for the live trade site |
| `POE_LEAGUE` | `Standard` | League to search, exactly as the trade site names it (`GET /leagues`) |
| `POE_LISTING_STATUS` | `available` | `available`, `securable` (instant buyout only) or `any` |
| `POE_USER_AGENT` | project name + URL | Sent with every request; include a way to contact you |
| `POESESSID` | empty | Session cookie, only if the trade API starts requiring a login |
| `POE_FETCH_LIMIT` | `20` | Listings fetched per estimate (1–50) |
| `TRADE_CACHE_TTL` | `300` | Seconds to cache a search |
| `STATS_CACHE_TTL` | `86400` | Seconds to cache the trade stat list |
| `CORS_ORIGINS` | `*` | Comma-separated origins allowed to call the API from a browser |

Data files in `backend/app/data/` you may want to edit:

- `currency_rates.json`: value of each currency in Exalted Orbs.
- `stat_mapping.json`: keyword → weight (and mock stat id).
- `mock_trade_listings.json`: sample listings for mock mode.

## Changing settings while the app runs

The league, provider (`poe` or `mock`), listing status, fetch limit, POESESSID and User-Agent can also be changed from the bar at the top of the web UI, or with `PUT /settings`:

```bash
curl -X PUT http://127.0.0.1:8000/settings -H "Content-Type: application/json" \
  -d '{"league": "Standard", "provider": "poe", "listing_status": "securable"}'
```

Changes apply at once and are saved to `settings.json` in the user data folder: `%APPDATA%\PathOfJewel` on Windows, `~/.config/PathOfJewel` elsewhere, or `PATHOFJEWEL_DATA_DIR` if set. Saved values take priority over environment variables and `.env`. Delete the file to go back to them.

The desktop app (`backend/desktop.py`, or `PathOfJewel.exe`) also reads `PATHOFJEWEL_PORT` (default: any free port) and `PATHOFJEWEL_BROWSER=1`, which opens the UI in your web browser instead of a window.
