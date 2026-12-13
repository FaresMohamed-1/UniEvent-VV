import re

import pytest

from tests import seed
from tests.helpers import execute, login, make_event, rows, seat_ids


def listed(client, **params):
    """Event names in the main results list (not the trending panel)."""
    page = client.get("/", query_string=params).get_data(as_text=True)
    section = page.split('id="events"')[1].split("Our Sponsors")[0]
    return re.findall(r'<h3 style="margin: 0; font-size: 1.25rem;">(.*?)</h3>', section)


@pytest.mark.case("TC-EV-01")
def test_landing_shows_only_future_upcoming_events(client):
    make_event(10, status="Pending", name="Hidden Pending")
    make_event(10, status="Cancelled", name="Hidden Cancelled")
    make_event(-10, status="Upcoming", name="Hidden Past")
    page = client.get("/").get_data(as_text=True)
    shown = [n for n in ["Hidden Pending", "Hidden Cancelled", "Hidden Past"] if n in page]
    in_list = [n for n in shown if n in listed(client)]
    where = "main list" if in_list else "Trending Now panel"
    assert "Future Tech Summit" in page and not shown, f"Landing page shows {shown} in the {where}"


@pytest.mark.case("TC-EV-02")
def test_search_by_name_ignores_case(client):
    assert listed(client, q="summit") == ["Future Tech Summit"], f"Found {listed(client, q='summit')}"


@pytest.mark.case("TC-EV-03")
def test_search_by_description(client):
    make_event(10, name="Plain Name", description="All about quokkas")
    assert listed(client, q="quokkas") == ["Plain Name"], f"Found {listed(client, q='quokkas')}"


@pytest.mark.case("TC-EV-04")
def test_search_with_no_match(client):
    assert listed(client, q="zzzz") == [], f"Found {listed(client, q='zzzz')}"


@pytest.mark.case("TC-EV-05")
def test_category_filter(client):
    make_event(10, name="Music Night", category=2)
    assert listed(client, c=2) == ["Music Night"], f"Found {listed(client, c=2)}"


def fill_to(total):
    for n in range(total - 2):  # the seed already has two upcoming events
        make_event(5, name=f"Filler {n}")


@pytest.mark.parametrize("total, page, expected", [
    pytest.param(15, 1, 15, marks=pytest.mark.case("TC-EV-06")),
    pytest.param(16, 2, 1, marks=pytest.mark.case("TC-EV-07")),
    pytest.param(16, 3, 0, marks=pytest.mark.case("TC-EV-08")),
])
def test_pagination(client, total, page, expected):
    fill_to(total)
    names = listed(client, page=page)
    assert len(names) == expected, f"Page {page} showed {len(names)} events"


@pytest.mark.case("TC-EV-10")
def test_available_seats_are_correct(client):
    taken = seat_ids(seed.EVENT_FAR)[:2]
    for seat in taken:
        execute("UPDATE SEAT SET Status = 'Booked' WHERE Seat_ID = ?", seat)
    login(client, seed.STUDENT)
    seats = client.get(f"/event/{seed.EVENT_FAR}/seats").get_json()["seats"]
    free = sum(s["Status"] == "Available" for s in seats)
    total = len(rows("SELECT 1 FROM SEAT WHERE Event_ID = ?", seed.EVENT_FAR))
    assert free == total - 2, f"{free} of {total} shown as available"


@pytest.mark.case("TC-EV-11")
def test_missing_event(client):
    status = client.get("/event/9999").status_code
    assert status == 404, f"Status {status} instead of 404"
