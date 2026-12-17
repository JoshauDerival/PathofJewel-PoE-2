# Changelog

## Unreleased

### Added
- Windows desktop app: `PathOfJewel.exe`, built by `scripts/build_exe.ps1`, which opens the UI in its own window with no Python needed.
- Settings bar in the web UI and `GET/PUT /settings`: change the league, live or sample data, listing status, fetch limit and POESESSID without restarting. Choices are saved between runs.
- The UI picks the current league on first run and moves to the new league when a saved one ends.

### Changed
- The trade stat cache moved from `backend/app/data/cache/` to the user data folder.

## 1.0.0

### Added
- Live pricing against the official PoE 2 trade API (`TRADE_PROVIDER=poe`): search, batched fetch, normalized listings, caching.
- Automatic mapping of mod text to official trade stat ids, from the trade site's stat list (cached daily).
- Currency conversion to Exalted Orbs (`data/currency_rates.json`).
- Weighted similarity that accounts for roll values and extra mods.
- Outlier removal, similarity-weighted median, recommended listing price, confidence score and plain-language reasons.
- Web UI at `/ui`.
- Endpoints `/health`, `/leagues`, `/currency-rates`.
- Test suite (pytest), ruff linting, Dockerfile, docker-compose and GitHub Actions CI.
- Configuration via `backend/.env` (see `docs/setup.md`).

### Fixed
- Item parser took `Item Class: Jewels` as the base type and missed mods without `+` or `%`.
- Trade API URLs pointed at PoE 1 (`/api/trade`) instead of PoE 2 (`/api/trade2`).
- `online` listing status returns nothing on PoE 2 trade; default is now `available`.
- Live provider returned raw search results that the pricing service could not read.
- Rate limiting slept inside the request and then failed anyway; it now returns HTTP 429 with `Retry-After`.
- `/build-trade-query` ran a full estimate just to build the query.

## 0.1.0

- FastAPI backend, item parser, stat mapper, mock provider, weighted mock pricing, similarity scoring, trade query builder and live search/fetch test endpoints.
