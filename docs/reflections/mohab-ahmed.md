# Reflection: Mohab Ahmed

Student ID 320230176. CSC 411, UniEvent project.

## Module 3: Booking (seats and ticket quantity)

- **Found:** One seat could be sold twice, and past, pending or cancelled events could be booked.
- **Fixed:** Both of those.
- **Still open:** Organizers and admins can book, double submit makes two bookings, a word as quantity crashes the page, and the booking function accepts an empty selection.
- **Tests:** [test_booking.py](../../tests/integration/test_booking.py), [test_whitebox.py](../../tests/component/test_whitebox.py), [test_booking_rollback.py](../../tests/component/test_booking_rollback.py)
- **Fix commits:** [`41de581`](https://github.com/FaresMohamed-1/UniEvent-VV/commit/41de581), [`c7a528d`](https://github.com/FaresMohamed-1/UniEvent-VV/commit/c7a528d)

## Module 4: Cart and payment (cart, promo code, card payment)

- **Found:** Card number, security code and PIN were saved, wrong card details were accepted, a failed payment could leave a paid booking, and promo codes gave wrong totals.
- **Fixed:** All logged bugs in this module.
- **Still open:** No logged bugs.
- **Tests:** [test_promo.py](../../tests/component/test_promo.py), [test_cart_payment.py](../../tests/integration/test_cart_payment.py)
- **Fix commits:** [`162336f`](https://github.com/FaresMohamed-1/UniEvent-VV/commit/162336f), [`4e72521`](https://github.com/FaresMohamed-1/UniEvent-VV/commit/4e72521), [`783c1e9`](https://github.com/FaresMohamed-1/UniEvent-VV/commit/783c1e9), [`db72e8d`](https://github.com/FaresMohamed-1/UniEvent-VV/commit/db72e8d), [`010c5e8`](https://github.com/FaresMohamed-1/UniEvent-VV/commit/010c5e8), [`e023fb6`](https://github.com/FaresMohamed-1/UniEvent-VV/commit/e023fb6)

## Lessons from these modules

- Coverage only measures code that exists: the booking function was fully covered and still missed the check for a taken seat.
- A suspected problem is not a bug until a test shows it: the reviewed booking race did not happen when 30 students tried one seat.

## How the work was done

Claude Code, an AI coding assistant, wrote and ran the tests, fixes and documents at the team's direction. The commits are under one account and carry a `Co-Authored-By` line.

## In my own words

**What I did myself:**

> _write here_

**What was hardest to understand:**

> _write here_

**What I would do differently:**

> _write here_
