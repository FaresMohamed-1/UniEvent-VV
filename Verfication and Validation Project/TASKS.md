# UniEvent V&V: step-by-step task plan

CSC 411 term project. System under test: UniEvent (Flask + SQLite).

**Team:** Fares Mohamed (FM, 320230200), Mohab Ahmed (MA, 320230176), Judy Zaghloul (JZ, 320230058).

Work through the phases in order. Tick a step only when its **Done when** line is true. Owners are a proposed split; change them as a team.

**Goal:** a tested, evidence-based go/no-go decision on UniEvent's core features.

---

## Scope (core features only)

Requirement numbers are the ones in your *UniEvent System Description*.

| ID | Feature | Requirements | Module | Owner |
|---|---|---|---|---|
| F1 | Registration, login, roles, password | FR1–FR6 | Authentication | FM |
| F2 | Event listing, search, filter, details | FR7–FR9 | Events | JZ |
| F3 | Seat selection and capacity | FR11, FR12, FR16 | Booking | MA |
| F4 | Cart, promo code, payment | FR13–FR15 | Checkout | MA |
| F5 | Tickets, QR, verification | FR17, FR18 | Ticketing | JZ |
| F6 | Refund request and approval | FR19 | Refunds | FM |

**Module chain for the architecture diagram:** Authentication → Events → Booking → Checkout → Ticketing → Refunds.

**Excluded:** online-event handling (FR10), merchandise, loyalty, notifications, comments, speakers, sponsors, volunteers, transport, certificates, analytics and reports (FR20–FR37). Transport and merchandise items in the cart (part of FR13) are also excluded. Write these exclusions and the reason (limited time, lower risk) in the test plan.

---

## Two rules before you start

1. **Black-box tests come from requirements, not code.** Write the Phase 4 tables from the agreed expected behaviour. Some code has already been read (see the appendix), so keep that list out of the test design and say so honestly in the report.
2. **Do not fix anything until it has been tested and logged.** The failing result is your evidence.

---

## Phase 0: Setup

| # | Task | Owner | Done when |
|---|---|---|---|
| 0.1 | Confirm the instructor approved the system, scope and requirements. Send the narrowed scope above if not. | FM | Approval received |
| 0.2 | Create one Git repository for the project folder and push it to GitHub. Add all three members. | FM | Everyone can clone and push (repo pushed; adding Mohab and Judy is still pending) |
| ✅ 0.3 | Before the first commit, ignore `unievent.db`, `__pycache__/`, `tmp/`, and uploaded CVs and profile pictures in `static/uploads/`. | FM | No personal data or database in history |
| ✅ 0.4 | Add `requirements.txt` with pinned versions. | MA | A fresh virtual environment installs and runs the app |
| ✅ 0.5 | Install the tools: pytest, pytest-cov, pytest-bdd, Playwright, Ruff, Bandit, Locust. | All | Each tool prints its version |
| ✅ 0.6 | Make test data resettable: tests use a temporary database (override `database.DB_NAME`) seeded with known users, events, seats and promo codes. | MA | Two runs in a row give the same result and `unievent.db` is unchanged |
| ✅ 0.7 | Tag the untouched version `baseline-v1.0`. | FM | Tag is on GitHub |

## Phase 1: Requirements and planning

| # | Task | Owner | Done when |
|---|---|---|---|
| ✅ 1.1 | Rewrite FR1–FR9 and FR11–FR19 so each is testable, with exact expected behaviour. | All | Every in-scope requirement has a pass/fail rule |
| ✅ 1.2 | Decide the bounded values and rules (proposals below) and record them. | All | Agreed and written down |
| ✅ 1.3 | Draw the architecture diagram showing the data passed between modules. | JZ | Diagram committed |
| ✅ 1.4 | Write the system description and README (version, setup, test command, members, contributions). | JZ | A teammate can set up from the README alone |
| ✅ 1.5 | Write the test plan: objectives, scope, exclusions, environment, tools, responsibilities, schedule, entry and exit criteria. | FM | All nine headings filled |
| ✅ 1.6 | Write the risk register: at least 10 risks with likelihood, impact, priority and testing response. | All | 10+ rows, each linked to a planned test |

**Proposed expected behaviour for 1.2** (your requirements do not state these numbers):

- Password: at least 8 characters with uppercase, lowercase, digit and special character, on register, reset and change.
- Ticket quantity: from 1 up to the number of seats still available.
- Refund: allowed only if the booking belongs to the user, is not cancelled, the event is at least 3 days away, and no request is already open.
- Promo code: valid through the end of its expiry date.
- Ticket: can be used once; a used or cancelled ticket is rejected.
- Public registration: Student or Organizer only, never Admin.

