# UniEvent: verification and validation

CSC 411 term project. We test UniEvent, a university event and ticketing web application (Flask + SQLite), as an independent testing team.

**Versions tested:** the application as received (Git tag `baseline-v1.0`), then the fixed version on `main`.

**Result:** No-go for release. See the [completion report](docs/completion-report.md).

## Team and contributions

| Member | ID | Assigned features |
|---|---|---|
| Fares Mohamed | 320230200 | Authentication, refunds |
| Mohab Ahmed | 320230176 | Booking, cart and payment |
| Judy Zaghloul | 320230058 | Event discovery, tickets |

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
