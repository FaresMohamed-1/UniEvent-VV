import pytest

import database
from tests import seed
from tests.helpers import count, execute, make_booking


def request(booking, user=seed.STUDENT):
    accepted, message = database.create_refund_request(booking, user, "Cannot attend")
    return accepted, message


@pytest.mark.parametrize("days, expected", [
    pytest.param(2, False, marks=pytest.mark.case("TC-RF-01")),
    pytest.param(3, True, marks=pytest.mark.case("TC-RF-02")),
    pytest.param(4, True, marks=pytest.mark.case("TC-RF-03")),
])
def test_days_before_event(days, expected):
    booking, _, _ = make_booking(days=days)
    accepted, message = request(booking)
    assert accepted is expected, f"{'Accepted' if accepted else 'Refused'}: {message}"


@pytest.mark.case("TC-DT-01")
def test_not_the_owner():
    booking, _, _ = make_booking()
    accepted, message = request(booking, user=seed.STUDENT_2)
    assert not accepted and count("REFUND_REQUEST") == 0, f"Accepted: {message}"


@pytest.mark.case("TC-DT-02")
def test_cancelled_booking():
    booking, _, _ = make_booking()
    execute("UPDATE BOOKING SET Booking_Status = 'Cancelled' WHERE Booking_ID = ?", booking)
    accepted, message = request(booking)
    assert not accepted and count("REFUND_REQUEST") == 0, f"Accepted: {message}"


@pytest.mark.case("TC-DT-03")
def test_too_close_to_the_event():
    booking, _, _ = make_booking(days=1)
    accepted, message = request(booking)
    assert not accepted and count("REFUND_REQUEST") == 0, f"Accepted: {message}"


@pytest.mark.case("TC-DT-04")
def test_request_already_pending():
    booking, _, _ = make_booking()
    assert request(booking)[0]
    accepted, message = request(booking)
    assert not accepted and count("REFUND_REQUEST") == 1, (
        f"{count('REFUND_REQUEST')} pending requests for one booking")


@pytest.mark.case("TC-DT-05")
def test_all_conditions_met():
    booking, _, _ = make_booking()
    accepted, message = request(booking)
    assert accepted and count("REFUND_REQUEST") == 1, f"Refused: {message}"