**Starter risks for 1.6:** double-booked seat; overselling capacity; unauthorised role access; Admin self-registration; plain-text passwords; stored card data; wrong discount or total; ticket reused at the door; refund that does not release the seat; half-saved booking after a failure; slow pages under load; tests damaging real data.

## Phase 2: Static testing

| # | Task | Owner | Done when |
|---|---|---|---|
| ✅ 2.1 | Review the requirements for ambiguity, contradiction and missing rules. Record finding, location, explanation, resolution. | All (own features) | Findings table committed |
| ✅ 2.2 | Run Ruff and Bandit on `app.py` and `database.py`. Save the raw output. | MA | Output files committed |
| ✅ 2.3 | Sort warnings into genuine and irrelevant, with a reason for each. | MA | Every warning (or warning group) classified |
| ✅ 2.4 | Do a manual code review of the in-scope functions. | All | Findings added to the table |

## Phase 3: Acceptance criteria (before any new code)

| # | Task | Owner | Done when |
|---|---|---|---|
| ✅ 3.1 | Pick the TDD feature. Proposed: **ticket check-in** (mark a ticket Used and refuse it the second time). | All | Feature agreed |
| ✅ 3.2 | Write at least 3 ATDD acceptance cases: valid ticket accepted; used ticket rejected; cancelled or unknown ticket rejected. | JZ | Committed before implementation |
| ✅ 3.3 | Write 3 Given–When–Then scenarios as `.feature` files. | JZ | Committed before implementation |

## Phase 4: Black-box test design

| # | Task | Owner | Done when |
|---|---|---|---|
| ✅ 4.1 | Equivalence partitioning on two or more inputs: password, promo code (and email). | FM | Every partition has a test case and expected result |
| ✅ 4.2 | Boundary value analysis on two bounded inputs: password length (7, 8, 9) and refund days before event (2, 3, 4). Add ticket quantity (0, 1, available, available + 1). | MA | Every boundary value justified |
| ✅ 4.3 | Decision table for refund eligibility (ownership, booking status, days left, open request). | FM | Every feasible rule has a test |
| ✅ 4.4 | State model for refunds: No request → Pending → Approved or Rejected. Cover valid and invalid transitions (for example Approved → Rejected). | FM | Diagram plus one test per transition |
| ✅ 4.5 | Write the test case sheet: ID, requirement, technique, inputs, expected, actual, status. | All | Actual and status left blank until run |
| ✅ 4.6 | Start the traceability matrix: requirement → test IDs. | JZ | No in-scope requirement without a test |

## Phase 5: Automate and run the baseline

Minimums are from the brief. Aim slightly higher. Each parameterized case counts as one test.

| # | Task | Minimum | Target | Owner | Done when |
|---|---|---|---|---|---|
| ✅ 5.1 | Component tests: password rules, promo validation and total, seat availability, refund eligibility. | 10 | 15 | All | Run without starting the app |
| ✅ 5.2 | Integration tests (Flask test client + temporary database): login with roles, cart to booking, payment status, ticket creation, refund approval. | 5 | 8 | All | Database state is asserted, not only the page |
| ✅ 5.3 | System tests (Playwright on the running app): discovery, register and login, seat to ticket, payment at event, refund. | 5 | 6 | All | Full journeys pass or fail with screenshots |
| ✅ 5.4 | Acceptance tests: student books a seat; student requests a refund; admin processes it; organizer checks a ticket. | 3 | 4 | JZ | Each maps to numbered requirements |
| ✅ 5.5 | One command runs the whole functional suite (for example `pytest`). | | | MA | Works on a clean clone |
| ✅ 5.6 | Run everything against `baseline-v1.0`. Save logs. Fill in actual results. | | | All | Logs committed |

## Phase 6: White-box testing

| # | Task | Owner | Done when |
|---|---|---|---|
| ✅ 6.1 | Select two functions: `create_booking_with_details` and `create_refund_request` (both in `database.py`). | MA, FM | Choice recorded with reason |
| ✅ 6.2 | Measure initial statement and branch coverage (`--cov-branch`) using only the tests for those functions. | MA, FM | Initial report saved |
| ✅ 6.3 | Identify uncovered branches and add tests. | MA, FM | New tests committed |
| ✅ 6.4 | Measure again and explain every remaining gap. | MA, FM | Before and after reports plus explanation |

## Phase 7: Defects (start logging at 5.6)

| # | Task | Owner | Done when |
|---|---|---|---|
| ✅ 7.1 | Log every genuine defect: ID, requirement or test, environment, steps, expected, actual, severity, status, evidence. | Finder | Every failing test is linked to a defect or a test error |
| ✅ 7.2 | Root-cause analysis for up to 3 serious defects. | FM | Cause and prevention written |

