"""Serve the application for load testing from a newly built database.

    python perf/server.py <database path>
"""
import os
import sqlite3
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from werkzeug.serving import WSGIRequestHandler, make_server  # noqa: E402

import database  # noqa: E402
from app import app  # noqa: E402
from tests import seed  # noqa: E402

PORT = 5055
STUDENTS = 30
EVENT = 100          # the event that gets booked
SEAT_TYPE = 100
SEATS = 3000


def build(path):
    seed.build_database(path)  # refuses to overwrite the real database
    with sqlite3.connect(path) as conn:
        conn.executemany(
            "INSERT INTO USER (User_ID, Role_ID, Email, Password, First_Name, Last_Name) "
            "VALUES (?, 1, ?, ?, 'Load', 'User')",
            [(1000 + n, f"load{n:02d}@test.local", seed.PASSWORD_HASH) for n in range(STUDENTS)])
        events = [(EVENT, "Load Test Event")] + [(EVENT + n, f"Campus Event {n}") for n in range(1, 30)]
        conn.executemany(
            "INSERT INTO EVENT (Event_ID, Organizer_ID, Category_ID, Event_Name, Description, "
            "Event_Date, Start_Time, End_Time, Venue_Type, Location_Address, Status) "
            "VALUES (?, ?, 1, ?, 'Load testing data', ?, '10:00', '12:00', 'Online', 'Online', 'Upcoming')",
            [(i, seed.ORGANIZER, name, seed.day(20)) for i, name in events])
        conn.execute("INSERT INTO SEAT_TYPE (Type_ID, Event_ID, Type_Name, Price, Quantity_Available) "
                     "VALUES (?, ?, 'General', 50, ?)", (SEAT_TYPE, EVENT, SEATS))
        conn.executemany("INSERT INTO SEAT (Event_ID, Seat_Number, Type_ID) VALUES (?, ?, ?)",
                         [(EVENT, f"L{n:04d}", SEAT_TYPE) for n in range(SEATS)])


class Quiet(WSGIRequestHandler):
    def log(self, *args):
        pass


if __name__ == "__main__":
    build(sys.argv[1])
    database.DB_NAME = sys.argv[1]
    app.debug = False
    make_server("127.0.0.1", PORT, app, threaded=True, request_handler=Quiet).serve_forever()
