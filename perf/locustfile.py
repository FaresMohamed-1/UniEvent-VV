"""Workload from docs/4-performance/performance-plan.md."""
import itertools

from locust import HttpUser, between, task

EVENT, SEAT_TYPE, PASSWORD = 100, 100, "Passw0rd!"
_numbers = itertools.count()


class Student(HttpUser):
    host = "http://127.0.0.1:5055"
    wait_time = between(1, 3)

    def on_start(self):
        self.email = f"load{next(_numbers) % 30:02d}@test.local"
        self.log_in()

    def check(self, method, url, name, expect=None, ends=None, **options):
        """Send a request and count it as an error unless the expected page comes back."""
        with self.client.request(method, url, name=name, catch_response=True,
                                 timeout=30, **options) as response:
            if response.status_code >= 400 or response.status_code == 0:
                response.failure(f"status {response.status_code}")
            elif expect and expect not in response.text:
                response.failure(f"'{expect}' not on the page")
            elif ends and not response.url.endswith(ends):
                response.failure(f"ended on {response.url}")

    def log_in(self):
        self.check("POST", "/login", "Log in", ends="/dashboard",
                   data={"email": self.email, "password": PASSWORD})

    @task(3)
    def home(self):
        self.check("GET", "/", "Home", expect="Campus Event")

    @task(3)
    def search(self):
        self.check("GET", "/?q=Load+Test", "Search", expect="Load Test Event")

    @task(3)
    def event(self):
        self.check("GET", f"/event/{EVENT}", "Event details", expect="Load Test Event")

    @task(1)
    def log_in_again(self):
        self.log_in()

    @task(1)
    def book(self):
        self.check("POST", f"/cart/add_event/{EVENT}", "Book: add to cart", ends="/cart",
                   data={f"quantity_{SEAT_TYPE}": "1"})
        self.check("POST", "/payment/at_event", "Book: pay at event", expect="Checkout successful")
