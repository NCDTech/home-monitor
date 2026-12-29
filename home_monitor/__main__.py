"""python -m home_monitor [--demo] [--config config.toml]"""
import argparse
import sys
import threading
import time
import tomllib
from pathlib import Path

from .sensors import board_readings, mock_reading
from .store import Store
from .web import make_server

DEFAULTS = {"room": "거실", "serial_port": "", "host": "127.0.0.1", "web_port": 8000,
            "save_seconds": 60, "data_file": "home_monitor.db"}


def load_config(path):
    if not path.exists():
        return dict(DEFAULTS)
    data = tomllib.loads(path.read_text(encoding="utf-8-sig"))
    unknown = data.keys() - DEFAULTS.keys()
    if unknown:
        sys.exit(f"{path}: 모르는 설정입니다: {', '.join(sorted(unknown))}")
    return {**DEFAULTS, **data}


def mock_readings():
    while True:
        yield mock_reading(time.time())
        time.sleep(2)


def collect(readings, store, state, save_seconds):
    saved = 0
    for r in readings:
        state["latest"], state["message"] = r, ""
        if r["ts"] - saved >= save_seconds:
            store.add(r)
            saved = r["ts"]


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser(prog="home_monitor")
    ap.add_argument("--demo", action="store_true", help="보드 없이 모의 센서로 엽니다")
    ap.add_argument("--config", type=Path, default=Path("config.toml"))
    args = ap.parse_args()
    cfg = load_config(args.config)
    state = {"room": cfg["room"], "demo": args.demo, "latest": None, "message": "첫 값을 기다리고 있습니다."}

    def report(text):
        state["message"] = text
        print(text, flush=True)

    if args.demo:
        store = Store(":memory:")
        now = int(time.time())
        store.add(*(mock_reading(ts) for ts in range(now - 7 * 86400, now, 120)))
        readings = mock_readings()
    else:
        try:
            import serial  # noqa: F401
        except ImportError:
            sys.exit("센서 보드를 읽으려면 먼저 pip install -r requirements.txt 를 실행하세요.")
        store = Store(cfg["data_file"])
        readings = board_readings(cfg["serial_port"], report)

    server = make_server(cfg["host"], cfg["web_port"], store, state)
    threading.Thread(target=collect, args=(readings, store, state, cfg["save_seconds"]), daemon=True).start()
    print(f"브라우저에서 http://localhost:{cfg['web_port']} 을 여세요. 끝내려면 Ctrl+C를 누르세요.", flush=True)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass


if __name__ == "__main__":
    main()
