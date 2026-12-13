# Defects: summary and root causes

The full register is [defects.csv](defects.csv), with a formatted copy in [defect-register.xlsx](defect-register.xlsx).

| Severity | Open |
|---|---|
| Critical | 6 |
| High | 10 |
| Medium | 10 |
| Low | 7 |
| **Total** | **33** |

Every failing test case is linked to a defect. Severity uses the scale in the [test plan](test-plan.md). Static findings that no test reproduced stay in [static-review.md](static-review.md) and are not counted here.

**Current release position: No-go** (open Critical and High defects).

The causes below come from reading the code. The "why it was not caught" lines are likely explanations: we have only one commit of the app, not its development history.

## 1. One seat can be sold twice (BR_SeatSelection_Booking_001)

| | |
|---|---|
| **Failure** | A booked seat, another event's seat or a repeated seat is accepted (TC-BK-14, 15, 16) |
| **Direct cause** | With `seat_ids`, `create_booking_with_details` inserts tickets and marks seats without reading their status or event |
| **Why the check is skipped** | Checkout calls `check_seat_availability` only for quantity selections; for chosen seats that data is empty |
| **Root cause** | Seat selection was added as a second path, and the rules of the first path were not moved to a place both paths use. The server trusts that the seat map only offers free seats |
| **Fix** | Inside the booking transaction, update each seat only where it is Available, belongs to the event and was not already listed; refuse the booking otherwise |
| **Prevention** | Keep booking rules in one function; test every rule on both selection paths and by direct request; add a unique constraint on `TICKET.Seat_ID` for valid tickets |

## 2. Anyone logged in can read any ticket (BR_ViewTickets_Ticketing_002)

| | |
|---|---|
| **Failure** | Changing the number in `/tickets/booking/<id>` shows another student's ticket codes (TC-TK-02) |
| **Direct cause** | `view_booking_tickets` checks that the user is logged in, not that the booking is theirs |
| **Why** | The ownership check is written by hand inside `view_invoice` and was not repeated in the ticket route |
| **Root cause** | No shared authorisation rule for records that belong to a user |
| **Fix** | One helper that checks booking ownership, used by the ticket, invoice and refund routes |
| **Prevention** | For each route that takes a record ID, add a test where another user asks for it |

## 3. Passwords are stored as typed (BR_PasswordStorage_Auth_005)

| | |
|---|---|
| **Failure** | Passwords are readable in the database (TC-AU-21). A related defect: passwords can never be changed (TC-AU-10, 13) |
| **Direct cause** | Registration and reset save the raw text; login compares raw text |
| **Why the second failure** | Change password uses `check_password_hash` on a value that is not a hash, so it always fails |
| **Root cause** | Password handling is spread over several routes with two different methods and no single function |
| **Fix** | One pair of functions to store and verify passwords, used by register, login, reset and change; convert existing rows |
| **Prevention** | A test that reads the stored value, and a register, change and log in journey in the automated suite |
