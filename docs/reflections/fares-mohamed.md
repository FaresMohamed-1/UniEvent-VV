# Reflection: Fares Mohamed

Student ID 320230200. CSC 411, UniEvent project.

## Module 1: Authentication (register, login, roles, password)

- **Found:** The worst problems: passwords saved as plain text, anyone could sign up as Admin, and the password reset link was shown on screen. Changing the password never worked.
- **Fixed:** Plain-text passwords, Admin sign-up, reset link on screen and change password.
- **Still open:** Reset password rules, email and name checks, duplicate email in capitals, extra error message.
- **Tests:** [test_registration.py](../../tests/integration/test_registration.py), [test_authentication.py](../../tests/integration/test_authentication.py)
- **Fix commits:** [`dd8af48`](https://github.com/FaresMohamed-1/UniEvent-VV/commit/dd8af48), [`95dd52a`](https://github.com/FaresMohamed-1/UniEvent-VV/commit/95dd52a), [`07569e8`](https://github.com/FaresMohamed-1/UniEvent-VV/commit/07569e8)

## Module 6: Refunds (request, approve, reject)

- **Found:** Approving a refund did not free the seat or cancel the ticket, unpaid bookings were marked Refunded, and a decision could be changed afterwards.
- **Fixed:** All three of those.
- **Still open:** The exact 3-day limit is refused, and one booking can have two open requests.
- **Tests:** [test_refund_request.py](../../tests/component/test_refund_request.py), [test_refund_states.py](../../tests/integration/test_refund_states.py)
- **Fix commits:** [`9b8748b`](https://github.com/FaresMohamed-1/UniEvent-VV/commit/9b8748b), [`4f4a97a`](https://github.com/FaresMohamed-1/UniEvent-VV/commit/4f4a97a), [`b3790e6`](https://github.com/FaresMohamed-1/UniEvent-VV/commit/b3790e6)

## Lessons from these modules

- Checking what the user can do (log in, keep a seat) is better than checking how the data is stored: some tests broke when passwords became hashed.
- Full coverage does not prove code is right: the refund function had every line covered and still failed the 3-day limit.

## How the work was done

Claude Code, an AI coding assistant, wrote and ran the tests, fixes and documents at the team's direction. The commits are under one account and carry a `Co-Authored-By` line.

## In my own words

**What I did myself:**

> _write here_

**What was hardest to understand:**

> _write here_

**What I would do differently:**

> _write here_
