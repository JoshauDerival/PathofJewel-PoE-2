import os
import sys
from pathlib import Path

# Tests always run offline against the mock provider.
os.environ["TRADE_PROVIDER"] = "mock"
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
