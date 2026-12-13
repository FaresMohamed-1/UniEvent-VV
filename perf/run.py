"""Run the load test: 1, 10 and 30 users, three runs each, fresh data every run.

    python perf/run.py               all nine runs (about 10 minutes)
    python perf/run.py 10 1 20       one run: users, run number, seconds
"""
import math
import sqlite3
import subprocess
import sys
import tempfile
import time
import urllib.request
from contextlib import contextmanager
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
RESULTS = ROOT / "evidence" / "performance"
URL = "http://127.0.0.1:5055"


@contextmanager
def server():
    """A new server process on a new database, stopped afterwards."""
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as folder:
        path = str(Path(folder) / "perf.db")
        process = subprocess.Popen([sys.executable, str(ROOT / "perf" / "server.py"), path], cwd=ROOT,
                                   stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        try:
            for _ in range(150):
                if process.poll() is not None:
                    raise RuntimeError("The test server did not start (is port 5055 in use?)")
                try:
                    urllib.request.urlopen(URL + "/about", timeout=1)
                    break
                except OSError:
                    time.sleep(0.2)
            else:
                raise RuntimeError("The test server did not answer")
            yield path
        finally:
            process.terminate()
            process.wait()


def one_run(users, number, seconds):
    prefix = RESULTS / f"u{users:02d}-run{number}"
    with server() as path:
        subprocess.run(
            [sys.executable, "-m", "locust", "-f", str(ROOT / "perf" / "locustfile.py"), "--headless",
             "-u", str(users), "-r", str(math.ceil(users / 3)), "-t", f"{seconds}s",
             "--csv", str(prefix), "--only-summary", "--loglevel", "WARNING"],
            cwd=ROOT, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        with sqlite3.connect(path) as conn:
            bookings = conn.execute("SELECT COUNT(*) FROM BOOKING").fetchone()[0]
            doubled = conn.execute("SELECT COUNT(*) FROM (SELECT Seat_ID FROM TICKET "
                                   "GROUP BY Seat_ID HAVING COUNT(*) > 1)").fetchone()[0]
        conn.close()
    print(f"{users:>2} users, run {number}: {bookings} bookings, {doubled} seats sold twice", flush=True)
    with open(RESULTS / "bookings.csv", "a", encoding="utf-8") as log:
        log.write(f"{users},{number},{bookings},{doubled}\n")


if __name__ == "__main__":
    RESULTS.mkdir(parents=True, exist_ok=True)
    if len(sys.argv) > 1:
        one_run(*map(int, sys.argv[1:4]))
    else:
        (RESULTS / "bookings.csv").write_text("users,run,bookings,seats_sold_twice\n", encoding="utf-8")
        for users in (1, 10, 30):
            for number in (1, 2, 3):
                one_run(users, number, 60)
