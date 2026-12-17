# Installation Guide

## Prerequisites

- Python 3.10 or newer (3.12 recommended)
- Git
- Optional: Docker

## 1. Clone

```bash
git clone https://github.com/JoshauDerival/PathofJewel-PoE-2.git
cd PathofJewel-PoE-2/backend
```

## 2. Virtual environment

macOS/Linux:

```bash
python3 -m venv .venv
source .venv/bin/activate
```

Windows (PowerShell):

```powershell
py -m venv .venv
.venv\Scripts\Activate.ps1
```

## 3. Dependencies

```bash
python -m pip install --upgrade pip
pip install -r requirements.txt        # to run
pip install -r requirements-dev.txt    # to develop and test
```

## 4. Configure (optional)

```bash
cp .env.example .env
```

See [setup](setup.md).

## 5. Run

```bash
python -m uvicorn app.main:app --reload
```

Open http://127.0.0.1:8000/ui.

## 6. Test

```bash
pytest -q
```

## Docker instead

From the repository root:

```bash
docker compose up --build
```

## Common issues

- **`python` not found:** try `python3` (macOS/Linux) or `py` (Windows).
- **PowerShell blocks `Activate.ps1`:** run `Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser`.
- **`ModuleNotFoundError: app`:** run uvicorn from the `backend` folder.
- **Live mode finds no listings:** set `POE_LEAGUE` to the current league; `Standard` is nearly empty.
