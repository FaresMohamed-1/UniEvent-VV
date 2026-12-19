# Reflection: Judy Zaghloul

Student ID 320230058. CSC 411, UniEvent project.

## Module 2: Events (list, search, filter, details)

- **Found:** Search ignores the description, a page past the end repeats the last page, an unknown event goes to the home page, and a past event can show as trending.
- **Fixed:** None. These are low risk.
- **Still open:** All four.
- **Tests:** [test_events.py](../../tests/integration/test_events.py), [test_journeys.py](../../tests/system/test_journeys.py)
- **Fix commits:** none

## Module 5: Tickets (tickets, QR code, check-in)

- **Found:** Any logged-in user could open another student's tickets, and ticket check-in did not work: a ticket was never marked Used.
- **Fixed:** Ticket access, and check-in was built with TDD ([cycles](../tdd.md), [acceptance criteria](../acceptance-ticket-checkin.md), [BDD scenarios](../../tests/bdd/ticket_checkin.feature)).
- **Still open:** The QR image comes from an outside website.
- **Tests:** [test_ticket_access.py](../../tests/integration/test_ticket_access.py), [test_checkin.py](../../tests/component/test_checkin.py), [test_checkin.py](../../tests/acceptance/test_checkin.py)
- **Fix commits:** [`fd4542c`](https://github.com/FaresMohamed-1/UniEvent-VV/commit/fd4542c), [`2fc6c2b`](https://github.com/FaresMohamed-1/UniEvent-VV/commit/2fc6c2b)

## Lessons from these modules

- Writing the acceptance criteria first made it clear when check-in was finished.
- Testing with a second user finds access problems that normal use never shows.

## How the work was done

Claude Code, an AI coding assistant, wrote and ran the tests, fixes and documents at the team's direction. The commits are under one account and carry a `Co-Authored-By` line.

## In my own words

**What I did myself:**

> _write here_

**What was hardest to understand:**

> _write here_

**What I would do differently:**

> _write here_
