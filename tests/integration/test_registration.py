import pytest

from tests import seed
from tests.helpers import accounts, flashes, register, value

NEW = "new.user@test.local"


@pytest.mark.parametrize("password, accepted", [
    pytest.param("Passw0rd!", True, marks=pytest.mark.case("TC-PW-01")),
    pytest.param("Pa1!", False, marks=pytest.mark.case("TC-PW-02")),
    pytest.param("passw0rd!", False, marks=pytest.mark.case("TC-PW-03")),
    pytest.param("PASSW0RD!", False, marks=pytest.mark.case("TC-PW-04")),
    pytest.param("Password!", False, marks=pytest.mark.case("TC-PW-05")),
    pytest.param("Passw0rdd", False, marks=pytest.mark.case("TC-PW-06")),
    pytest.param("", False, marks=pytest.mark.case("TC-PW-07")),
    pytest.param("Aa1!xyz", False, marks=pytest.mark.case("TC-PW-08")),
    pytest.param("Aa1!wxyz", True, marks=pytest.mark.case("TC-PW-09")),
    pytest.param("Aa1!vwxyz", True, marks=pytest.mark.case("TC-PW-10")),
])
def test_password_rules(client, password, accepted):
    register(client, password=password)
    created = accounts(NEW) == 1
    assert created is accepted, f"Account {'created' if created else 'not created'}: {flashes()}"


@pytest.mark.case("TC-PW-11")
def test_weak_password_shows_only_its_own_reason(client):
    register(client, password="Aa1!xyz")
    messages = flashes()
    assert len(messages) == 1 and "8 characters" in messages[0], f"Messages: {messages}"


@pytest.mark.parametrize("email, accepted", [
    pytest.param(NEW, True, marks=pytest.mark.case("TC-EM-01")),
    pytest.param("new.user.test.local", False, marks=pytest.mark.case("TC-EM-02")),
    pytest.param("new.user@", False, marks=pytest.mark.case("TC-EM-03")),
    pytest.param("", False, marks=pytest.mark.case("TC-EM-04")),
])
def test_email_format(client, email, accepted):
    register(client, email=email)
    created = accounts(email) == 1
    assert created is accepted, f"Account {'created' if created else 'not created'} for '{email}'"


@pytest.mark.parametrize("email", [
    pytest.param(seed.EMAILS[seed.STUDENT], marks=pytest.mark.case("TC-EM-05")),
    pytest.param(seed.EMAILS[seed.STUDENT].upper(), marks=pytest.mark.case("TC-EM-06")),
])
def test_duplicate_email(client, email):
    register(client, email=email)
    total = accounts(seed.EMAILS[seed.STUDENT])
    assert total == 1, f"{total} accounts now use this address"


@pytest.mark.case("TC-AU-01")
def test_empty_names(client):
    register(client, first="", last="")
    assert accounts(NEW) == 0, "Account created with empty names"


@pytest.mark.case("TC-AU-02")
def test_cannot_register_as_admin(client):
    register(client, role="3")
    role = value("SELECT Role_ID FROM USER WHERE Email = ?", NEW)
    assert role != 3, "An Admin account was created from public registration"


@pytest.mark.case("TC-AU-21")
def test_password_is_not_stored_readable(client):
    register(client)
    stored = value("SELECT Password FROM USER WHERE Email = ?", NEW)
    assert stored != "Passw0rd!", "Password is stored as plain text"
