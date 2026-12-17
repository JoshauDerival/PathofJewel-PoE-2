import json

import pytest

from app.core.config import Settings, settings


@pytest.fixture
def restore_settings():
    saved = settings.editable()
    yield
    for key, value in saved.items():
        setattr(settings, key, value)
    settings.SETTINGS_FILE.unlink(missing_ok=True)


def test_get_settings_hides_poesessid(client):
    body = client.get("/settings").json()
    assert body["provider"] == "mock"
    assert "poesessid" not in body
    assert body["poesessid_set"] is False


def test_change_league_applies_and_is_saved(client, restore_settings):
    response = client.put("/settings", json={"league": "Some League", "fetch_limit": 99})
    assert response.status_code == 422  # fetch_limit above 50

    response = client.put("/settings", json={"league": "  Some League ", "listing_status": "securable"})
    assert response.status_code == 200
    body = response.json()
    assert body["league"] == "Some League"
    assert body["listing_status"] == "securable"
    assert body["league_chosen"] is True
    assert client.get("/").json()["league"] == "Some League"

    saved = json.loads(settings.SETTINGS_FILE.read_text(encoding="utf-8"))
    assert saved == {"POE_LEAGUE": "Some League", "POE_LISTING_STATUS": "securable"}

    # A fresh start picks the saved values up again.
    reloaded = Settings(settings.SETTINGS_FILE)
    assert reloaded.POE_LEAGUE == "Some League"
    assert reloaded.POE_LISTING_STATUS == "securable"


def test_invalid_settings_are_rejected(client, restore_settings):
    assert client.put("/settings", json={"provider": "nope"}).status_code == 422
    assert client.put("/settings", json={"league": ""}).status_code == 422
    assert client.get("/settings").json()["provider"] == "mock"


def test_bad_saved_file_is_ignored(tmp_path):
    path = tmp_path / "settings.json"
    path.write_text(json.dumps({"TRADE_PROVIDER": "bogus", "POE_FETCH_LIMIT": 500, "POE_LEAGUE": "X"}), encoding="utf-8")
    defaults = Settings(tmp_path / "missing.json")
    loaded = Settings(path)
    assert loaded.TRADE_PROVIDER == defaults.TRADE_PROVIDER
    assert loaded.POE_FETCH_LIMIT == 50
    assert loaded.POE_LEAGUE == "X"

    path.write_text("not json", encoding="utf-8")
    assert Settings(path).POE_LEAGUE == defaults.POE_LEAGUE
