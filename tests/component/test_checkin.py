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
