# Static testing

**Version:** `baseline-v1.0` (application code unchanged). **Date:** 2026-12-13.

Nothing here was executed against the running application. Code findings come from reading the source and are **not yet defects**: each needs a failing test or a reproduction before it enters the defect register.

## 1. Tools

Run from the project root:

```powershell
.venv\Scripts\ruff check app.py database.py --select "E,F,W,B,SIM,C90,PL" --output-format concise --no-cache
```

```powershell
.venv\Scripts\bandit app.py database.py
```

Raw output: [ruff.txt](../../evidence/static/ruff.txt), [bandit.txt](../../evidence/static/bandit.txt).

## 2. Warning classification

### Bandit: 35 warnings (1 High, 6 Medium, 28 Low)

| Rule | Count | Location | Verdict | Reason | Resolution |
|---|---|---|---|---|---|
| B201 Flask debug mode | 1 | `app.py:1661` | **Genuine** | The debugger allows code execution if the server is reachable | SR-21 |
| B105 Hard-coded password | 1 | `app.py:14` | **Genuine** | It is the session signing key | SR-02 |
| B311 Weak random | 3 | `database.py:799, 831, 844` | **Genuine** | Used for ticket codes, which should be hard to guess | SR-20 |
| B311 Weak random | 24 | `database.py:380–513` | Irrelevant | Only generates demo data | None |
| B608 SQL built from strings | 4 | `database.py:2731–2740` | False positive | Only `?` placeholders are inserted; values are bound | None |
| B608 SQL built from strings | 1 | `database.py:1120` | False positive | Same placeholder pattern | None |
| B608 SQL built from strings | 1 | `database.py:2680` | False positive | Wraps a query written in the code; user values are bound | None |

### Ruff: 1009 warnings

| Rules | Count | Verdict | Reason |
|---|---|---|---|
| W293, E501, W291 (whitespace, line length) | 901 | Irrelevant | Style only; no effect on behaviour |
| F821 undefined name `make_response` | 1 | **Genuine** | `app.py:1653`: certificate download would crash. Out of scope, record only |
| F811 redefinition | 1 | Irrelevant | The same function is imported twice |
| E722 bare `except` | 5 | **Genuine, maintainability** | `database.py:1256–1390`: hides real errors. All in out-of-scope functions |
| C901, PLR0912, PLR0915 (complexity) | 17 | **Genuine, maintainability** | `process_checkout` (complexity 17), `create_booking_with_details` (18) and `view_cart` (15) are in scope and need the most tests |
| PLR0913, PLR0917 (too many parameters) | 12 | Irrelevant | Design style; no observed fault |
| F401, F841, F541, B007 (unused names) | 15 | Irrelevant | Clutter with no effect on behaviour |
| PLR2004 (unnamed numbers) | 19 | Irrelevant | Style; the values that matter are in the requirements |
| E701, SIM102, SIM105, SIM108, SIM117, SIM118, PLC0415, PLR5501 | 38 | Irrelevant | Readability preferences |
| **Total** | **1009** | | |

## 3. Manual code review

Severity uses the scale in the [test plan](test-plan.md). "Tool" means Bandit also reported it.

### Authentication and access (F1)

| ID | Sev. | Location | Finding | Req. | Proposed resolution |
|---|---|---|---|---|---|
| SR-01 | Critical | `app.py:165–171` | The password-reset link is shown to whoever types the email, so anyone can take over an account. The two messages also reveal whether an email is registered | FR6.3 | Send the link only to the owner; show one message for both cases |
| SR-02 | Critical | `app.py:14` | Session signing key is hard-coded. Anyone who reads the code can forge an Admin session (Tool) | FR3, FR4 | Load a random key from the environment |
| SR-03 | Critical | `app.py:148`, `register.html:36` | The role comes from the form; Admin can be chosen | FR1.3 | Accept only Student or Organizer on the server |
| SR-04 | Critical | `app.py:121, 148, 191` | Passwords are stored and compared as plain text | FR6.3 | Hash on register and reset; verify the hash on login |
| SR-05 | Medium | `app.py:291–300` | Change password expects a hash but stored passwords are plain, so it reports "Incorrect current password" | FR5.2, FR5.3 | Fix together with SR-04 |
| SR-06 | Medium | `app.py:187` | Reset checks only length, not the four character rules | FR6.1 | Use one password validator everywhere |
| SR-07 | Medium | `app.py:131–150` | No server-side check for empty names or badly formed email | FR1.2 | Validate on the server |
| SR-08 | Medium | `schema.sql` (`USER.Email`) | Email uniqueness is case-sensitive | FR2.3 | Store lower-case or use `COLLATE NOCASE` |
| SR-09 | Low | `app.py:148–151` | A weak password also shows "Email already registered" | FR2.4 | Return after the first failed rule |
| SR-10 | Medium | `app.py:126–127` | Login redirects to any `next` address, including another site | — | Allow local paths only |
| SR-11 | High | `app.py:258–267` | Profile picture upload accepts any file type and serves it from the site | FR5.1 | Allow image types only and check content |

