# Risk register

Likelihood (L) and impact (I) are scored 1 (low) to 5 (high). Score = L × I. Priority: **High** 15–25, **Medium** 8–14, **Low** 1–7. Scores are estimates made before testing.

| ID | Risk | L | I | Score | Priority | Testing response | Planned test | Req. |
|---|---|---|---|---|---|---|---|---|
| R1 | The same seat is booked twice | 4 | 5 | 20 | High | Integration tests and a concurrent-booking check | PT1 Book a taken seat; PT2 two bookings at once | FR12.2 |
| R2 | A user opens another role's pages or gains Admin | 3 | 5 | 15 | High | Test every role against protected pages and registration | PT3 Role and page matrix | FR1.3, FR4 |
| R3 | Passwords are exposed or account access breaks | 3 | 5 | 15 | High | Component and system tests of register, change, reset | PT4 Password lifecycle journey | FR2, FR3, FR5, FR6 |
| R4 | Payment card data is stored or exposed | 3 | 5 | 15 | High | Inspect the database after payment; Bandit; code review | PT5 No sensitive card data saved | FR15.4 |
| R5 | A user sees another user's booking, invoice or ticket | 3 | 5 | 15 | High | Request another user's records | PT6 Cross-user access | FR17.2 |
| R6 | A ticket is used more than once | 4 | 4 | 16 | High | State tests on the ticket | PT7 Verify the same code twice | FR18 |
| R7 | A refund leaves seats, tickets or payment in the wrong state | 4 | 4 | 16 | High | Decision table and state-transition tests | PT8 Approve and reject a refund | FR19 |
| R8 | An ineligible refund is accepted | 3 | 4 | 12 | Medium | Boundary and decision-table tests | PT9 Refund rules at 2, 3, 4 days | FR19.1–19.4 |
| R9 | Totals or discounts are wrong | 3 | 4 | 12 | Medium | Component tests with expiry boundaries | PT10 Promo and total calculation | FR13.2, FR14 |
| R10 | A failure leaves a half-saved booking | 2 | 5 | 10 | Medium | Force a failure inside booking | PT11 Rollback check | FR16.4 |
| R11 | More seats are sold than exist | 3 | 5 | 15 | High | Boundary tests on quantity | PT12 Quantity 0, 1, max, max+1 | FR12.1 |
| R12 | Search or filter hides or wrongly shows events | 2 | 3 | 6 | Low | Black-box tests on seeded events | PT13 Search, filter, pagination | FR7, FR8 |
| R13 | Pages are slow or fail under load | 2 | 3 | 6 | Low | Locust at 1, 10 and 30 users | PT14 Load experiment | — |
| R14 | Tests damage real data or depend on each other | 2 | 4 | 8 | Medium | Temporary database per test | `tests/test_environment.py` (in place) | — |
| R15 | A new database is complete only if setup runs twice, so features could fail on another kind of install | 2 | 4 | 8 | Medium | Set up once on an empty folder and check the columns | PT15 Fresh-install check | FR6 |
| R16 | The team runs out of time before all required evidence exists | 3 | 4 | 12 | Medium | Core scope only; follow the phase order; keep evidence as work happens | Review at the end of each phase | — |
