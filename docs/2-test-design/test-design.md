# Black-box test design

Every case here is derived from [requirements.md](../1-planning-and-review/requirements.md). The cases are listed in [test-cases.csv](test-cases.csv).

**Honesty note:** the person who prepared this design had already read the source code (during setup and static testing). Inputs and expected results come from the requirements, but that knowledge may have influenced which cases were chosen, for example the extra cases about how booking requests are sent.

**Test levels:** password, ticket quantity and cart total rules live inside the web routes, with no separate function to isolate. Their cases run as integration tests, not component tests.

## 1. Equivalence partitioning

### Password (FR2.1, FR2.2)

| Partition | Valid? | Representative | Case |
|---|---|---|---|
| At least 8 characters with all four character types | Valid | `Passw0rd!` | TC-PW-01 |
| Fewer than 8 characters | Invalid | `Pa1!` | TC-PW-02 |
| No uppercase letter | Invalid | `passw0rd!` | TC-PW-03 |
| No lowercase letter | Invalid | `PASSW0RD!` | TC-PW-04 |
| No digit | Invalid | `Password!` | TC-PW-05 |
| No special character | Invalid | `Passw0rdd` | TC-PW-06 |
| Empty | Invalid | | TC-PW-07 |

Each invalid value breaks one rule only, so a rejection points to that rule.

### Promo code (FR14)

| Partition | Valid? | Representative | Case |
|---|---|---|---|
| Known and not expired | Valid | `SAVE10` | TC-PR-01 |
| Known but expired | Invalid | `OLD20` | TC-PR-02 |
| Unknown | Invalid | `NOPE` | TC-PR-03 |
| Empty | No code | | TC-PR-04 |

### Email (FR1.2, FR2.3)

| Partition | Valid? | Representative | Case |
|---|---|---|---|
| Well formed and new | Valid | `new.user@test.local` | TC-EM-01 |
| No `@` | Invalid | `new.user.test.local` | TC-EM-02 |
| No domain | Invalid | `new.user@` | TC-EM-03 |
| Empty | Invalid | | TC-EM-04 |
| Already registered | Invalid | `student@test.local` | TC-EM-05 |
| Already registered, different case | Invalid | `STUDENT@TEST.LOCAL` | TC-EM-06 |

## 2. Boundary value analysis

| Input | Boundary | Values tested | Expected | Cases |
|---|---|---|---|---|
| Password length | Minimum 8 | 7, 8, 9 | No, yes, yes | TC-PW-08 to 10 |
| Days before event (refund) | Minimum 3 | 2, 3, 4 | No, yes, yes | TC-RF-01 to 03 |
| Ticket quantity, 5 available | 1 to 5 | 0, 1, 5, 6 | No, yes, yes, no | TC-BK-01 to 04 |
| Promo expiry date | End of expiry day | yesterday, today, tomorrow | No, yes, yes | TC-PR-05 to 07 |
| Card number length | Exactly 16 | 15, 16, 17 | No, yes, no | TC-PY-03 to 05 |
| Reset token age | 60 minutes | 59, 61 | Yes, no | TC-AU-18, 19 |
| Events per page | 15 | 15, 16, page past the end | 15; 15 + 1; none | TC-EV-06 to 08 |

The first two rows satisfy the brief's "two bounded inputs". Token age is tested at 59 and 61 minutes because an exact 60-minute instant cannot be timed reliably.

## 3. Decision table: refund request (FR19.1 to FR19.4)

A dash means the value does not change the outcome.

| Condition | R1 | R2 | R3 | R4 | R5 |
|---|---|---|---|---|---|
| C1 User owns the booking | No | Yes | Yes | Yes | Yes |
| C2 Booking is not cancelled | - | No | Yes | Yes | Yes |
| C3 Event is at least 3 days away | - | - | No | Yes | Yes |
| C4 No request is already Pending | - | - | - | No | Yes |
| **Action: accept the request** | No | No | No | No | **Yes** |
| Case | TC-DT-01 | TC-DT-02 | TC-DT-03 | TC-DT-04 | TC-DT-05 |

The five rules cover all 16 combinations (8 + 4 + 2 + 1 + 1).

## 4. State transition: refund request (FR19)

```mermaid
stateDiagram-v2
    [*] --> NoRequest
    NoRequest --> Pending: submit
    Pending --> Approved: approve
    Pending --> Rejected: reject
    Rejected --> Pending: submit again
    Approved --> [*]
```

"Submit again" creates a new request; the rejected one stays Rejected.

| State \ Event | Submit | Approve | Reject |
|---|---|---|---|
| No request | Pending (TC-ST-01) | Refused (TC-ST-05) | Refused (TC-ST-06) |
| Pending | Refused (TC-ST-07) | Approved (TC-ST-02) | Rejected (TC-ST-03) |
| Approved | Refused (TC-ST-08) | Refused (TC-ST-09) | Refused (TC-ST-10) |
| Rejected | Pending (TC-ST-04) | Refused (TC-ST-11) | Refused (TC-ST-12) |

All 4 valid and 8 invalid transitions have a case.
