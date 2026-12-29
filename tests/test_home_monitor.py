import json
import threading
import time
import unittest
import urllib.error
import urllib.request

from home_monitor.sensors import mock_reading, parse_line
from home_monitor.store import Store
from home_monitor.web import make_server


class ParseLine(unittest.TestCase):
    def test_good_line(self):
        self.assertEqual(parse_line('{"t":22.9,"h":38.4,"lux":310,"co2":0}', 5.7), {"ts": 5, "t": 22.9, "h": 38.4, "lux": 310})

    def test_missing_sensor_is_none(self):
        self.assertIsNone(parse_line('{"t":null,"h":null,"lux":3}', 0)["t"])

    def test_bad_lines(self):
        for line in ("", "boot", '{"t":1}', '{"t":"a","h":1,"lux":1}', "[1]", '{"t":22.9,"h":38'):
            self.assertIsNone(parse_line(line, 0), line)


class Mock(unittest.TestCase):
    def test_whole_day_is_plausible(self):
        start = time.mktime((2026, 1, 1, 0, 0, 0, 0, 0, -1))
        for r in (mock_reading(start + s) for s in range(0, 86400, 300)):
            self.assertTrue(18 < r["t"] < 25 and 30 < r["h"] < 55 and 0 <= r["lux"] < 500, r)


class Web(unittest.TestCase):
    def setUp(self):
        self.store = Store(":memory:")
        self.server = make_server("127.0.0.1", 0, self.store, {"room": "거실", "demo": True, "latest": None, "message": ""})
        threading.Thread(target=self.server.serve_forever, daemon=True).start()
        self.base = f"http://127.0.0.1:{self.server.server_port}"

    def tearDown(self):
        self.server.shutdown()
        self.server.server_close()

    def get(self, path):
        with urllib.request.urlopen(self.base + path, timeout=5) as r:
            return r.read()

    def test_page(self):
        self.assertIn("<!DOCTYPE html>", self.get("/").decode("utf-8"))

    def test_day_holds_only_that_day(self):
        midnight = time.mktime((2026, 1, 2, 0, 0, 0, 0, 0, -1))
        for ts in (midnight - 1, midnight, midnight + 86399, midnight + 86400):
            self.store.add({"ts": int(ts), "t": 20.0, "h": 40.0, "lux": 1})
        points = json.loads(self.get("/api/day?date=2026-01-02"))["points"]
        self.assertEqual([p[0] for p in points], [midnight, midnight + 86399])

    def test_wrong_date_and_address(self):
        for path, code in (("/api/day?date=x", 400), ("/../config.toml", 404)):
            with self.assertRaises(urllib.error.HTTPError) as e:
                self.get(path)
            self.assertEqual(e.exception.code, code)
            e.exception.close()


if __name__ == "__main__":
    unittest.main()
