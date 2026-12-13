import re

import pytest

from tests import seed
from tests.helpers import (add_to_cart, count, execute, login, pay_at_event, pay_online, rows,
                           seat_ids, value)

GENERAL, VIP = seed.GENERAL_FAR, seed.VIP_FAR


def cart_total(client):
    page = client.get("/cart").get_data(as_text=True)
    return float(re.search(r"<span>Total</span>\s*<span>\$([\d.]+)</span>", page).group(1))


@pytest.fixture
def student(client):
    login(client, seed.STUDENT)
    return client


@pytest.mark.case("TC-CT-02")
def test_cart_total(student):
    add_to_cart(student, quantities={VIP: 1, GENERAL: 2})
    assert cart_total(student) == 250, f"Total {cart_total(student)}"


@pytest.mark.case("TC-PR-08")
def test_expired_code_from_event_page(student):
    add_to_cart(student, quantities={GENERAL: 1}, promo="OLD20")
    pay_at_event(student)
    charged = value("SELECT Total_Amount FROM BOOKING")
    assert charged == 50, f"Charged {charged} instead of 50"


@pytest.mark.case("TC-PR-09")
def test_two_codes_give_one_discount(student):
    execute("INSERT INTO PROMO_CODE (Code, Discount_Percent, Valid_Until) VALUES ('HALF50', 50, ?)",
            seed.day(30))
    add_to_cart(student, quantities={GENERAL: 1}, promo="SAVE10")
    student.post("/cart/apply_promo", data={"promo_code": "HALF50"})
    shown = cart_total(student)
    pay_at_event(student)
    charged = value("SELECT Total_Amount FROM BOOKING")
    assert shown == charged, f"Cart showed {shown:g}, booking charged {charged:g}"
    assert charged in (45, 25), f"Charged {charged:g}"


def one_seat(client):
    add_to_cart(client, quantities={GENERAL: 1})


def status():
    return rows("SELECT Booking_Status, Payment_Status FROM BOOKING")


@pytest.mark.case("TC-PY-01")
def test_pay_at_event(student):
    one_seat(student)
    pay_at_event(student)
    assert status() == [{"Booking_Status": "Confirmed", "Payment_Status": "Pending"}], status()


@pytest.mark.case("TC-PY-02")
def test_pay_online(student):
    one_seat(student)
    pay_online(student)
    assert [s["Payment_Status"] for s in status()] == ["Successful"], status()


@pytest.mark.parametrize("change, accepted", [
    pytest.param({"card_number": "4" * 15}, False, marks=pytest.mark.case("TC-PY-03")),
    pytest.param({"card_number": "4" * 16}, True, marks=pytest.mark.case("TC-PY-04")),
    pytest.param({"card_number": "4" * 17}, False, marks=pytest.mark.case("TC-PY-05")),
    pytest.param({"csv": "12"}, False, marks=pytest.mark.case("TC-PY-06")),
    pytest.param({"csv": "1234"}, False, marks=pytest.mark.case("TC-PY-07")),
    pytest.param({"pin": "123"}, False, marks=pytest.mark.case("TC-PY-08")),
    pytest.param({"pin": "12345"}, False, marks=pytest.mark.case("TC-PY-09")),
    pytest.param({"card_name": None}, False, marks=pytest.mark.case("TC-PY-10")),
])
def test_payment_fields(student, change, accepted):
    one_seat(student)
    response = pay_online(student, **change)
    booked = count("BOOKING")
    crashed = "; the application crashed" if response.status_code >= 500 else ""
    assert booked == int(accepted), f"{booked} booking(s) saved{crashed}"
    assert response.status_code < 500, "The application crashed"


@pytest.mark.case("TC-PY-11")
def test_card_secrets_are_not_stored(student):
    one_seat(student)
    pay_online(student)
    saved = rows("SELECT Card_Number, CSV, Pin_Code FROM ONLINE_PAYMENT_LOG")
    leaked = [s for s in saved
              if len(s["Card_Number"] or "") > 4 or s["CSV"] or s["Pin_Code"]]
    assert not leaked, "Full card number, security code and PIN are stored"