### Booking, cart and payment (F3, F4)

| ID | Sev. | Location | Finding | Req. | Proposed resolution |
|---|---|---|---|---|---|
| SR-12 | Critical | `database.py:752–812`, `app.py:632–640` | Booking by seat ID does not check that the seat is free, belongs to the event or appears only once. The availability check is skipped for this path | FR12.2 | Check all three inside the booking transaction |
| SR-13 | High | `app.py:639`, `database.py:739` | Availability is checked separately from booking, so two requests can both pass. **Not reproduced:** TC-BK-17 passed, because the booking function reads the seats again inside its write transaction | FR12.2 | Update the seat only if still Available, in one transaction |
| SR-14 | High | `app.py:419, 655`, `database.py:746–749` | A promo code entered on the event page is never checked, so an expired code gives a discount | FR14.3 | Validate the code on every path |
| SR-15 | High | `app.py:506–534` | With a code on both the event page and the cart, the cart shows two discounts but booking applies one | FR13.2, FR14.4 | Apply one code in one place |
| SR-16 | Medium | `database.py:727–729` | A code expires at the start of its expiry date | FR14.2 | Compare dates, not date and time |
| SR-17 | Critical | `app.py:658–662` | Full card number, security code and PIN are saved as readable text | FR15.4 | Store at most the last 4 digits |
| SR-18 | High | `app.py:600–662` | Payment fields are not checked. A missing field fails after the booking is already saved as paid | FR15.3, FR16.4 | Validate first; save booking and payment in one transaction |
| SR-19 | Medium | `app.py:608–693` | On partial success the cart is cleared, losing failed items; nothing blocks a double submission | FR16.5 | Keep failed items; use a one-time checkout token |
| SR-20 | Medium | `database.py:799, 831, 844` | Ticket codes use a predictable random generator (Tool) | FR16.2 | Use the `secrets` module |
| SR-21 | High | `app.py:1661` | Debug mode is on (Tool) | — | Turn off outside development |
| SR-22 | Medium | `app.py:569–662` | Checkout checks login but not role, so organizers and admins can book | FR11.2 | Require the Student role |
| SR-23 | High | `app.py:398–441, 608–662` | Nothing stops booking a past, pending or cancelled event | FR11.3 | Check status and date |

### Events (F2)

| ID | Sev. | Location | Finding | Req. | Proposed resolution |
|---|---|---|---|---|---|
| SR-24 | Low | `database.py:552` | Search matches the event name only | FR8.1 | Also search the description |
| SR-25 | Low | `app.py:362`, `database.py:2688` | An unknown event redirects home; a page past the end repeats the last page | FR9.3, FR8.3 | Return "not found"; return an empty page |

### Tickets (F5)

| ID | Sev. | Location | Finding | Req. | Proposed resolution |
|---|---|---|---|---|---|
| SR-26 | Critical | `app.py:814–824` | Any logged-in user can open any booking's tickets by changing the number | FR17.2 | Check ownership, as the invoice page does |
| SR-27 | High | `app.py:1000–1013` | Ticket verification needs no login or role | FR18.1 | Require the event's organizer |
| SR-28 | High | `app.py:1006–1008`, `verify_ticket.html` | Any existing code shows "Valid Ticket!", whatever its status, and is never marked Used | FR18.2, FR18.3 | Check status and mark Used |

### Refunds (F6)

| ID | Sev. | Location | Finding | Req. | Proposed resolution |
|---|---|---|---|---|---|
| SR-29 | Medium | `database.py:2592–2594` | Comparing midnight with the current time refuses an event exactly 3 days away | FR19.3 | Compare calendar dates |
| SR-30 | Medium | `database.py:2597` | A booking can have several pending requests | FR19.4 | Check for an open request |
| SR-31 | High | `database.py:2631–2636` | Approval does not cancel tickets or release seats | FR19.5 | Do all changes in one transaction |
| SR-32 | High | `database.py:2633` | Approval marks an unpaid booking as Refunded | FR19.5 | Refund only a Successful payment |
| SR-33 | High | `database.py:2626–2629` | A decided request can be decided again | FR19.7 | Change only Pending requests |

