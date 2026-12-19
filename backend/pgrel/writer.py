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
    OPTIONS = dict(
        connect_timeout=2,
        target_session_attrs="read-write",   # accept only the primary
        application_name="pgrel-writer",
        keepalives=1, keepalives_idle=1, keepalives_interval=1,  # safety net for dead peers
    )

    def __init__(self, conninfo: dict, interval: float = 0.05, on_attempt=None,
                 client_timeout: float | None = None, conninfo_provider=None):
        super().__init__(daemon=True)
        self.conninfo = dict(conninfo, **self.OPTIONS)
        # Optional callable returning fresh connection details. Used after a restore, where the
        # new cluster has new credentials: after a failed attempt they are re-read (at most every
        # 2 s), like an application that reloads its database secret.
        self.conninfo_provider = conninfo_provider
        self._last_refresh = 0.0
        self.interval = interval
        self.on_attempt = on_attempt            # optional callback(Attempt), used for live metrics
        # None: wait as long as the driver waits (a naive client). A number: give up on a write
        # after that many seconds, like an application with a query timeout.
        self.client_timeout = client_timeout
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

    def _write(self, row_id: int) -> None:
        if self._conn is None or self._conn.closed:
            self._conn = psycopg.connect(**self.conninfo, autocommit=True)
        self._conn.execute(f"INSERT INTO {TABLE} (id) VALUES (%s)", (row_id,))

    def _write_with_timeout(self, row_id: int) -> None:
        """Runs the write in a helper thread and gives up after client_timeout seconds.

        A hanging socket cannot be interrupted reliably on Windows, so the helper thread and
        its connection are abandoned on timeout (the attempt is recorded as failed). If the
        abandoned INSERT commits later, the verifier reports it as an ambiguous write.
        """
        outcome: dict = {}
        done = threading.Event()

        def work():
            try:
                self._write(row_id)
            except Exception as e:  # noqa: BLE001
                outcome["error"] = e
            finally:
                done.set()

        threading.Thread(target=work, daemon=True).start()
        if not done.wait(self.client_timeout):
            self._conn = None  # abandon; the helper thread still holds it
            raise TimeoutError(f"client timeout after {self.client_timeout} s")
        if "error" in outcome:
            raise outcome["error"]

    def _refresh_conninfo(self) -> None:
        if self.conninfo_provider is None or time.perf_counter() - self._last_refresh < 2:
            return
        self._last_refresh = time.perf_counter()
        try:
            self.conninfo = dict(self.conninfo_provider(), **self.OPTIONS)
        except Exception:  # noqa: BLE001 - e.g. the secret does not exist yet
            pass

    def run(self) -> None:
        next_id = 0
        next_tick = time.perf_counter()
        while not self._stop_event.is_set():
            next_id += 1
            start = time.perf_counter()
            try:
                if self.client_timeout is None:
                    self._write(next_id)
                else:
                    self._write_with_timeout(next_id)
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
                self._refresh_conninfo()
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
