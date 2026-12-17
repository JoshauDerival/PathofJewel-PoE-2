# Path of Exile 2 trade API

The live provider talks to the same API the official trade site (pathofexile.com/trade2) uses. It is not a documented public API: GGG can change it at any time.

| Call | Endpoint |
| --- | --- |
| Search | `POST https://www.pathofexile.com/api/trade2/search/poe2/{league}` |
| Fetch listings | `GET  https://www.pathofexile.com/api/trade2/fetch/{id1,…,id10}?query={search id}&realm=poe2` |
| Stat list | `GET  https://www.pathofexile.com/api/trade2/data/stats` |
| Leagues | `GET  https://www.pathofexile.com/api/trade2/data/leagues` |
| Item bases | `GET  https://www.pathofexile.com/api/trade2/data/items` |

Notes from testing against the live site (December 2026):

- A search returns at most 100 result ids; fetch accepts at most 10 per call.
- Listing status must be `available`, `securable` or `any`. The old `online` value now returns no results.
- Fetched mods are objects: `{"description": "13% increased [Totem] Life", "hash": "stat.explicit.stat_686254215", …}`. The `[Keyword|Display]` markup is stripped before use. Older plain-string mods are still handled.
- `Standard` has few listings. Set `POE_LEAGUE` to the current league (see `GET /leagues`).

## Being a good API citizen

- Set `POE_USER_AGENT` to something that identifies you and how to reach you.
- Rate limits are enforced per IP. On HTTP 429 the API answers 429 with a `Retry-After` header instead of retrying in a loop.
- Searches are cached for `TRADE_CACHE_TTL` seconds (default 300) and the stat list for `STATS_CACHE_TTL` (default one day).
