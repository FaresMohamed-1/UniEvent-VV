"""Tests added after the first coverage measurement, to reach untested branches."""
import pytest

import database
from tests import seed
from tests.helpers import count, execute, make_booking, rows, seat_ids, snapshot, value


def book(seat_types=None, event=seed.EVENT_FAR, **options):
    return database.create_booking_with_details(seed.STUDENT, event, seat_types or {}, **options)


def total(booking):
    return value("SELECT Total_Amount FROM BOOKING WHERE Booking_ID = ?", booking)


@pytest.mark.case("TC-WB-01")
def test_chosen_seats_with_a_promo_code():
    seats = [seat_ids(seed.EVENT_FAR, seed.VIP_FAR)[0], seat_ids(seed.EVENT_FAR, seed.GENERAL_FAR)[0]]
    booking = book(seat_ids=seats, promo_code="SAVE10")
    taken = value("SELECT COUNT(*) FROM SEAT WHERE Status = 'Booked'")
    assert (total(booking), count("TICKET"), taken) == (180, 2, 2), (
        f"Total {total(booking)}, {count('TICKET')} tickets, {taken} seats booked")


@pytest.mark.case("TC-WB-02")
def test_unknown_promo_code_gives_no_discount():
    booking = book({seed.GENERAL_FAR: 1}, promo_code="NOPE")
    assert total(booking) == 50, f"Total {total(booking)}"


@pytest.mark.parametrize("selection", [
    pytest.param({"seat_ids": [9999]}, marks=pytest.mark.case("TC-WB-03")),
    pytest.param({"seat_types": {9999: 1}}, marks=pytest.mark.case("TC-WB-04")),
    pytest.param({"seat_types": {seed.GENERAL_FAR: 6}}, marks=pytest.mark.case("TC-WB-05")),
])
def test_impossible_selection_saves_nothing(selection):
    before = snapshot()
    booking = book(selection.get("seat_types"), seat_ids=selection.get("seat_ids"))
    assert booking is None and snapshot() == before, f"Booking {booking} was saved"


@pytest.mark.case("TC-WB-06")
def test_empty_selection_is_refused():
    booking = book()
    assert booking is None, f"Booking created with total {total(booking)} and no seat"


@pytest.mark.case("TC-WB-07")
def test_transport_choice_is_recorded():
    bus = execute("INSERT INTO TRANSPORT (Event_ID, Driver_Name, Vehicle_Number, Capacity, "
                  "Route_Info) VALUES (?, 'Driver', 'BUS-1', 50, 'Campus')", seed.EVENT_FAR)
    booking = book({seed.GENERAL_FAR: 1}, transport_id=bus)
    linked = rows("SELECT Booking_ID, Transport_ID FROM TRANSPORT_BOOKING")
    assert linked == [{"Booking_ID": booking, "Transport_ID": bus}], f"Recorded {linked}"


@pytest.mark.case("TC-WB-08")
def test_refund_with_unreadable_event_date_is_refused():
    booking, event, _ = make_booking()
    execute("UPDATE EVENT SET Event_Date = 'soon' WHERE Event_ID = ?", event)
    accepted, message = database.create_refund_request(booking, seed.STUDENT, "Cannot attend")
    assert not accepted and count("REFUND_REQUEST") == 0, f"Accepted: {message}"
