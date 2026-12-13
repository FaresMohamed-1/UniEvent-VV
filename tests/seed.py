"""Build a small, predictable UniEvent database for testing.

Reset a database by hand with:  python -m tests.seed path/to/test.db
"""
import os
import sys
from datetime import date, timedelta

from werkzeug.security import generate_password_hash

import database

PASSWORD = "Passw0rd!"
PASSWORD_HASH = generate_password_hash(PASSWORD)

ADMIN, ORGANIZER, STUDENT, STUDENT_2, ORGANIZER_2 = 1, 2, 3, 4, 5
EMAILS = {
    ADMIN: "admin@test.local",
    ORGANIZER: "organizer@test.local",
    STUDENT: "student@test.local",
    STUDENT_2: "student2@test.local",
    ORGANIZER_2: "organizer2@test.local",
}
EVENT_FAR, EVENT_TOMORROW, EVENT_PAST = 1, 2, 3
VIP_FAR, GENERAL_FAR, GENERAL_TOMORROW = 1, 2, 3


def day(offset):
    return (date.today() + timedelta(days=offset)).isoformat()


def build_database(path):
    """Replace the database at `path` with the known test data."""
    path = os.path.abspath(path)
    if path == os.path.abspath(os.path.join(database.BASE_DIR, "unievent.db")):
        raise ValueError("Refusing to overwrite the real unievent.db")
    if os.path.exists(path):
        os.remove(path)

    previous, database.DB_NAME = database.DB_NAME, path
    try:
        conn = database.get_db_connection()
        with open(database.SCHEMA_FILE) as schema:
            conn.executescript(schema.read())
        conn.close()
        # schema.sql lacks some columns; init_db() on an existing file adds them.
        database.init_db()

        conn = database.get_db_connection()
        _insert(conn)
        conn.commit()
        conn.close()
    finally:
        database.DB_NAME = previous


def _insert(conn):
    conn.executemany("INSERT INTO ROLE (Role_ID, Role_Name) VALUES (?, ?)",
                     [(1, "Student"), (2, "Organizer"), (3, "Admin")])
    conn.executemany("INSERT INTO CATEGORY (Category_ID, Category_Name) VALUES (?, ?)",
                     [(1, "Technology"), (2, "Music")])
    conn.executemany(
        "INSERT INTO USER (User_ID, Role_ID, Email, Password, First_Name, Last_Name) "
        "VALUES (?, ?, ?, ?, ?, ?)",
        [(user_id, role, EMAILS[user_id], PASSWORD_HASH, first, "Tester")
         for user_id, role, first in [(ADMIN, 3, "Ada"), (ORGANIZER, 2, "Omar"),
                                      (STUDENT, 1, "Sara"), (STUDENT_2, 1, "Sami"),
                                      (ORGANIZER_2, 2, "Nada")]])
    conn.executemany(
        "INSERT INTO EVENT (Event_ID, Event_Name, Description, Event_Date, Start_Time, "
        "End_Time, Venue_Type, Location_Address, Status, Organizer_ID, Category_ID) "
        "VALUES (?, ?, 'Test event', ?, '10:00', '16:00', 'Physical', 'Test Hall', ?, ?, ?)",
        [(EVENT_FAR, "Future Tech Summit", day(30), "Upcoming", ORGANIZER, 1),
         (EVENT_TOMORROW, "Tomorrow Workshop", day(1), "Upcoming", ORGANIZER, 1),
         (EVENT_PAST, "Past Concert", day(-30), "Completed", ORGANIZER, 2)])

    seat_types = [(VIP_FAR, EVENT_FAR, "VIP", 150.0, 2),
                  (GENERAL_FAR, EVENT_FAR, "General", 50.0, 5),
                  (GENERAL_TOMORROW, EVENT_TOMORROW, "General", 50.0, 2)]
    conn.executemany(
        "INSERT INTO SEAT_TYPE (Type_ID, Event_ID, Type_Name, Price, Quantity_Available) "
        "VALUES (?, ?, ?, ?, ?)", seat_types)
    for type_id, event_id, name, _price, count in seat_types:
        conn.executemany(
            "INSERT INTO SEAT (Event_ID, Seat_Number, Type_ID) VALUES (?, ?, ?)",
            [(event_id, f"{name[0]}{n}", type_id) for n in range(1, count + 1)])

    conn.executemany(
        "INSERT INTO PROMO_CODE (Code, Discount_Percent, Valid_Until) VALUES (?, ?, ?)",
        [("SAVE10", 10.0, day(30)), ("TODAY15", 15.0, day(0)), ("OLD20", 20.0, day(-30))])


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit("usage: python -m tests.seed path/to/test.db")
    build_database(sys.argv[1])
    print(f"Test database written to {os.path.abspath(sys.argv[1])}")
