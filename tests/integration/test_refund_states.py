import pytest

from tests import seed
from tests.helpers import (decide, login, make_booking, request_refund, rows, snapshot, value,
                           count)


def submit(client, booking):
    login(client, seed.STUDENT)
    request_refund(client, booking)


def admin_decides(client, request, status):
    login(client, seed.ADMIN)
    decide(client, request, status)


def request_status(request=1):
    return value("SELECT Status FROM REFUND_REQUEST WHERE Request_ID = ?", request)


def in_state(client, state, payment="Successful"):
    booking, event, _ = make_booking(payment=payment)
    if state != "none":
        submit(client, booking)
    if state in ("Approved", "Rejected"):
        admin_decides(client, 1, state)
    return booking, event


@pytest.mark.case("TC-ST-01")
def test_submit(client):
    in_state(client, "Pending")
    assert request_status() == "Pending", request_status()


@pytest.mark.case("TC-ST-02")
def test_approve(client):
    booking, event = in_state(client, "Pending")
    admin_decides(client, 1, "Approved")
    observed = {
        "request": request_status(),
        "booking": value("SELECT Booking_Status FROM BOOKING WHERE Booking_ID = ?", booking),
        "payment": value("SELECT Payment_Status FROM BOOKING WHERE Booking_ID = ?", booking),
        "ticket": value("SELECT Status FROM TICKET WHERE Booking_ID = ?", booking),
        "booked seats": value("SELECT COUNT(*) FROM SEAT WHERE Event_ID = ? AND Status = 'Booked'",
                              event),
        "sold": value("SELECT SUM(Quantity_Sold) FROM SEAT_TYPE WHERE Event_ID = ?", event),
    }
    assert observed == {"request": "Approved", "booking": "Cancelled", "payment": "Refunded",
                        "ticket": "Cancelled", "booked seats": 0, "sold": 0}, observed


@pytest.mark.case("TC-ST-03")
def test_reject(client):
    in_state(client, "Pending")
    before = snapshot()
    admin_decides(client, 1, "Rejected")
    assert request_status() == "Rejected" and snapshot() == before, request_status()


@pytest.mark.case("TC-ST-04")
def test_submit_again_after_rejection(client):
    booking, _ = in_state(client, "Rejected")
    submit(client, booking)
    statuses = [r["Status"] for r in rows("SELECT Status FROM REFUND_REQUEST ORDER BY Request_ID")]
    assert statuses == ["Rejected", "Pending"], statuses


@pytest.mark.parametrize("decision", [
    pytest.param("Approved", marks=pytest.mark.case("TC-ST-05")),
    pytest.param("Rejected", marks=pytest.mark.case("TC-ST-06")),
])
def test_decide_without_a_request(client, decision):
    in_state(client, "none")
    before = snapshot()
    admin_decides(client, 999, decision)
    assert snapshot() == before and count("REFUND_REQUEST") == 0, "Data changed"


@pytest.mark.parametrize("state", [
    pytest.param("Pending", marks=pytest.mark.case("TC-ST-07")),
    pytest.param("Approved", marks=pytest.mark.case("TC-ST-08")),
])
def test_submit_refused(client, state):
    booking, _ = in_state(client, state)
    submit(client, booking)
    assert count("REFUND_REQUEST") == 1, f"{count('REFUND_REQUEST')} requests exist"


@pytest.mark.parametrize("state, decision", [
    pytest.param("Approved", "Approved", marks=pytest.mark.case("TC-ST-09")),
    pytest.param("Approved", "Rejected", marks=pytest.mark.case("TC-ST-10")),
    pytest.param("Rejected", "Approved", marks=pytest.mark.case("TC-ST-11")),
    pytest.param("Rejected", "Rejected", marks=pytest.mark.case("TC-ST-12")),
])
def test_decided_request_is_final(client, state, decision):
    in_state(client, state)
    before = (request_status(), snapshot())
    admin_decides(client, 1, decision)
    assert (request_status(), snapshot()) == before, (
        f"{state} request after '{decision}': now {request_status()}")


@pytest.mark.case("TC-RF-04")
def test_unpaid_booking_is_not_marked_refunded(client):
    booking, _ = in_state(client, "Pending", payment="Pending")
    admin_decides(client, 1, "Approved")
    payment = value("SELECT Payment_Status FROM BOOKING WHERE Booking_ID = ?", booking)
    assert payment == "Pending", f"Unpaid booking marked {payment}"


@pytest.mark.case("TC-RF-05")
def test_student_cannot_approve(client):
    in_state(client, "Pending")
    decide(client, 1, "Approved")
    assert request_status() == "Pending", request_status()
