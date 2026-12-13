"""Shared steps for the tests. Routes and form fields are kept here."""
from flask import message_flashed

import database
from app import app as flask_app
from tests import seed

CARD = {"card_name": "Test User", "card_number": "4111111111111111", "csv": "123", "pin": "1234"}


def rows(sql, *params):
    conn = database.get_db_connection()
    result = [dict(r) for r in conn.execute(sql, params).fetchall()]
    conn.close()
    return result


def value(sql, *params):
    result = rows(sql, *params)
    return next(iter(result[0].values())) if result else None


def execute(sql, *params):
    conn = database.get_db_connection()
    cursor = conn.execute(sql, params)
    conn.commit()
    conn.close()
    return cursor.lastrowid


def count(table):
    return value(f"SELECT COUNT(*) FROM {table}")


def snapshot():
    """Everything a booking or refund can change."""
    return {
        "bookings": rows("SELECT Booking_ID, Booking_Status, Payment_Status FROM BOOKING"),
        "tickets": rows("SELECT Ticket_ID, Status FROM TICKET"),
        "seats": rows("SELECT Seat_ID, Status FROM SEAT"),
        "sold": rows("SELECT Type_ID, Quantity_Sold FROM SEAT_TYPE"),
    }


def make_event(days, status="Upcoming", name="Extra Event", category=1, seats=2,
               description="Test event"):
    event = execute(
        "INSERT INTO EVENT (Event_Name, Description, Event_Date, Start_Time, End_Time, "
        "Venue_Type, Location_Address, Status, Organizer_ID, Category_ID) "
        "VALUES (?, ?, ?, '10:00', '16:00', 'Physical', 'Test Hall', ?, ?, ?)",
        name, description, seed.day(days), status, seed.ORGANIZER, category)
    if seats:
        kind = execute("INSERT INTO SEAT_TYPE (Event_ID, Type_Name, Price, Quantity_Available) "
                       "VALUES (?, 'General', 50.0, ?)", event, seats)
        for n in range(1, seats + 1):
            execute("INSERT INTO SEAT (Event_ID, Seat_Number, Type_ID) VALUES (?, ?, ?)",
                    event, f"G{n}", kind)
    return event


def seat_ids(event, kind=None):
    sql = "SELECT Seat_ID FROM SEAT WHERE Event_ID = ?"
    params = [event]
    if kind:
        sql, params = sql + " AND Type_ID = ?", params + [kind]
    return [r["Seat_ID"] for r in rows(sql + " ORDER BY Seat_ID", *params)]


def make_booking(user=seed.STUDENT, days=30, payment="Successful"):
    """A confirmed booking of one seat. Returns (booking id, event id, ticket code)."""
    event = make_event(days, name=f"Booked Event {days}")
    seat = seat_ids(event)[0]
    booking = database.create_booking_with_details(user, event, {}, seat_ids=[seat])
    execute("UPDATE BOOKING SET Payment_Status = ? WHERE Booking_ID = ?", payment, booking)
    code = value("SELECT Ticket_Code FROM TICKET WHERE Booking_ID = ?", booking)
    return booking, event, code


def login(client, user, password=seed.PASSWORD):
    email = seed.EMAILS[user] if isinstance(user, int) else user
    client.post("/logout")
    client.get("/logout")
    return client.post("/login", data={"email": email, "password": password})


def logged_in(client):
    with client.session_transaction() as session:
        return "user_id" in session


# Pages that re-render straight away consume their own messages, so record them as they are sent.
_messages = []


def _record(sender, message, category, **extra):
    _messages.append(message)


message_flashed.connect(_record, flask_app)


def flashes():
    return list(_messages)


def clear_flashes():
    _messages.clear()


def register(client, email="new.user@test.local", password="Passw0rd!", first="New",
             last="User", role="1"):
    clear_flashes()
    return client.post("/register", data={"first_name": first, "last_name": last,
                                          "email": email, "password": password, "role": role})


def accounts(email):
    return value("SELECT COUNT(*) FROM USER WHERE lower(Email) = lower(?)", email)


def add_to_cart(client, event=seed.EVENT_FAR, quantities=None, seats=None, promo=None):
    data = {f"quantity_{kind}": str(q) for kind, q in (quantities or {}).items()}
    if seats:
        data["seat_ids[]"] = [str(s) for s in seats]
    if promo:
        data["promo_code"] = promo
    return client.post(f"/cart/add_event/{event}", data=data)


def pay_at_event(client):
    return client.post("/payment/at_event")


def pay_online(client, **changes):
    data = {**CARD, **changes}
    return client.post("/payment/process_online",
                       data={k: v for k, v in data.items() if v is not None})


def request_refund(client, booking):
    return client.post(f"/request_refund/{booking}", data={"reason": "Cannot attend"})


def decide(client, request, status):
    return client.get(f"/admin/refund/process/{request}/{status}")


def check_ticket(client, code):
    """Returns (page text plus messages, status code)."""
    clear_flashes()
    response = client.post("/verify_ticket", data={"ticket_code": code})
    return response.get_data(as_text=True) + " ".join(flashes()), response.status_code
