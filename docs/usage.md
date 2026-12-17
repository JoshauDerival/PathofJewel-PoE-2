# Usage Guide

## Start the server

```bash
cd backend
python -m uvicorn app.main:app --reload
```

Or with Docker, from the repository root:

```bash
docker compose up --build
```

Then open:

- **Web UI:** http://127.0.0.1:8000/ui
- **API docs:** http://127.0.0.1:8000/docs

## Price a jewel

1. In Path of Exile 2, hover the jewel and press **Ctrl+C**.
2. Paste it into the web UI and press **Estimate price** (or **Ctrl+Enter**).

The result shows the estimated value, a suggested listing price, a confidence score, why that price was chosen, and the comparable listings (hover a row to see its mods; struck-through rows are outliers that were ignored).

From the command line:

```bash
curl -X POST http://127.0.0.1:8000/estimate-from-text \
  -H "Content-Type: application/json" \
  -d '{"item_text": "Ruby\nItem Level: 80\n+7% increased Maximum Life\n14% increased Fire Damage"}'
```

## Live prices

By default the server prices against sample listings. For real prices, put this in `backend/.env`:

```
TRADE_PROVIDER=poe
POE_LEAGUE=<current league>
POE_USER_AGENT=PathOfJewel/1.0 (contact: you@example.com)
```

`GET /leagues` lists valid league names. See [setup](setup.md) for every option.

## Development

```bash
cd backend
pip install -r requirements-dev.txt
ruff check .
pytest -q
```

Tests run offline: they use the mock provider and fake trade responses.
