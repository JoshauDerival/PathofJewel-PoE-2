# Path of Jewel

**A pricing engine for Path of Exile 2 jewels.**

Copy a jewel in game, paste it in, and Path of Jewel finds comparable listings on the official PoE 2 trade site. It then gives you an estimated value, a suggested listing price, a confidence score and the reasons behind the estimate.

![CI](https://github.com/JoshauDerival/PathofJewel-PoE-2/actions/workflows/ci.yml/badge.svg)

---

## Features

- **Paste and price:** reads the text PoE 2 copies with Ctrl+C: rarity, name, base type, item level and modifiers.
- **Live trade data:** searches the official PoE 2 trade site for similar jewels. Offline, it uses sample listings instead.
- **Automatic stat mapping:** matches every modifier line to its official trade stat ID.
- **Smart pricing:**
  - weighted similarity that compares roll values, not just mod names
  - prices in other currencies converted to Exalted Orbs
  - outlier removal
  - a similarity-weighted median price
- **Explained results:** each estimate comes with a confidence score and plain-language reasons.
- **Web UI and REST API:** a simple page at `/ui`, with interactive API docs at `/docs`.

---

## Desktop app (Windows)

Run `PathOfJewel.exe`: it opens in its own window and needs no Python. By default it prices against the live trade site. On first start it picks the current league, and if your league later ends it moves to the new one by itself.

Change the league, live or sample data and the listing filter in the bar at the top of the window. Changes apply at once and are saved in `%APPDATA%\PathOfJewel\settings.json`. That folder also holds the stat cache and `pathofjewel.log`.

To build the exe yourself (Python 3.10+ needed for the build only), run this from the repository root:

```powershell
powershell -ExecutionPolicy Bypass -File scripts\build_exe.ps1
```

The result is `dist\PathOfJewel.exe`. To run the desktop app from source instead: `pip install -r requirements.txt -r requirements-desktop.txt`, then `python desktop.py` in `backend/`.

---

## Quick start (server)

Requires Python 3.10+.

```bash
git clone https://github.com/JoshauDerival/PathofJewel-PoE-2.git
cd PathofJewel-PoE-2/backend
pip install -r requirements.txt
python -m uvicorn app.main:app --reload
```

Then open **http://127.0.0.1:8000/ui**. In game, hover a jewel, press **Ctrl+C**, paste it in and press **Estimate price**.

To use Docker instead, run this from the repository root:

```bash
docker compose up --build
```

### Live prices

Out of the box, prices come from sample listings so you can try it offline. For real market prices, copy `backend/.env.example` to `backend/.env` and set:

```env
TRADE_PROVIDER=poe
POE_LEAGUE=<current league>
POE_USER_AGENT=PathOfJewel/1.0 (contact: you@example.com)
```

`GET /leagues` lists the valid league names. Use the current league: Standard has very few listings. You can also change the league, the provider and the listing filter from the web UI. Those choices are saved and take priority over `.env`. All options are in [docs/setup.md](docs/setup.md).

---

## How it works

```
item text ─► parse ─► map mods to trade stat IDs ─► search trade site ─► fetch listings
                                                                              │
   estimate ◄─ weighted median ◄─ remove outliers ◄─ score similarity ◄─ convert to Exalted
```

1. **Parse** the copied text into base type, item level and modifiers.
2. **Map** each modifier to an official trade stat ID, with a weight for how much buyers value it.
3. **Search** for listings with the same base type and mods rolled at least 80% as high as yours.
4. **Compare:** score each listing's similarity, convert its price to Exalted Orbs, and drop outliers.
5. **Price:** take the similarity-weighted median, with a 5% undercut as the suggested listing price.

The full method is in [docs/pricing.md](docs/pricing.md).

---

## API

| Method | Path | Description |
| --- | --- | --- |
| POST | `/estimate-from-text` | Parse item text and price it |
| POST | `/estimate` | Price a jewel given as JSON |
| POST | `/parse-jewel` | Parse item text only |
| POST | `/build-trade-query` | Preview the trade search |
| GET | `/leagues` | Current PoE 2 leagues |
| GET / PUT | `/settings` | Read or change league, provider and other settings |
| GET | `/currency-rates` | Exchange rates in use |
| GET | `/health` | Health check |

Example:

```bash
curl -X POST http://127.0.0.1:8000/estimate-from-text \
  -H "Content-Type: application/json" \
  -d '{"item_text": "Ruby\nItem Level: 80\n+7% increased Maximum Life\n14% increased Fire Damage"}'
```

Request and response formats, plus the error codes, are in [docs/api.md](docs/api.md).

---

## Project structure

```
PathofJewel-PoE-2
├── backend
│   ├── app
│   │   ├── api          HTTP routes
│   │   ├── core         settings
│   │   ├── data         stat weights, currency rates, sample listings
│   │   ├── models       request and response models
│   │   ├── providers    sample and live trade listing sources
│   │   ├── services     parsing, stat mapping, similarity, pricing
│   │   └── main.py
│   ├── tests
│   ├── requirements.txt
│   └── .env.example
├── frontend             web UI (HTML, CSS, JS, no build step)
├── docs
├── Dockerfile
└── docker-compose.yml
```

**Stack:** Python, FastAPI, Pydantic, Requests · pytest, ruff · Docker · GitHub Actions.

For more on the design, see [docs/architecture.md](docs/architecture.md).

---

## Development

```bash
cd backend
pip install -r requirements-dev.txt
ruff check .
pytest -q
```

The tests run offline against sample data and mocked trade responses. CI runs the same checks and builds the Docker image on every push and pull request.

---

## Roadmap

- [x] Foundation: FastAPI backend, item parser, similarity engine, sample provider
- [x] Trade integration: official stat IDs, query builder, live search and fetch
- [x] Smart pricing: outlier removal, weighted median, confidence score, recommended price
- [x] Web interface
- [x] Production: Docker, automated tests, CI, caching, documentation
- [ ] Price history and saved searches
- [ ] Live currency exchange rates
- [ ] Better-tuned modifier weights

Release notes are in [CHANGELOG.md](CHANGELOG.md).

---

## Documentation

[Installation](docs/installation.md) · [Usage](docs/usage.md) · [Configuration](docs/setup.md) · [API](docs/api.md) · [Pricing](docs/pricing.md) · [Architecture](docs/architecture.md) · [Trade API notes](docs/trade-api.md)

---

## Contributing

Contributions are welcome. Read [CONTRIBUTING.md](CONTRIBUTING.md) and the [Code of Conduct](CODE_OF_CONDUCT.md), then open an issue or pull request.

## License

No license has been chosen yet. One will be added before the first public release.

---

*Path of Jewel is a fan project. It is not affiliated with or endorsed by Grinding Gear Games.*
