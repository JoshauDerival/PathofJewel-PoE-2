import os
import sys
from pathlib import Path

# Inside a PyInstaller build, bundled files are unpacked to sys._MEIPASS; otherwise use the repository root.
FROZEN = getattr(sys, "frozen", False)
BUNDLE_DIR = Path(getattr(sys, "_MEIPASS", Path(__file__).resolve().parent.parent.parent.parent))
FRONTEND_DIR = BUNDLE_DIR / "frontend"


def user_data_dir() -> Path:
    """Where saved settings and caches live: %APPDATA%\\PathOfJewel on Windows, ~/.config/PathOfJewel elsewhere."""
    override = os.getenv("PATHOFJEWEL_DATA_DIR")
    if override:
        return Path(override)
    if os.name == "nt":
        base = Path(os.getenv("APPDATA") or Path.home())
    else:
        base = Path(os.getenv("XDG_CONFIG_HOME") or Path.home() / ".config")
    return base / "PathOfJewel"
