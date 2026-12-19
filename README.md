# UniEvent: verification and validation

CSC 411 term project. We test UniEvent, a university event and ticketing web application (Flask + SQLite), as an independent testing team.

**Versions tested:** the application as received (Git tag `baseline-v1.0`), then the fixed version on `main`.

**Result:** No-go for release. See the [completion report](docs/completion-report.md).

## Task division

| Name | ID | Modules |
|---|---|---|
| Fares Mohamed | 320230200 | 1. Authentication, 6. Refunds |
| Mohab Ahmed | 320230176 | 3. Booking, 4. Cart and payment |
| Judy Zaghloul | 320230058 | 2. Events, 5. Tickets |

**Owner** means the person responsible for that module or task.

### Tasks by module

#### Module 1: Authentication (register, login, roles, password)

**Owner: Fares Mohamed**

| Task | Status |
|---|---|
| Static testing (code review) | Done |
| Black-box tests: password and email | Done |
| Component, integration and system tests | Done |
| Log the bugs | Done |
| Fix the serious bugs: plain-text passwords, admin sign-up, reset link shown on screen, change password | Done |
| Smaller bugs: reset password rules, email and name checks, duplicate email, error message | Still open |

#### Module 2: Events (list, search, filter, details)

**Owner: Judy Zaghloul**

| Task | Status |
|---|---|
| Static testing (code review) | Done |
| Black-box tests: search, filter and pages | Done |
| Integration and system tests | Done |
| Log the bugs | Done |
| Smaller bugs: search, last page, missing event, past events shown as trending | Still open |

#### Module 3: Booking (seats and tickets quantity)

**Owner: Mohab Ahmed**

| Task | Status |
|---|---|
| Static testing (code review) | Done |
| Black-box tests: ticket quantity limits | Done |
| White-box tests: booking function | Done |
| Component, integration and system tests | Done |
| Check two students booking the same seat | Done |
| Log the bugs | Done |
| Fix the serious bugs: seat booked twice, booking closed events | Done |
| Smaller bugs: organizers can book, double submit, bad quantity, empty booking | Still open |

#### Module 4: Cart and payment (cart, promo code, card payment)

**Owner: Mohab Ahmed**

| Task | Status |
|---|---|
| Static testing (code review) | Done |
| Black-box tests: promo codes | Done |
| Component, integration and system tests | Done |
| Log the bugs | Done |
| Fix all logged bugs: card data saved, card checks, failed payment, promo codes | Done |

#### Module 5: Tickets (tickets, QR code, check-in)

**Owner: Judy Zaghloul**

| Task | Status |
|---|---|
| Static testing (code review) | Done |
| Acceptance criteria and BDD scenarios | Done |
| Build ticket check-in using TDD | Done |
| Integration, system and acceptance tests | Done |
| Log the bugs | Done |
| Fix the serious bugs: seeing other students' tickets, who can check in | Done |
| Smaller bug: QR code comes from an outside website | Still open |

#### Module 6: Refunds (request, approve, reject)

**Owner: Fares Mohamed**

| Task | Status |
|---|---|
| Static testing (code review) | Done |
| Black-box tests: decision table, state diagram, 3-day limit | Done |
| White-box tests: refund request function | Done |
| Component, integration and system tests | Done |
| Log the bugs | Done |
| Fix the serious bugs: seats not freed, unpaid marked refunded, decision changed twice | Done |
| Smaller bugs: 3-day limit, two open requests | Still open |

These are assignments. Actual contributions are recorded in the Git history and each member's reflection.

## Setup (Windows PowerShell)

You need Git and Python 3.14.

```powershell
git clone https://github.com/FaresMohamed-1/UniEvent-VV.git
cd UniEvent-VV
python -m venv .venv
.venv\Scripts\python -m pip install -r requirements-dev.txt
.venv\Scripts\python -m playwright install chromium
```

## Run the application

```powershell
.venv\Scripts\python app.py
```

Open http://127.0.0.1:5000. The first run creates `unievent.db` with demo data (see `seed_db` in `database.py` for the demo accounts). Press Ctrl+C to stop.

This runs Flask in debug mode. Keep it on your own machine.

## Run the tests

```powershell
.venv\Scripts\python -m pytest
```

Tests use their own temporary database and do not change `unievent.db`. To build a test database by hand:

```powershell
.venv\Scripts\python -m tests.seed test.db
```

Tests are grouped by level in `tests/`. Tests for the open Medium and Low defects still fail. Results before and after the fixes are in [docs/test-cases.csv](docs/test-cases.csv), with logs in [evidence/baseline](evidence/baseline) and [evidence/regression](evidence/regression).

## Behaviour changed by the fixes

- **Password reset:** no email is sent. The reset link appears in the terminal running the app, not on the page.
- **Older databases:** running `app.py` replaces readable passwords with hashes (users keep the same password) and erases stored card numbers (except the last four digits), security codes and PINs. This cannot be undone, so copy `unievent.db` first if you need the old values.
- **Ticket check-in:** the event's organizer logs in and opens `/verify_ticket`.

## Documents

| Document | File |
|---|---|
| System description and architecture | [docs/system-description.md](docs/system-description.md) |
| Testable requirements | [docs/requirements.md](docs/requirements.md) |
| Test plan | [docs/test-plan.md](docs/test-plan.md) |
| Risk register | [docs/risk-register.md](docs/risk-register.md) |
| Static testing findings | [docs/static-review.md](docs/static-review.md) |
| Ticket check-in acceptance criteria | [docs/acceptance-ticket-checkin.md](docs/acceptance-ticket-checkin.md) |
| Black-box test design | [docs/test-design.md](docs/test-design.md) |
| Test cases | [docs/test-cases.csv](docs/test-cases.csv) |
| Traceability matrix | [docs/traceability.md](docs/traceability.md) |
| White-box coverage | [docs/coverage.md](docs/coverage.md) |
| Defect summary and root causes | [docs/defect-analysis.md](docs/defect-analysis.md) |
| TDD cycles | [docs/tdd.md](docs/tdd.md) |
| Continuous integration and run evidence | [docs/ci.md](docs/ci.md) |
| Performance criteria | [docs/performance-plan.md](docs/performance-plan.md) |
| Performance report | [docs/performance-report.md](docs/performance-report.md) |
| Completion report | [docs/completion-report.md](docs/completion-report.md) |
| Task division | [Task-division.md](Verfication%20and%20Validation%20Project/Task-division.md) |
