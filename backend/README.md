# Path of Jewel – backend

FastAPI service that prices PoE 2 jewels. From this folder:

```bash
pip install -r requirements-dev.txt
python -m uvicorn app.main:app --reload   # http://127.0.0.1:8000/ui
pytest -q
```

Configuration: copy `.env.example` to `.env`. See [docs/setup.md](../docs/setup.md).
