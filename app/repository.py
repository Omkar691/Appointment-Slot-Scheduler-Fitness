"""SQLite storage."""
import sqlite3
from contextlib import closing
from datetime import datetime


class BookingRepository:
    def __init__(self, path: str = "bookings.db"):
        self.path = path
        with closing(self._connect()) as db:
            db.execute(
                "CREATE TABLE IF NOT EXISTS bookings ("
                "id INTEGER PRIMARY KEY, studio_id TEXT, member_name TEXT,"
                "start_utc TEXT, end_utc TEXT, price_paise INTEGER)"
            )

    def _connect(self):
        return sqlite3.connect(self.path, isolation_level=None, timeout=10)

    def booked_times(self, studio_id: str, db=None):
        query = "SELECT start_utc, end_utc FROM bookings WHERE studio_id = ?"
        if db is None:
            with closing(self._connect()) as own:
                rows = own.execute(query, (studio_id,)).fetchall()
        else:
            rows = db.execute(query, (studio_id,)).fetchall()
        return [tuple(map(datetime.fromisoformat, row)) for row in rows]

    def add_if_free(self, studio_id, member_name, start, end, price_paise, check):
        """Run check(booked_times) and insert inside one write lock."""
        with closing(self._connect()) as db:
            db.execute("BEGIN IMMEDIATE")
            try:
                check(self.booked_times(studio_id, db))
                cursor = db.execute(
                    "INSERT INTO bookings VALUES (NULL, ?, ?, ?, ?, ?)",
                    (studio_id, member_name, start.isoformat(),
                     end.isoformat(), price_paise),
                )
                db.execute("COMMIT")
                return cursor.lastrowid
            except Exception:
                db.execute("ROLLBACK")
                raise