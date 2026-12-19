"""ATDD cases AT-01 to AT-05, written from docs/3-automated-tests/acceptance-ticket-checkin.md."""
import pytest

from tests import seed
from tests.helpers import check_ticket, execute, login, make_booking, value


@pytest.fixture
def code():
    return make_booking()[2]


def status(code):
    return value("SELECT Status FROM TICKET WHERE Ticket_Code = ?", code)


def check(client, code, expected_message, expected_status):
    text, _ = check_ticket(client, code)
    observed = status(code)
    assert expected_message in text and observed == expected_status, (
        f"Message '{expected_message}' {'shown' if expected_message in text else 'not shown'}; "
        f"ticket status {observed}")


@pytest.mark.case("AT-01")
def test_organizer_checks_in_a_valid_ticket(client, code):
    login(client, seed.ORGANIZER)
    check(client, code, "Ticket accepted", "Used")


@pytest.mark.case("AT-02")
def test_ticket_cannot_be_used_twice(client, code):
    login(client, seed.ORGANIZER)
    check_ticket(client, code)
    check(client, code, "Ticket already used", "Used")


@pytest.mark.case("AT-03")
def test_cancelled_ticket_is_rejected(client, code):
    execute("UPDATE TICKET SET Status = 'Cancelled' WHERE Ticket_Code = ?", code)
    login(client, seed.ORGANIZER)
    check(client, code, "Ticket cancelled", "Cancelled")


@pytest.mark.case("AT-04")
def test_unknown_code_is_rejected(client, code):
    login(client, seed.ORGANIZER)
    text, _ = check_ticket(client, "NOSUCHCODE")
    assert "Invalid Ticket" in text.title() and status(code) == "Valid", "Unknown code not rejected"


@pytest.mark.case("AT-05")
def test_only_the_events_organizer_can_check(client, code):
    wrong = []
    for user in [seed.STUDENT_2, seed.ADMIN, seed.ORGANIZER_2]:
        login(client, user)
        text, _ = check_ticket(client, code)
        if "Access denied" not in text or "Sara Tester" in text:
            wrong.append(seed.EMAILS[user].split("@")[0])
    assert not wrong, f"Not refused, holder shown to: {', '.join(wrong)}"
