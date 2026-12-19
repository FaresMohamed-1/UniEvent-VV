# Test plan

## 1. Objectives

- Check the six core features against the [requirements](requirements.md).
- Find and record defects, with evidence and severity.
- Give a justified go/no-go release recommendation.

## 2. Scope

| Feature | Requirements |
|---|---|
| F1 Authentication and roles | FR1–FR6 |
| F2 Event discovery | FR7–FR9 (core details only) |
| F3 Booking and seats | FR11, FR12, FR16 |
| F4 Cart and payment | FR13–FR15 (event tickets only) |
| F5 Tickets and verification | FR17, FR18 |
| F6 Refunds | FR19 |

Test types: static, black-box, white-box, component, integration, system, acceptance, regression and performance.

## 3. Exclusions

| Excluded | Reason |
|---|---|
| Online-event handling (FR10) | Limited time; physical events cover the core journey |
| Merchandise, loyalty, notifications, comments (FR20–FR24) | Not needed to book and use a ticket |
| Organizer management, speakers, sponsors, volunteers (FR25–FR32) | Large separate area; test events are seeded directly |
| Administration, transport, reports, certificates (FR33–FR37) | Outside the core journey; only admin refund decisions are tested |
| Real payment gateway and email delivery | The application simulates both |
| Cross-browser and mobile layout | Chromium only; limited time |

Excluded features remain untested risk and are reported as such at completion.

## 4. Environment

| Item | Value |
|---|---|
| Operating system | Windows 11 (CI runner to be chosen in Phase 9) |
| Language | Python 3.14.2 |
| Application | Flask 3.1.2, Werkzeug 3.1.5, SQLite |
| Browser | Chromium through Playwright |
| Test data | A fresh temporary database per test, built by `tests/seed.py` |
| Performance | Local machine only, never a shared or public server |

## 5. Tools

| Purpose | Tool |
|---|---|
| Component and integration tests | pytest, Flask test client |
| System and acceptance tests | pytest with Playwright |
| BDD scenarios | pytest-bdd |
| Coverage | coverage, pytest-cov (statement and branch) |
| Static analysis | Ruff, Bandit |
| Performance | Locust |
| Version control and CI | Git, GitHub, GitHub Actions |

## 6. Responsibilities

| Member | Features | Other duties |
|---|---|---|
| Fares Mohamed (320230200) | F1, F6 | Repository, test plan, performance |
| Mohab Ahmed (320230176) | F3, F4 | Test data, static analysis, CI |
| Judy Zaghloul (320230058) | F2, F5 | Acceptance and BDD, TDD feature, traceability |

Each member writes tests for their own features, logs the defects they find and writes their own reflection.

## 7. Schedule

Phases run in this order. Dates are not yet set. Who did which task is in [Task-division.md](../../Verfication%20and%20Validation%20Project/Task-division.md).

| Order | Phase | Needs first |
|---|---|---|
| 1 | Setup | — |
| 2 | Requirements and planning | Setup |
| 3 | Static testing | Requirements |
| 4 | Acceptance criteria for the new feature | Requirements |
| 5 | Black-box test design | Agreed requirements |
| 6 | Automation and baseline run | Test design |
| 7 | White-box testing | Baseline run |
| 8 | Defect logging | Starts with the baseline run |
| 9 | TDD feature, fixes, regression | Baseline results saved |
| 10 | CI | Test command exists; extended as tests are added |
| 11 | Performance | Stable version after fixes |
| 12 | Completion report | Everything above |

## 8. Entry criteria

| To start | Condition |
|---|---|
| Test design | (P) rules in the requirements are agreed (done 2026-12-13) |
| Test execution | App installs from `requirements-dev.txt`, test database builds, baseline is tagged |
| Fixing defects | Baseline results are saved and the defect is logged |
| Performance runs | Acceptance criteria are committed and functional tests of the measured pages pass |

## 9. Exit criteria

- Every in-scope requirement has at least one executed test in the traceability matrix.
- At least 10 component, 5 integration, 5 system and 3 acceptance tests are automated.
- The two white-box functions reach at least 90% statement and 80% branch coverage, or each gap is explained.
- Every failure is linked to a defect or corrected as a test error.
- Fixed defects pass confirmation testing and affected tests pass regression.
- Performance results at three load levels are reported against their criteria.

**Release decision**

| Decision | Condition |
|---|---|
| Go | No open Critical or High defect, and all acceptance tests pass |
| No-go | Any open Critical or High defect, or a core journey cannot be completed |

**Defect severity**

| Severity | Meaning |
|---|---|
| Critical | Security breach, money or data loss, or a core journey is blocked for everyone |
| High | A core feature gives a wrong result and has no workaround |
| Medium | Wrong behaviour with a workaround |
| Low | Cosmetic or wording problem |