### Whole application

| ID | Sev. | Location | Finding | Req. | Proposed resolution |
|---|---|---|---|---|---|
| SR-34 | High | `app.py:560, 791` and all forms | No protection against forged requests; removing cart items and deciding refunds use plain links | — | Use POST with CSRF tokens |
| SR-35 | Low | `base.html:250` | Flash messages are shown without escaping, so any future message containing user text is unsafe | — | Escape by default |
| SR-36 | Medium | `schema.sql`, `database.py:77` | `schema.sql` lacks columns that are added only when setup runs a second time | FR6 | Put the columns in `schema.sql` |

### Found while automating the tests

| ID | Sev. | Location | Finding | Req. | Proposed resolution |
|---|---|---|---|---|---|
| SR-37 | Medium | `view_tickets.html` | The QR image is made by an outside website, which receives every ticket code; the app's own QR route is not used | FR17.1 | Use `/qrcode_img` |
| SR-38 | Low | `database.py`, `get_top_performing_events` | The "Trending Now" panel can list a past event | FR7.1 | Filter by date |
| SR-39 | Low | `app.py:415` | A quantity that is not a number crashes the request | FR12.1 | Validate the input |

**Summary:** 39 findings: 7 Critical, 13 High, 13 Medium, 6 Low.

## 4. Requirements review

Reviewed: the *System Description* requirements in scope and testing scope. "Resolved" points to the rule in [requirements.md](requirements.md).

| ID | Location | Type | Finding | Resolution |
|---|---|---|---|---|
| RQ-01 | FR2 | Untestable | "Minimum length" and "complexity" have no values | Resolved: FR2.1, FR2.2 |
| RQ-02 | FR4 and section 5.1 | Contradiction | FR4 lists three roles; section 5.1 also tests Sponsor pages | Open: state whether Sponsor is a role (out of scope here) |
| RQ-03 | FR6 | Missing rule | No token lifetime or single use | Resolved: FR6.2 |
| RQ-04 | FR7 | Ambiguous | "Featured events" is not defined | Open: featured events are not tested |
| RQ-05 | FR8 | Ambiguous | Which fields text search covers | Resolved: FR8.1 |
| RQ-06 | FR8 | Missing rule | Page size and behaviour past the last page | Resolved: FR8.3 |
| RQ-07 | FR11 and FR13 | Contradiction | FR11 says "student"; FR13 says "users" | Resolved: FR11.2 |
| RQ-08 | FR12 | Missing rule | No lower bound or limit per user | Partly resolved: FR12.1; no per-user limit |
| RQ-09 | FR11, FR16 | Missing rule | Nothing says past, pending or cancelled events cannot be booked | Resolved: FR11.3 (agreed 2026-12-13) |
| RQ-10 | FR14 | Untestable | "Eligible" promo code is not defined | Resolved: FR14.1–FR14.4 |
| RQ-11 | FR15 | Missing rule | Failed payment behaviour and status values | Resolved: FR15.1–FR15.3 |
| RQ-12 | FR16 | Ambiguous | "Accepted pending payment flow" | Resolved: FR15.1, FR16.1 |
| RQ-13 | FR17 | Untestable | "Appropriate user" | Resolved: FR17.1, FR17.2 |
| RQ-14 | FR18 | Ambiguous | "Authorized event staff" has no definition | Resolved: FR18.1 (organizer only) |
| RQ-15 | FR19 | Untestable | "Eligible user" and the effect of approval | Resolved: FR19.1–FR19.7 |
| RQ-16 | Whole document | Missing rules | No security requirements for cross-site request forgery, login attempt limits or upload types | Open: team decision |

## 5. What the baseline run showed

| Result | Findings (test cases) |
|---|---|
| Reproduced | SR-01, 03–09, 12, 14–19, 22–33, 37–39. See [test-cases.csv](../2-test-design/test-cases.csv); SR-37 was seen in the page source |
| Not reproduced | SR-13 (TC-BK-17) |
| No test yet | SR-02, 10, 11, 20, 21, 34, 35, 36. SR-19: only the double submission was tested |

## 6. Next actions

1. Each owner checks the findings for their features.
2. The team decides RQ-02 and RQ-16.
3. Log the reproduced findings in the defect register.
