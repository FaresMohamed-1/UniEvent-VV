import pytest

import database
from tests import seed
from tests.helpers import snapshot


@pytest.mark.case("TC-BK-22")
def test_failure_after_booking_row_saves_nothing(monkeypatch):
    before = snapshot()

    def fail(*args, **kwargs):
        raise RuntimeError("forced failure while creating the ticket")

    monkeypatch.setattr(database.random, "choices", fail)
    result = database.create_booking_with_details(
        seed.STUDENT, seed.EVENT_FAR, {seed.GENERAL_FAR: 1})

    assert result is None, f"Returned booking {result}"
    assert snapshot() == before, "Part of the booking was saved"


@pytest.mark.case("TC-PY-12")
def test_payment_record_that_cannot_be_saved_leaves_no_booking():
    before = snapshot()
    card = {"card_number": "4111111111111111", "card_name": None}
    booking = database.create_booking_with_details(
        seed.STUDENT, seed.EVENT_FAR, {seed.GENERAL_FAR: 1}, card=card)
    assert booking is None and snapshot() == before, "A booking was saved without its payment"