## Phase 8: TDD feature, then fixes

| # | Task | Owner | Done when |
|---|---|---|---|
| ✅ 8.1 | Build ticket check-in with at least 3 red–green–refactor cycles. Commit each step separately (`red:`, `green:`, `refactor:`). | JZ | Git history shows the cycles in order |
| ✅ 8.2 | Run the ATDD and BDD scenarios. | JZ | All pass |
| ✅ 8.3 | Fix the most serious defects, one commit per defect with its ID. | All | Fixes committed |
| ✅ 8.4 | Confirmation testing: rerun the test that found each fixed defect. | Fixer | Result recorded in the defect register |
| ✅ 8.5 | Regression testing: rerun affected component, integration, system and acceptance tests. | All | Logs committed |

## Phase 9: CI

| # | Task | Owner | Done when |
|---|---|---|---|
| ✅ 9.1 | GitHub Actions on every push: install → static analysis → component → integration → system → acceptance. Stop when a required stage fails. | MA | Pipeline runs |
| ✅ 9.2 | Mark tests for defects you will not fix as expected failures (`xfail(strict=True)`) with the defect ID. | MA | Pipeline can pass without hiding anything |
| ✅ 9.3 | Capture one successful run. | MA | Screenshot or link saved |
| ✅ 9.4 | Break something on a separate branch, push, and capture the failing run. | MA | Screenshot or link saved |

Set up a basic version of 9.1 right after 5.5 so every later push is checked.

## Phase 10: Performance (after fixes, so the version is stable)

| # | Task | Owner | Done when |
|---|---|---|---|
| ✅ 10.1 | Define criteria **before** running. Proposed: p95 under 500 ms and error rate under 1% at 30 users. | All | Committed before the first run |
| ✅ 10.2 | Write a Locust script: home and search, event details, login, booking. | FM | Script committed |
| ✅ 10.3 | Run 1, 10 and 30 users against your own machine, 3 runs each, same conditions, reset data between runs. | FM | 9 raw result files |
| ✅ 10.4 | Report p95, throughput, error rate, request count, a comparison chart, and whether criteria were met. | FM | Report committed |
| ✅ 10.5 | Check concurrent booking of the same seat. | MA | Result recorded, defect logged if both succeed |

## Phase 11: Completion and submission

| # | Task | Owner | Done when |
|---|---|---|---|
| ✅ 11.1 | Finish traceability: requirement → test → result → defect. | JZ | No empty cells without an explanation |
| ✅ 11.2 | Completion report: execution summary, coverage, open risks, limitations, go/no-go with reasons, retrospective. | All | Recommendation agreed |
| 11.3 | Each student writes a one-page reflection with links to their own work. | Each | 3 reflections |
| ✅ 11.4 | Check the submission list below. Test the README on a clean machine. | All | Every item present |

### Submission checklist

- [x] README and source: version, setup, dependencies, test command, members, contributions
- [x] Test plan, risk register, numbered requirements, architecture
- [x] Review findings and static analysis output
- [x] EP/BVA tables, decision table, state model, test cases, traceability matrix
- [x] Test source by level, execution logs, initial and final coverage reports
- [x] TDD Git history, ATDD cases, BDD scenarios
- [x] Workload script, raw measurements, chart, interpretation
- [x] Defect register, reproduction evidence, root causes, confirmation and regression results
- [x] CI configuration, successful run, controlled failing run
- [x] Completion report with recommendation and retrospective
- [ ] Three individual reflections (each student writes their own)

---

## Suggested repository layout

```
docs/        test plan, risks, requirements, review, test design, defects, completion, reflections
tests/       component/  integration/  system/  acceptance/  bdd/
performance/ locustfile.py, raw results, chart
evidence/    logs, coverage, screenshots, CI runs
.github/workflows/ci.yml
README.md  requirements.txt
```

---

## Appendix: suspected defects from an early code read

Not yet executed, so these are **not** defects until a test reproduces them. Do not use this list to design the Phase 4 tests; check it afterwards.

| Area | Suspicion |
|---|---|
| Password change | Change-password expects a hashed password but login compares plain text |
| Registration | Admin can be chosen on the public form |
| Registration | A weak password also shows "Email already registered" |
| Passwords | Stored as plain text at registration |
| Booking | Selecting a specific seat does not check it is still free |
| Payment | Card number, security code and PIN are saved as plain text |
| Ticket check | Page needs no login, never marks a ticket used, and does not check ticket status |
| Refund | No duplicate-request check; approval does not release seats or cancel tickets |
| Refund | A processed request can be processed again |
| Promo | Code may be treated as expired during its last valid day |
