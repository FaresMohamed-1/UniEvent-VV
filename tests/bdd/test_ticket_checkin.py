"""Step code for ticket_checkin.feature."""
from pytest_bdd import given, parsers, scenarios, then, when

import database
from tests import seed
from tests.helpers import check_ticket, execute, login, seat_ids, value

scenarios("ticket_checkin.feature")

USERS = {"a student": seed.STUDENT_2, "an admin": seed.ADMIN,
         "another organizer": seed.ORGANIZER_2}


@given(parsers.parse('a confirmed booking with one ticket for "{event}"'), target_fixture="code")
def confirmed_booking(client, event):
    assert value("SELECT Event_Name FROM EVENT WHERE Event_ID = ?", seed.EVENT_FAR) == event
    booking = database.create_booking_with_details(
        seed.STUDENT, seed.EVENT_FAR, {}, seat_ids=seat_ids(seed.EVENT_FAR)[:1])
    return value("SELECT Ticket_Code FROM TICKET WHERE Booking_ID = ?", booking)


@given("the organizer of the event is logged in")
def organizer_logged_in(client):
    login(client, seed.ORGANIZER)


@given(parsers.re(r"(?P<user>a student|an admin|another organizer) is logged in"))
def other_user_logged_in(client, user):
    login(client, USERS[user])


@given("the ticket has already been checked in")
def already_checked_in(client, code):
    check_ticket(client, code)


@given("the ticket is cancelled")
def cancelled(code):
    execute("UPDATE TICKET SET Status = 'Cancelled' WHERE Ticket_Code = ?", code)


@when("they check the ticket", target_fixture="page_text")
def check_the_ticket(client, code):
    return check_ticket(client, code)[0]


@when(parsers.parse('they check the code "{unknown}"'), target_fixture="page_text")
def check_unknown_code(client, unknown):
    return check_ticket(client, unknown)[0]


@then(parsers.parse('they see "{message}"'))
def sees(page_text, message):
    assert message.lower() in page_text.lower(), f"'{message}' not shown"


@then(parsers.parse('the ticket status is "{status}"'))
def ticket_status(code, status):
    assert value("SELECT Status FROM TICKET WHERE Ticket_Code = ?", code) == status
