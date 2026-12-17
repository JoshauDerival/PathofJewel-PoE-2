"""Desktop launcher: runs the pricing server in the background and shows the UI in its own window.

    python desktop.py            # from backend/
    PathOfJewel.exe              # the packaged build (see scripts/build_exe.ps1)

Falls back to the default web browser when a native window is not available.
"""

import os
import socket
import sys
import threading
import time
import traceback
import webbrowser

# The desktop app prices against the live trade site unless the user picks sample data in the UI.
os.environ.setdefault("TRADE_PROVIDER", "poe")

from app.core.paths import user_data_dir  # noqa: E402

HOST = "127.0.0.1"
TITLE = "Path of Jewel"


def redirect_output() -> None:
    """A windowed build has no console: send output to a log file so errors can still be read."""
    if sys.stdout is not None and sys.stderr is not None:
        return
    log_dir = user_data_dir()
    log_dir.mkdir(parents=True, exist_ok=True)
    log = open(log_dir / "pathofjewel.log", "w", encoding="utf-8", buffering=1)  # noqa: SIM115
    sys.stdout = sys.stdout or log
    sys.stderr = sys.stderr or log


def bind_socket() -> socket.socket:
    """Bind to a port of our own (PATHOFJEWEL_PORT, or any free one), so several copies never clash."""
    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    port = int(os.getenv("PATHOFJEWEL_PORT", "0"))
    sock.bind((HOST, port))
    return sock


def start_server(sock: socket.socket):
    import uvicorn

    from app.main import app

    # Fixed implementations instead of "auto", so the packaged build needs no hidden imports.
    config = uvicorn.Config(app, loop="asyncio", http="h11", ws="none", lifespan="on", log_config=None, log_level="warning")
    server = uvicorn.Server(config)
    thread = threading.Thread(target=server.run, kwargs={"sockets": [sock]}, daemon=True)
    thread.start()

    deadline = time.time() + 30
    while not server.started:
        if not thread.is_alive() or time.time() > deadline:
            raise RuntimeError("The pricing server did not start. See pathofjewel.log in " + str(user_data_dir()))
        time.sleep(0.05)
    return server, thread


def show_window(url: str) -> bool:
    """Open the UI in a native window and block until it is closed. False if no native window is available."""
    if os.getenv("PATHOFJEWEL_BROWSER"):
        return False
    try:
        import webview
    except ImportError:
        return False
    try:
        webview.create_window(TITLE, url, width=1200, height=900, min_size=(640, 480), text_select=True)
        webview.start(private_mode=False, storage_path=str(user_data_dir() / "webview"))
        return True
    except Exception:
        traceback.print_exc()
        return False


def main() -> None:
    redirect_output()
    sock = bind_socket()
    url = f"http://{HOST}:{sock.getsockname()[1]}/ui"
    server, thread = start_server(sock)
    print(f"Path of Jewel is running at {url}", flush=True)

    if not show_window(url):
        # No native window: use the browser, and keep serving until this program is closed.
        webbrowser.open(url)
        print("Close this window (or press Ctrl+C) to stop Path of Jewel.", flush=True)
        try:
            while thread.is_alive():
                thread.join(0.5)
        except KeyboardInterrupt:
            pass

    server.should_exit = True
    thread.join(5)


if __name__ == "__main__":
    try:
        main()
    except Exception:
        traceback.print_exc()
        if getattr(sys, "frozen", False) and os.name == "nt":
            import ctypes

            ctypes.windll.user32.MessageBoxW(None, traceback.format_exc()[-1500:], TITLE + " failed to start", 0x10)
        sys.exit(1)
