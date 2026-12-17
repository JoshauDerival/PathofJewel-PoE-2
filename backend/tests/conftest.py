import os
import sys
import tempfile
from pathlib import Path

# Tests always run offline against the mock provider, and never read or write the user's saved settings.
os.environ["TRADE_PROVIDER"] = "mock"
os.environ["PATHOFJEWEL_DATA_DIR"] = tempfile.mkdtemp(prefix="pathofjewel-tests-")
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import pytest  # noqa: E402
from fastapi.testclient import TestClient  # noqa: E402

from app.main import app  # noqa: E402

RARE_RUBY = """Item Class: Jewels
Rarity: Rare
Grim Bane
Ruby
--------
Item Level: 82
--------
+7% increased Maximum Life
14% increased Fire Damage
10% increased Critical Hit Chance
--------
Place into an allocated Jewel Socket on the Passive Skill Tree. Right click to remove from the Socket.
"""


@pytest.fixture
def client():
    return TestClient(app)


@pytest.fixture
def rare_ruby_text():
    return RARE_RUBY
