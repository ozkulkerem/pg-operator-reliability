"""Writer: inserts one uniquely numbered row into PostgreSQL at a fixed interval.

Every attempt is recorded (id, start/end time, success, error type). An id whose
INSERT returned successfully (autocommit) is "confirmed". After the experiment,
confirmed ids missing from the table give the RPO (data loss).
"""
import threading
import time
from dataclasses import dataclass

import psycopg

TABLE = "write_probe"


@dataclass
class Attempt:
    id: int
    start: float      # perf_counter seconds
    end: float
    success: bool
    error: str = ""


class Writer(threading.Thread):
    def __init__(self, conninfo: dict, interval: float = 0.05, on_attempt=None):
        super().__init__(daemon=True)
        self.conninfo = dict(
            conninfo,
            connect_timeout=2,
            target_session_attrs="read-write",   # accept only the primary
            application_name="pgrel-writer",
            keepalives=1, keepalives_idle=1, keepalives_interval=1,  # safety net for dead peers
        )
        self.interval = interval
        self.on_attempt = on_attempt            # optional callback(Attempt), used for live metrics
        self.attempts: list[Attempt] = []
        self._stop_event = threading.Event()
        self._conn = None

    @staticmethod
    def prepare_table(conninfo: dict) -> None:
        with psycopg.connect(**conninfo, autocommit=True) as c:
            c.execute(f"DROP TABLE IF EXISTS {TABLE}")
            c.execute(f"CREATE TABLE {TABLE} (id bigint PRIMARY KEY, "
                      f"server_time timestamptz DEFAULT clock_timestamp())")

    def stop(self) -> None:
        self._stop_event.set()

    def run(self) -> None:
        next_id = 0
        next_tick = time.perf_counter()
        while not self._stop_event.is_set():
            next_id += 1
            start = time.perf_counter()
            try:
                if self._conn is None or self._conn.closed:
                    self._conn = psycopg.connect(**self.conninfo, autocommit=True)
                self._conn.execute(f"INSERT INTO {TABLE} (id) VALUES (%s)", (next_id,))
                attempt = Attempt(next_id, start, time.perf_counter(), True)
            except Exception as e:  # noqa: BLE001 - every error type is recorded
                text = str(e).strip()
                message = text.splitlines()[0][:160] if text else ""
                attempt = Attempt(next_id, start, time.perf_counter(), False,
                                  f"{type(e).__name__}: {message}")
                try:
                    if self._conn is not None:
                        self._conn.close()
                except Exception:  # noqa: BLE001
                    pass
                self._conn = None
            self.attempts.append(attempt)
            if self.on_attempt is not None:
                try:
                    self.on_attempt(attempt)
                except Exception:  # noqa: BLE001 - live metrics must never break measurement
                    pass
            next_tick += self.interval
            wait = next_tick - time.perf_counter()
            if wait > 0:
                time.sleep(wait)
            else:
                next_tick = time.perf_counter()  # fell behind: do not try to catch up
        if self._conn is not None:
            self._conn.close()
