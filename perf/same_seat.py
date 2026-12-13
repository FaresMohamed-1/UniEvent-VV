"""30 students try to book the same seat at the same moment, 10 rounds."""
import sqlite3
import sys
import threading
import urllib.request
from http.cookiejar import CookieJar
from urllib.parse import urlencode

from run import URL, server

EVENT, PASSWORD, USERS, ROUNDS = 100, "Passw0rd!", 30, 10


def post(opener, path, data):
    return opener.open(URL + path, urlencode(data).encode(), timeout=60).read()


def main():
    results = []
    with server() as path:
        openers = []
        for n in range(USERS):
            opener = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(CookieJar()))
            post(opener, "/login", {"email": f"load{n:02d}@test.local", "password": PASSWORD})
            openers.append(opener)
        conn = sqlite3.connect(path)
        seats = [r[0] for r in conn.execute(
            "SELECT Seat_ID FROM SEAT WHERE Event_ID = ? ORDER BY Seat_ID LIMIT ?", (EVENT, ROUNDS))]
        for round_number, seat in enumerate(seats, 1):
            start = threading.Barrier(USERS)
            answers = []

            def buy(opener):
                post(opener, f"/cart/add_event/{EVENT}", {"seat_ids[]": seat})
                start.wait()
                answers.append(b"Checkout successful" in post(opener, "/payment/at_event", {}))

            threads = [threading.Thread(target=buy, args=(o,)) for o in openers]
            for thread in threads:
                thread.start()
            for thread in threads:
                thread.join()
            tickets = conn.execute("SELECT COUNT(*) FROM TICKET WHERE Seat_ID = ?", (seat,)).fetchone()[0]
            results.append((round_number, len(answers), sum(answers), tickets))
            # A refused student keeps the item in the cart; empty it before the next round.
            for opener in openers:
                opener.open(URL + "/cart/remove/0", timeout=60).read()
        conn.close()
    print("round,requests_answered,confirmations,tickets_for_the_seat")
    for row in results:
        print(*row, sep=",")
    passed = all(answered == USERS and confirmed == 1 and tickets == 1
                 for _, answered, confirmed, tickets in results)
    print("PASS" if passed else "FAIL")
    return 0 if passed else 1


if __name__ == "__main__":
    sys.exit(main())
