"""Business journeys for the main users."""
import pytest

from tests import seed
from tests.helpers import (add_to_cart, decide, login, pay_at_event, request_refund, rows,
                           seat_ids, value)


def book_one_seat(client):
    login(client, seed.STUDENT)
    seat = seat_ids(seed.EVENT_FAR)[0]
    add_to_cart(client, seats=[seat])
    pay_at_event(client)
    return value("SELECT Booking_ID FROM BOOKING"), seat


@pytest.mark.case("AT-06")
def test_student_books_a_physical_event_and_gets_a_ticket(client):
    booking, seat = book_one_seat(client)
    tickets = rows("SELECT Ticket_Code, Seat_ID FROM TICKET WHERE Booking_ID = ?", booking)
    page = client.get(f"/tickets/booking/{booking}").get_data(as_text=True)
    assert [t["Seat_ID"] for t in tickets] == [seat], f"Tickets: {tickets}"
    code = tickets[0]["Ticket_Code"]
    assert code in page and 'alt="QR Code"' in page, "Ticket or QR code not shown"


@pytest.mark.case("AT-07")
def test_admin_processes_a_students_refund(client):
    booking, seat = book_one_seat(client)
    request_refund(client, booking)
    login(client, seed.ADMIN)
    decide(client, value("SELECT Request_ID FROM REFUND_REQUEST"), "Approved")
    observed = (value("SELECT Booking_Status FROM BOOKING WHERE Booking_ID = ?", booking),
                value("SELECT Status FROM SEAT WHERE Seat_ID = ?", seat))
    assert observed == ("Cancelled", "Available"), (
        f"Booking {observed[0]}, seat {observed[1]} after approval")
