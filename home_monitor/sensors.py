"""Where the readings come from: a mock room or the sensor board on USB.

A reading is a dict: ts (unix seconds), t (deg C), h (%), lux. A missing sensor gives None.
"""
import json
import math
import random
import time

RP2040_VID = 0x2E8A


def mock_reading(ts):
    """An ordinary room at time ts. Same ts, same reading, except for a little noise."""
    now = time.localtime(ts)
    hour = now.tm_hour + now.tm_min / 60 + now.tm_sec / 3600
    noise = random.Random(int(ts))
    warm = math.cos((hour - 15) / 24 * 2 * math.pi)  # warmest at 15:00
    sun = max(0.0, math.sin((hour - 7) / 11 * math.pi)) if 7 < hour < 18 else 0.0
    lamp = 180 if 18.5 < hour < 23.2 or 6.5 < hour < 7.6 else 0
    return {
        "ts": int(ts),
        "t": round(21.6 + 1.9 * warm + noise.uniform(-0.08, 0.08), 2),
        "h": round(43 - 6 * warm + noise.uniform(-0.4, 0.4), 1),
        "lux": round(max(0, 260 * sun + lamp + noise.uniform(-4, 4) * (sun > 0 or lamp > 0))),
    }


def parse_line(line, ts):
    """One JSON line from the board -> reading, or None if it is not one."""
    try:
        data = json.loads(line)
    except ValueError:
        return None
    if not isinstance(data, dict) or not {"t", "h", "lux"} <= data.keys():
        return None
    out = {"ts": int(ts)}
    for key in ("t", "h", "lux"):
        value = data[key]
        if value is not None and (isinstance(value, bool) or not isinstance(value, (int, float))):
            return None
        out[key] = value
    return out


def find_port():
    from serial.tools import list_ports
    ports = [p.device for p in list_ports.comports() if p.vid == RP2040_VID]
    return ports[0] if ports else None


def board_readings(port, report):
    """Yield readings from the board forever. Reopen the port when the cable is pulled."""
    import serial
    while True:
        name = port or find_port()
        if not name:
            report("센서 보드를 찾지 못했습니다. USB 선을 확인하세요.")
            time.sleep(5)
            continue
        try:
            with serial.Serial(name, 115200, timeout=10) as link:
                report(f"{name}에서 값을 읽습니다.")
                while True:
                    line = link.readline().decode("utf-8", "replace").strip()
                    reading = parse_line(line, time.time())
                    if reading:
                        yield reading
                    elif line:
                        report(f"보드: {line}")
        except serial.SerialException as e:
            report(f"{name} 연결이 끊어졌습니다. 5초 뒤에 다시 엽니다. ({e})")
            time.sleep(5)
