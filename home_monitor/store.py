"""Readings in one SQLite file on this PC."""
import sqlite3
import threading
import time


class Store:
    def __init__(self, path):
        self.lock = threading.Lock()
        self.db = sqlite3.connect(path, check_same_thread=False)
        self.db.execute("CREATE TABLE IF NOT EXISTS reading (ts INTEGER PRIMARY KEY, t REAL, h REAL, lux REAL)")

    def add(self, *readings):
        with self.lock, self.db:
            self.db.executemany("INSERT OR REPLACE INTO reading VALUES (:ts, :t, :h, :lux)", readings)

    def day(self, date):
        """All readings of one local day, date = 'YYYY-MM-DD'."""
        first = time.strptime(date, "%Y-%m-%d")
        start = time.mktime(first)
        end = time.mktime((first.tm_year, first.tm_mon, first.tm_mday + 1, 0, 0, 0, 0, 0, -1))
        with self.lock:
            return self.db.execute(
                "SELECT ts, t, h, lux FROM reading WHERE ts >= ? AND ts < ? ORDER BY ts", (start, end)).fetchall()
