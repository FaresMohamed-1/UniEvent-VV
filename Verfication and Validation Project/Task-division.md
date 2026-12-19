# Task division

UniEvent project, CSC 411 Software Verification and Validation.

| Name | ID | Modules |
|---|---|---|
| Fares Mohamed | 320230200 | 1. Authentication, 6. Refunds |
| Mohab Ahmed | 320230176 | 3. Booking, 4. Cart and payment |
| Judy Zaghloul | 320230058 | 2. Events, 5. Tickets |

**Owner** means the person responsible for that module or task.

## Tasks by module

### Module 1: Authentication (register, login, roles, password)

**Owner: Fares Mohamed**

| Task | Status |
|---|---|
| Static testing (code review) | Done |
| Black-box tests: password and email | Done |
| Component, integration and system tests | Done |
| Log the bugs | Done |
| Fix the serious bugs: plain-text passwords, admin sign-up, reset link shown on screen, change password | Done |
| Smaller bugs: reset password rules, email and name checks, duplicate email, error message | Still open |

### Module 2: Events (list, search, filter, details)

**Owner: Judy Zaghloul**

| Task | Status |
|---|---|
| Static testing (code review) | Done |
| Black-box tests: search, filter and pages | Done |
| Integration and system tests | Done |
| Log the bugs | Done |
| Smaller bugs: search, last page, missing event, past events shown as trending | Still open |

### Module 3: Booking (seats and tickets quantity)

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

### Module 4: Cart and payment (cart, promo code, card payment)

**Owner: Mohab Ahmed**

| Task | Status |
|---|---|
| Static testing (code review) | Done |
| Black-box tests: promo codes | Done |
| Component, integration and system tests | Done |
| Log the bugs | Done |
| Fix all logged bugs: card data saved, card checks, failed payment, promo codes | Done |

### Module 5: Tickets (tickets, QR code, check-in)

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

### Module 6: Refunds (request, approve, reject)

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

## Tasks for the whole project

| Task | Owner | Status |
|---|---|---|
| Set up the GitHub repository | Fares Mohamed | Done |
| Test data and test database | Mohab Ahmed | Done |
| Write the requirements and risk list | All | Done |
| System description and README | Judy Zaghloul | Done |
| Test plan | Fares Mohamed | Done |
| Run the code checking tools (Ruff and Bandit) | Mohab Ahmed | Done |
| Table linking requirements, tests and bugs | Judy Zaghloul | Done |
| Root causes of the worst bugs | Fares Mohamed | Done |
| Automatic testing on GitHub (CI) | Mohab Ahmed | Done |
| Speed test (performance) | Fares Mohamed | Done |
| Final report: No-go | All | Done |

## Still to do

| Task | Owner |
|---|---|
| Get the instructor's approval | Fares Mohamed |
| Add the team to the GitHub repository | Fares Mohamed |
| Retest the fixed bugs (someone who did not fix them) | All |
| Write a one-page reflection | Each student |
