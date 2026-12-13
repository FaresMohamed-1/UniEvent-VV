"""Component tests written first, during TDD of ticket check-in."""
import pytest

import database
from tests import seed
from tests.helpers import execute, make_booking, value


@pytest.fixture
def code():
    return make_booking()[2]


def status(code):
    return value("SELECT Status FROM TICKET WHERE Ticket_Code = ?", code)


@pytest.mark.case("TC-CI-01")
def test_valid_ticket_is_accepted_and_marked_used(code):
    assert database.check_in_ticket(code, seed.ORGANIZER) == "accepted"
    assert status(code) == "Used"


def mark(code, new_status):
    execute("UPDATE TICKET SET Status = ? WHERE Ticket_Code = ?", new_status, code)


@pytest.mark.parametrize("before, outcome", [
    pytest.param("Used", "used", marks=pytest.mark.case("TC-CI-02")),
    pytest.param("Cancelled", "cancelled", marks=pytest.mark.case("TC-CI-03")),
])
def test_ticket_that_is_not_valid_is_refused(code, before, outcome):
    mark(code, before)
    assert database.check_in_ticket(code, seed.ORGANIZER) == outcome
    assert status(code) == before


@pytest.mark.case("TC-CI-04")
def test_unknown_code_is_invalid(code):
    assert database.check_in_ticket("NOSUCHCODE", seed.ORGANIZER) == "invalid"
    assert status(code) == "Valid"


@pytest.mark.case("TC-CI-05")
def test_another_organizer_cannot_check_in(code):
    assert database.check_in_ticket(code, seed.ORGANIZER_2) == "denied"
    assert status(code) == "Valid"
