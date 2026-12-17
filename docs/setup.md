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
