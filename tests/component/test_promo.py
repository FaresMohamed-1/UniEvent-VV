import pytest

import database
from tests import seed
from tests.helpers import execute


def total_with(code, amount):
    return database.apply_promo_to_total(amount, database.validate_promo_code(code))


@pytest.mark.parametrize("code, amount, expected", [
    pytest.param("SAVE10", 250, 225, marks=pytest.mark.case("TC-PR-01")),
    pytest.param("OLD20", 250, 250, marks=pytest.mark.case("TC-PR-02")),
    pytest.param("NOPE", 250, 250, marks=pytest.mark.case("TC-PR-03")),
    pytest.param("", 250, 250, marks=pytest.mark.case("TC-PR-04")),
    pytest.param("TODAY15", 100, 85, marks=pytest.mark.case("TC-PR-06")),
])
def test_promo_total(code, amount, expected):
    total = total_with(code, amount)
    assert total == pytest.approx(expected), f"Total was {total:g}"


@pytest.mark.parametrize("percent, days, expected", [
    pytest.param(10, -1, 100, marks=pytest.mark.case("TC-PR-05")),
    pytest.param(10, 1, 90, marks=pytest.mark.case("TC-PR-07")),
    pytest.param(100, 30, 0, marks=pytest.mark.case("TC-PR-10")),
])
def test_promo_dates_and_limits(percent, days, expected):
    execute("INSERT INTO PROMO_CODE (Code, Discount_Percent, Valid_Until) VALUES ('X', ?, ?)",
            percent, seed.day(days))
    total = total_with("X", 100)
    assert total == pytest.approx(expected), f"Total was {total:g}"
