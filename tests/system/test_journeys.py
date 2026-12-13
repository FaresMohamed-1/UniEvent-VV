import threading
import urllib.request
from http.cookiejar import CookieJar
from urllib.parse import urlencode

import pytest

from tests import seed
from tests.helpers import count, execute, make_booking, value


def checkout_pay_later(page):
    page.get_by_role("button", name="Proceed to Checkout").click()
    page.get_by_role("button", name="Pay Later").click()
    page.wait_for_url("**/dashboard")


@pytest.mark.case("TC-SY-01")
def test_visitor_finds_an_event(page):
    page.goto("/")
    page.fill("input[name=q]", "summit")
    page.press("input[name=q]", "Enter")
    results = page.locator("#events")
    assert results.get_by_text("Tomorrow Workshop").count() == 0, "Search did not filter"
    results.get_by_role("link", name="View Details").click()
    assert page.locator("h1", has_text="Future Tech Summit").is_visible(), "Details not shown"


@pytest.mark.case("TC-SY-02")
def test_new_visitor_registers_and_logs_in(page):
    page.goto("/register")
    page.fill("input[name=first_name]", "Nour")
    page.fill("input[name=last_name]", "Tester")
    page.fill("input[name=email]", "nour@test.local")
    page.fill("input[name=password]", "Passw0rd!")
    page.locator("form button[type=submit]").last.click()
    page.wait_for_url("**/login")
    page.fill("input[name=email]", "nour@test.local")
    page.fill("input[name=password]", "Passw0rd!")
    page.locator("form button[type=submit]").last.click()
    page.wait_for_url("**/dashboard")


@pytest.mark.case("TC-EV-09")
def test_event_details_are_shown(page):
    execute("UPDATE EVENT SET Description = 'A summit about testing' WHERE Event_ID = ?",
            seed.EVENT_FAR)
    page.goto(f"/event/{seed.EVENT_FAR}")
    text = page.inner_text("body")
    wanted = {"description": "A summit about testing", "date": seed.day(30), "time": "10:00",
              "venue type": "Physical", "location": "Test Hall"}
    missing = [name for name, shown in wanted.items() if shown.lower() not in text.lower()]
    assert not missing, f"Not shown: {', '.join(missing)}"


@pytest.mark.case("TC-BK-07")
def test_book_by_quantity(page, sign_in):
    # The quantity form appears only for online events.
    execute("UPDATE EVENT SET Venue_Type = 'Online' WHERE Event_ID = ?", seed.EVENT_FAR)
    sign_in(seed.STUDENT)
    page.goto(f"/event/{seed.EVENT_FAR}")
    page.fill(f"input[name=quantity_{seed.GENERAL_FAR}]", "2")
    page.get_by_role("button", name="Add to Cart").click()
    checkout_pay_later(page)
    assert (count("BOOKING"), count("TICKET")) == (1, 2), "Booking not made"


@pytest.mark.case("TC-BK-08")
def test_book_a_chosen_seat(page, sign_in):
    sign_in(seed.STUDENT)
    page.goto(f"/event/{seed.EVENT_FAR}")
    page.get_by_role("link", name="Select Seats").click()
    page.locator('.seat[title^="V1 "]').click()
    page.get_by_role("button", name="Confirm Selection").click()
    checkout_pay_later(page)
    number = value("SELECT S.Seat_Number FROM TICKET T JOIN SEAT S ON S.Seat_ID = T.Seat_ID")
    assert number == "V1", f"Booked seat {number}"


@pytest.mark.case("TC-CT-01")
def test_add_and_remove_cart_items(page, sign_in):
    execute("UPDATE EVENT SET Venue_Type = 'Online' WHERE Event_ID = ?", seed.EVENT_FAR)
    sign_in(seed.STUDENT)
    for kind in (seed.VIP_FAR, seed.GENERAL_FAR):
        page.goto(f"/event/{seed.EVENT_FAR}")
        page.fill(f"input[name=quantity_{kind}]", "1")
        page.get_by_role("button", name="Add to Cart").click()
    assert "$200.00" in page.inner_text("body"), "Total for two items is wrong"
    # The link is an icon-only font glyph, which has no size while external fonts are blocked.
    page.locator('a[href="/cart/remove/0"]').dispatch_event("click")
    page.wait_for_load_state()
    text = page.inner_text("body")
    assert "$50.00" in text and "$200.00" not in text, "Item not removed"


