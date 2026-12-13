"""Every test gets its own fresh database; the real unievent.db is never used."""
import pytest

import database
from app import app as flask_app
from tests import seed
from tests.known_defects import KNOWN_DEFECTS


@pytest.fixture(autouse=True)
def db_path(tmp_path, monkeypatch):
    path = str(tmp_path / "test.db")
    seed.build_database(path)
    monkeypatch.setattr(database, "DB_NAME", path)
    return path


@pytest.fixture
def client():
    # A crash is reported as HTTP 500, as a real user would see it.
    flask_app.config.update(TESTING=True, PROPAGATE_EXCEPTIONS=False)
    return flask_app.test_client()


def pytest_collection_modifyitems(items):
    for item in items:
        defect = KNOWN_DEFECTS.get(item.nodeid)
        if defect:
            item.add_marker(pytest.mark.xfail(reason=defect, raises=AssertionError, strict=True))
        marker = item.get_closest_marker("case")
        if marker:
            item.user_properties.append(("case", marker.args[0]))
