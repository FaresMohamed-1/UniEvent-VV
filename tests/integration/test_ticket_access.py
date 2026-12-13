import pytest

from tests import seed
from tests.helpers import login, make_booking


def pages(client, booking):
    return [client.get(f"/tickets/booking/{booking}"), client.get(f"/invoice/{booking}")]


@pytest.mark.case("TC-TK-02")
def test_other_student_is_refused(client):
    booking, _, code = make_booking()
    login(client, seed.STUDENT_2)
    shown = [r.request.path for r in pages(client, booking) if code in r.get_data(as_text=True)]
    assert not shown, f"Another student can see the ticket code on {shown}"


@pytest.mark.case("TC-TK-03")
def test_visitor_is_sent_to_login(client):
    booking, _, _ = make_booking()
    answers = [(r.status_code, r.headers.get("Location", "")) for r in pages(client, booking)]
    assert all(s == 302 and "/login" in to for s, to in answers), answers