@pytest.mark.case("TC-TK-01")
def test_owner_sees_booking_invoice_tickets_and_qr(page, sign_in):
    booking, _, code = make_booking()
    sign_in(seed.STUDENT)
    assert page.locator(f'a[href="/tickets/booking/{booking}"]').count(), "Booking not listed"
    page.goto(f"/invoice/{booking}")
    assert code in page.inner_text("body"), "Ticket not on the invoice"
    page.goto(f"/tickets/booking/{booking}")
    assert code in page.content(), "Ticket not shown"
    # The image comes from an outside service (SR-37), so only its presence is checked.
    source = page.locator('img[alt="QR Code"]').first.get_attribute("src")
    assert code in source, "QR code does not carry the ticket code"


@pytest.mark.case("TC-AU-06")
def test_logout_ends_the_session(page, sign_in):
    sign_in(seed.STUDENT)
    page.goto("/logout")
    page.goto("/dashboard")
    assert "/login" in page.url, f"Dashboard still opens: {page.url}"


@pytest.mark.case("TC-AU-13")
def test_new_password_replaces_the_old_one(page, sign_in):
    sign_in(seed.STUDENT)
    page.goto("/profile")
    page.fill("input[name=current_password]", seed.PASSWORD)
    page.fill("input[name=new_password]", "Newpass1!")
    page.fill("input[name=confirm_password]", "Newpass1!")
    page.locator('form[action="/profile/change-password"] button[type=submit]').click()

    def can_log_in(password):
        page.goto("/logout")
        page.goto("/login")
        page.fill("input[name=email]", seed.EMAILS[seed.STUDENT])
        page.fill("input[name=password]", password)
        page.locator("form button[type=submit]").last.click()
        page.wait_for_load_state()
        return "/dashboard" in page.url

    old, new = can_log_in(seed.PASSWORD), can_log_in("Newpass1!")
    assert not old and new, f"Old password works: {old}; new password works: {new}"


@pytest.mark.case("TC-SY-03")
def test_refund_from_request_to_decision(page, sign_in):
    booking, _, _ = make_booking()
    sign_in(seed.STUDENT)
    page.locator(f'a[href="/request_refund/{booking}"]').first.click()
    page.fill("textarea[name=reason]", "Cannot attend")
    page.locator("form button[type=submit]").last.click()
    page.wait_for_url("**/dashboard")
    sign_in(seed.ADMIN)
    page.goto("/admin/refunds")
    page.on("dialog", lambda dialog: dialog.accept())
    page.locator('a[href$="/Approved"]').click()
    page.wait_for_load_state()
    state = value("SELECT Booking_Status FROM BOOKING WHERE Booking_ID = ?", booking)
    assert state == "Cancelled", f"Booking is {state}"


def _post(opener, url, data):
    return opener.open(url, urlencode(data).encode(), timeout=20).read()


def _student_with_seat_in_cart(server, user):
    opener = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(CookieJar()))
    _post(opener, f"{server}/login", {"email": seed.EMAILS[user], "password": seed.PASSWORD})
    _post(opener, f"{server}/cart/add_event/{seed.EVENT_TOMORROW}",
          {f"quantity_{seed.GENERAL_TOMORROW}": "1"})
    assert b"Tomorrow Workshop" in opener.open(f"{server}/cart", timeout=20).read(), "Empty cart"
    return opener


@pytest.mark.case("TC-BK-17")
def test_two_students_and_one_seat(server):
    execute("UPDATE SEAT SET Status = 'Booked' WHERE Seat_ID = "
            "(SELECT MIN(Seat_ID) FROM SEAT WHERE Type_ID = ?)", seed.GENERAL_TOMORROW)
    results = []
    for _ in range(10):
        openers = [_student_with_seat_in_cart(server, u) for u in (seed.STUDENT, seed.STUDENT_2)]
        start = threading.Barrier(2)

        def pay(opener):
            start.wait()
            _post(opener, f"{server}/payment/at_event", {})

        threads = [threading.Thread(target=pay, args=(o,)) for o in openers]
        for thread in threads:
            thread.start()
        for thread in threads:
            thread.join()
        results.append(count("BOOKING"))
        # Free the seat again for the next round.
        last = value("SELECT MAX(Seat_ID) FROM SEAT WHERE Type_ID = ?", seed.GENERAL_TOMORROW)
        for table in ("TICKET", "BOOKING"):
            execute(f"DELETE FROM {table}")
        execute("UPDATE SEAT SET Status = 'Available' WHERE Seat_ID = ?", last)
    assert results == [1] * 10, f"Bookings per round: {results}"
