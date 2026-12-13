# UniEvent: verification and validation

CSC 411 term project. We test UniEvent, a university event and ticketing web application (Flask + SQLite), as an independent testing team.

**Version under test:** Git tag `baseline-v1.0`.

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

Tests are grouped by level in `tests/`. Many fail on the baseline: they record real faults. See [evidence/baseline](evidence/baseline), the status column in [docs/test-cases.csv](docs/test-cases.csv), the [defect summary](docs/defect-analysis.md) and the [coverage report](docs/coverage.md).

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
| Task plan | [TASKS.md](Verfication%20and%20Validation%20Project/TASKS.md) |
