"""Checks that the test setup works. Not counted toward the required test totals."""
import os

import pytest

import database
from tests import seed


def scalar(sql):
    conn = database.get_db_connection()
    value = conn.execute(sql).fetchone()[0]
    conn.close()
    return value


def test_tests_do_not_use_the_real_database(db_path):
    assert database.DB_NAME == db_path
    assert os.path.dirname(db_path) != database.BASE_DIR


def test_seed_refuses_to_overwrite_the_real_database():
    with pytest.raises(ValueError):
        seed.build_database(os.path.join(database.BASE_DIR, "unievent.db"))


@pytest.mark.parametrize("run", [1, 2])
def test_each_test_starts_from_the_same_data(run):
    assert scalar("SELECT COUNT(*) FROM BOOKING") == 0
    assert scalar("SELECT COUNT(*) FROM SEAT WHERE Status='Available'") == 9
    # Dirty the database; the next run must not see this.
    conn = database.get_db_connection()
    conn.execute("UPDATE SEAT SET Status='Booked'")
    conn.commit()
    conn.close()


def test_seeded_student_can_log_in(client):
    response = client.post("/login", data={"email": seed.EMAILS[seed.STUDENT],
                                           "password": seed.PASSWORD})
    assert response.status_code == 302
    assert response.headers["Location"].endswith("/dashboard")


def test_landing_page_lists_seeded_events(client):
    response = client.get("/")
    assert response.status_code == 200
    assert b"Future Tech Summit" in response.data
