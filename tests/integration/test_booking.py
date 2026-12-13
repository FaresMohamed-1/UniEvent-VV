import pytest

from tests import seed
from tests.helpers import (add_to_cart, count, execute, login, make_event, pay_at_event,
                           rows, seat_ids, snapshot, value)

GENERAL = seed.GENERAL_FAR  # 5 seats at 50


def try_booking(client, event=seed.EVENT_FAR, quantities=None, seats=None):
    """Put a selection in the cart and check out. Returns (bookings added, worst status)."""
    before = count("BOOKING")
    added = add_to_cart(client, event, quantities, seats)
    paid = pay_at_event(client)
    return count("BOOKING") - before, max(added.status_code, paid.status_code)


@pytest.mark.parametrize("quantity, accepted", [
    pytest.param(0, False, marks=pytest.mark.case("TC-BK-01")),
    pytest.param(1, True, marks=pytest.mark.case("TC-BK-02")),
    pytest.param(5, True, marks=pytest.mark.case("TC-BK-03")),
    pytest.param(6, False, marks=pytest.mark.case("TC-BK-04")),
    pytest.param(-1, False, marks=pytest.mark.case("TC-BK-05")),
    pytest.param("two", False, marks=pytest.mark.case("TC-BK-06")),
])
def test_quantity(client, quantity, accepted):
    login(client, seed.STUDENT)
    added, status = try_booking(client, quantities={GENERAL: quantity})
    assert status < 500, "The application crashed"
    assert added == int(accepted), f"{added} booking(s) created"


@pytest.mark.parametrize("user", [None, seed.ORGANIZER, seed.ADMIN])
@pytest.mark.case("TC-BK-09")
def test_only_students_book(client, user):
    if user:
        login(client, user)
    added, _ = try_booking(client, quantities={GENERAL: 1})
    assert added == 0, f"User {user} made a booking"


@pytest.mark.parametrize("days, status", [
    pytest.param(-5, "Completed", marks=pytest.mark.case("TC-BK-10")),
    pytest.param(30, "Pending", marks=pytest.mark.case("TC-BK-11")),
    pytest.param(30, "Cancelled", marks=pytest.mark.case("TC-BK-12")),
])
def test_event_must_be_open(client, days, status):
    event = make_event(days, status=status)
    login(client, seed.STUDENT)
    added, _ = try_booking(client, event, seats=seat_ids(event)[:1])
    assert added == 0, f"Booked a {status} event ({days} days from today)"


@pytest.mark.case("TC-BK-13")
def test_event_today_can_be_booked(client):
    event = make_event(0)
    login(client, seed.STUDENT)
    added, _ = try_booking(client, event, seats=seat_ids(event)[:1])
    assert added == 1, "Booking refused"


@pytest.mark.case("TC-BK-14")
def test_booked_seat_cannot_be_booked_again(client):
    seat = seat_ids(seed.EVENT_FAR)[0]
    login(client, seed.STUDENT)
    try_booking(client, seats=[seat])
    login(client, seed.STUDENT_2)
    added, _ = try_booking(client, seats=[seat])
    tickets = value("SELECT COUNT(*) FROM TICKET WHERE Seat_ID = ?", seat)
    assert added == 0, f"{tickets} tickets now exist for one seat"


@pytest.mark.case("TC-BK-15")
def test_seat_from_another_event(client):
    other = seat_ids(seed.EVENT_TOMORROW)[0]
    login(client, seed.STUDENT)
    added, _ = try_booking(client, seats=[other])
    assert added == 0, "Booked a seat that belongs to another event"


@pytest.mark.case("TC-BK-16")
def test_same_seat_twice_in_one_request(client):
    seat = seat_ids(seed.EVENT_FAR)[0]
    login(client, seed.STUDENT)
    added, _ = try_booking(client, seats=[seat, seat])
    tickets = value("SELECT COUNT(*) FROM TICKET WHERE Seat_ID = ?", seat)
    assert added == 0, f"Accepted; {tickets} tickets for one seat"


@pytest.mark.case("TC-BK-18")
def test_refused_booking_changes_nothing(client):
    login(client, seed.STUDENT)
    before = snapshot()
    try_booking(client, quantities={GENERAL: 6})
    assert snapshot() == before, "Data changed"


@pytest.mark.case("TC-BK-19")
def test_one_booking_and_a_ticket_per_seat(client):
    login(client, seed.STUDENT)
    added, _ = try_booking(client, quantities={GENERAL: 2})
    assert (added, count("TICKET")) == (1, 2), f"{added} booking(s), {count('TICKET')} ticket(s)"


@pytest.mark.case("TC-BK-20")
def test_ticket_codes_are_unique(client):
    login(client, seed.STUDENT)
    for _ in range(4):
        try_booking(client, quantities={GENERAL: 1})
    codes = [r["Ticket_Code"] for r in rows("SELECT Ticket_Code FROM TICKET")]
    assert len(codes) == 4 and len(set(codes)) == 4, f"Codes: {codes}"


@pytest.mark.case("TC-BK-21")
def test_seats_and_sold_count_follow_the_booking(client):
    login(client, seed.STUDENT)
    try_booking(client, quantities={GENERAL: 2})
    taken = value("SELECT COUNT(*) FROM SEAT WHERE Type_ID = ? AND Status = 'Booked'", GENERAL)
    sold = value("SELECT Quantity_Sold FROM SEAT_TYPE WHERE Type_ID = ?", GENERAL)
    assert (taken, sold) == (2, 2), f"{taken} seats booked, sold count {sold}"


@pytest.mark.case("TC-BK-23")
def test_double_submission(client):
    login(client, seed.STUDENT)
    add_to_cart(client, quantities={GENERAL: 1})
    with client.session_transaction() as session:
        cart = session["cart"]
    pay_at_event(client)
    # The second click is sent before the first answer arrives, so it still carries the cart.
    with client.session_transaction() as session:
        session["cart"] = cart
    pay_at_event(client)
    assert count("BOOKING") == 1, f"{count('BOOKING')} bookings created"
