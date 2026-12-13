"""System tests drive the running application through a real browser."""
import os
import threading

import pytest
from playwright.sync_api import sync_playwright
from werkzeug.serving import WSGIRequestHandler, make_server

from app import app as flask_app
from tests import seed


class Quiet(WSGIRequestHandler):
    def log(self, *args):
        pass


@pytest.fixture
def server(db_path):
    flask_app.config.update(TESTING=True, PROPAGATE_EXCEPTIONS=False)
    httpd = make_server("127.0.0.1", 0, flask_app, threaded=True, request_handler=Quiet)
    thread = threading.Thread(target=httpd.serve_forever, daemon=True)
    thread.start()
    yield f"http://127.0.0.1:{httpd.server_port}"
    httpd.shutdown()
    thread.join()


@pytest.fixture(scope="session")
def browser():
    with sync_playwright() as playwright:
        instance = playwright.chromium.launch()
        yield instance
        instance.close()


@pytest.fixture
def page(browser, server, request):
    context = browser.new_context(base_url=server, viewport={"width": 1280, "height": 900})
    # The pages load fonts and icons from the internet; tests must not depend on that.
    context.route(lambda url: not url.startswith(server), lambda route: route.abort())
    tab = context.new_page()
    tab.set_default_timeout(8000)
    yield tab
    # Set SCREENSHOTS to a folder to keep a picture of where each journey ended.
    folder = os.environ.get("SCREENSHOTS")
    case = request.node.get_closest_marker("case")
    if folder and case:
        tab.screenshot(path=os.path.join(folder, f"{case.args[0]}.png"), full_page=True)
    context.close()


@pytest.fixture
def sign_in(page):
    def _sign_in(user):
        page.goto("/logout")
        page.goto("/login")
        page.fill("input[name=email]", seed.EMAILS[user])
        page.fill("input[name=password]", seed.PASSWORD)
        page.locator("form button[type=submit]").last.click()
        page.wait_for_url("**/dashboard")

    return _sign_in
