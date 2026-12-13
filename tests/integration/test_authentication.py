import pytest
from werkzeug.security import check_password_hash

from tests import seed
from tests.helpers import execute, flashes, clear_flashes, logged_in, login, value

STUDENT = seed.EMAILS[seed.STUDENT]


@pytest.mark.case("TC-AU-03")
def test_login_creates_session(client):
    login(client, seed.STUDENT)
    with client.session_transaction() as session:
        identity = (session.get("user_id"), session.get("role_id"))
    assert identity == (seed.STUDENT, 1), f"Session held {identity}"


def failed_login(client, email, password):
    clear_flashes()
    client.post("/login", data={"email": email, "password": password})
    return flashes()


@pytest.mark.case("TC-AU-04")
def test_wrong_password(client):
    messages = failed_login(client, STUDENT, "Wrong-pass1")
    assert not logged_in(client) and messages, f"Logged in: {logged_in(client)}; {messages}"


@pytest.mark.case("TC-AU-05")
def test_unknown_email_gives_the_same_error(client):
    wrong = failed_login(client, STUDENT, "Wrong-pass1")
    unknown = failed_login(client, "nobody@test.local", "Wrong-pass1")
    assert not logged_in(client) and unknown == wrong, f"{wrong} differs from {unknown}"


@pytest.mark.case("TC-AU-07")
def test_role_pages_are_restricted(client):
    pages = {
        2: ["/organizer/analytics", "/organizer/operations", "/create_event", "/organizer/branding"],
        3: ["/admin/users", "/admin/finance", "/admin/events", "/admin/refunds", "/admin/reports"],
    }
    wrong = []
    for user, role in [(seed.STUDENT, 1), (seed.ORGANIZER, 2), (seed.ADMIN, 3)]:
        login(client, user)
        for owner, paths in pages.items():
            for path in paths:
                status = client.get(path).status_code
                if (status == 200) != (role == owner):
                    wrong.append(f"role {role} {path} -> {status}")
    assert not wrong, "; ".join(wrong)


@pytest.mark.case("TC-AU-08")
def test_visitor_is_sent_to_login(client):
    wrong = []
    for path in ["/dashboard", "/profile", "/admin/users", "/organizer/analytics", "/loyalty"]:
        response = client.get(path)
        if response.status_code != 302 or "/login" not in response.headers.get("Location", ""):
            wrong.append(f"{path} -> {response.status_code}")
    assert not wrong, "; ".join(wrong)


@pytest.mark.case("TC-AU-09")
def test_profile_update_persists(client):
    login(client, seed.STUDENT)
    client.post("/profile", data={"first_name": "Salma", "last_name": "Tester",
                                  "email": STUDENT, "phone_number": "0100000000", "bio": ""})
    page = client.get("/profile").get_data(as_text=True)
    assert "Salma" in page and "0100000000" in page, "New values not shown"


def change_password(client, current=seed.PASSWORD, new="Newpass1!", confirm=None):
    clear_flashes()
    client.post("/profile/change-password", data={
        "current_password": current, "new_password": new,
        "confirm_password": new if confirm is None else confirm})
    return flashes()


def stored_password():
    return value("SELECT Password FROM USER WHERE User_ID = ?", seed.STUDENT)


def password_is(password):
    stored = stored_password()
    return stored == password or check_password_hash(stored, password)


@pytest.mark.case("TC-AU-10")
def test_change_password(client):
    login(client, seed.STUDENT)
    messages = change_password(client)
    assert not password_is(seed.PASSWORD), f"Not changed: {messages}"


@pytest.mark.parametrize("change", [
    pytest.param({"current": "Wrong-pass1"}, marks=pytest.mark.case("TC-AU-11")),
    pytest.param({"confirm": "Different1!"}, marks=pytest.mark.case("TC-AU-12")),
])
def test_change_password_refused(client, change):
    login(client, seed.STUDENT)
    change_password(client, **change)
    assert password_is(seed.PASSWORD), "Password was changed"


def reset_token(client, email=STUDENT):
    client.post("/forgot-password", data={"email": email})
    return value("SELECT Reset_Token FROM USER WHERE Email = ?", email)


def reset(client, token, password):
    client.post(f"/reset-password/{token}", data={"password": password})
    return stored_password()


@pytest.mark.case("TC-AU-14")
def test_reset_with_valid_token(client):
    reset(client, reset_token(client), "Newpass1!")
    login(client, seed.STUDENT, "Newpass1!")
    assert logged_in(client), "Cannot log in with the new password"


@pytest.mark.case("TC-AU-15")
def test_reset_rejects_weak_password(client):
    reset(client, reset_token(client), "password")
    assert password_is(seed.PASSWORD), "Weak password accepted"


@pytest.mark.case("TC-AU-16")
def test_unknown_token(client):
    reset(client, "not-a-token", "Newpass1!")
    assert password_is(seed.PASSWORD), "Unknown token accepted"


@pytest.mark.case("TC-AU-17")
def test_token_works_once(client):
    token = reset_token(client)
    first = reset(client, token, "Newpass1!")
    assert reset(client, token, "Another1!") == first, "Token worked a second time"


@pytest.mark.parametrize("minutes, accepted", [
    pytest.param(59, True, marks=pytest.mark.case("TC-AU-18")),
    pytest.param(61, False, marks=pytest.mark.case("TC-AU-19")),
])
def test_token_lifetime(client, minutes, accepted):
    token = reset_token(client)
    execute("UPDATE USER SET Token_Expiry = datetime(Token_Expiry, ?) WHERE User_ID = ?",
            f"-{minutes} minutes", seed.STUDENT)
    reset(client, token, "Newpass1!")
    changed = not password_is(seed.PASSWORD)
    assert changed is accepted, f"Token used after {minutes} minutes: {'accepted' if changed else 'rejected'}"


@pytest.mark.case("TC-AU-20")
def test_reset_link_is_not_shown_to_requester(client):
    client.get("/logout")
    response = client.post("/forgot-password", data={"email": STUDENT}, follow_redirects=True)
    assert "/reset-password/" not in response.get_data(as_text=True), (
        "The reset link is shown to whoever typed the email")
