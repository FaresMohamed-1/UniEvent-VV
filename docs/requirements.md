# UniEvent testable requirements (in scope)

**Status: agreed. Fares Mohamed accepted the rules marked (P) for the team on 2026-12-13.**

FR numbers match the *UniEvent System Description*. These rules state what the system **should** do. A test fails if the system behaves differently.

- **(D)** stated in the system description.
- **(P)** not stated in the description; added by the team and accepted as expected behaviour.

Honesty note: part of the code had been read before these rules were written, so some (P) values may be influenced by the implementation. They were accepted as expected behaviour before any test was designed or run.

## F1. Authentication and user management

| ID | Expected behaviour | Source |
|---|---|---|
| FR1.1 | A visitor can register with first name, last name, email and password. | D |
| FR1.2 | Empty fields and badly formed email addresses are rejected and no account is created. | P |
| FR1.3 | Public registration offers Student and Organizer only. A request for Admin is refused. | P |
| FR2.1 | A password needs at least 8 characters. | P (description says "minimum length") |
| FR2.2 | A password needs an uppercase letter, a lowercase letter, a digit and a special character. | P (description says "complexity rules") |
| FR2.3 | A duplicate email, ignoring letter case, is rejected. | D, case rule P |
| FR2.4 | Each rejection shows only the reason that applies. | P |
| FR3.1 | A correct email and password create a session holding the user's identity and role. | D |
| FR3.2 | A wrong password or unknown email shows the same generic error and creates no session. | P |
| FR3.3 | Logout ends the session. | P |
| FR4.1 | Each role (Student, Organizer, Admin) can open only its own role pages. | D |
| FR4.2 | A visitor who is not logged in is sent to the login page for protected pages. | P |
| FR5.1 | A logged-in user can view and update their own profile, and the change persists. | D |
| FR5.2 | Changing the password needs the current password and a matching confirmation, and the new password must meet FR2.1 and FR2.2. | D, rules P |
| FR5.3 | After a change, the new password works and the old one does not. | P |
| FR6.1 | A valid reset token lets the user set a new password that meets FR2.1 and FR2.2. | D, rules P |
| FR6.2 | An unknown, used or expired token is rejected. A token expires after 60 minutes and works once. | D, limits P |
| FR6.3 | Passwords and reset links are never shown or stored in readable form to anyone but their owner. | P |

## F2. Event discovery

| ID | Expected behaviour | Source |
|---|---|---|
| FR7.1 | The landing page shows events that are Upcoming and dated today or later. Pending and Cancelled events are not shown. | D, filter P |
| FR8.1 | Text search matches event name or description, ignoring letter case. | P |
| FR8.2 | Category filtering shows only events in that category. | D |
| FR8.3 | Results show 15 events per page. A page past the end shows no events and no error. | P |
| FR9.1 | Event details show description, date, time, venue type and location. | D |
| FR9.2 | Event details show the seats still available. | D |
| FR9.3 | An event that does not exist gives a "not found" response, not a crash. | P |

The description mentions "featured" events (FR7) without defining them, so featured events are not tested separately. Speakers, sponsors, materials, comments and ratings (FR9) are out of scope.

## F3. Booking and seats

| ID | Expected behaviour | Source |
|---|---|---|
| FR11.1 | A logged-in student can choose ticket types with quantities, or individual seats. | D |
| FR11.2 | Visitors, organizers and admins cannot book. | P |
| FR11.3 | Only Upcoming events dated today or later can be booked. Past, Pending and Cancelled events are refused, however the request is sent. | P |
| FR12.1 | A quantity from 1 to the number of available seats is accepted. 0, negative, non-numeric or above availability is refused. | D, bounds P |
| FR12.2 | A booked seat cannot be booked again, however the request is sent. | D |
| FR12.3 | A refused booking changes nothing. | P |
| FR16.1 | A successful checkout creates one booking and one ticket per seat. | D |
| FR16.2 | Every ticket code is unique. | D |
| FR16.3 | Booked seats become unavailable and the sold count rises by the same number. | P |
| FR16.4 | If any step fails, no part of the booking is saved. | P |
| FR16.5 | Submitting the same checkout twice does not create a second booking. | P |

## F4. Cart and payment (event tickets only)

| ID | Expected behaviour | Source |
|---|---|---|
| FR13.1 | A user can add event tickets to the cart and remove them before checkout. | D |
| FR13.2 | The cart total equals the sum of ticket price × quantity. | P |
| FR14.1 | A known code that has not expired reduces the total by its percentage. | D |
| FR14.2 | A code is valid through the end of its expiry date. | P |
| FR14.3 | An unknown or expired code is refused and the total does not change. | D |
| FR14.4 | Only one code applies at a time, and the total is never below 0. | P |
| FR15.1 | Pay at event records the booking as Confirmed with payment Pending. | D, values P |
| FR15.2 | A successful online payment records payment Successful. | D |
| FR15.3 | Online payment needs a 16-digit card number, a 3-digit security code, a 4-digit PIN and a card holder name. Otherwise nothing is booked. | P |
| FR15.4 | The security code and PIN are never stored, and at most the last 4 card digits are kept. | P |

Transport and merchandise items in the cart are out of scope.

## F5. Tickets and verification

| ID | Expected behaviour | Source |
|---|---|---|
| FR17.1 | The booking owner can see the booking details, invoice, tickets and QR codes. | D |
| FR17.2 | No other student or visitor can see them. | P |
| FR18.1 | Only the organizer of the event can verify its tickets. | P (description says "organizer or authorized event staff") |
| FR18.2 | A Valid ticket is accepted and becomes Used. | D |
| FR18.3 | A Used, Cancelled or unknown code is rejected. | P |

## F6. Refunds

| ID | Expected behaviour | Source |
|---|---|---|
| FR19.1 | A refund can be requested only by the booking owner. | D |
| FR19.2 | The booking must not be Cancelled. | P |
| FR19.3 | The event date minus today must be at least 3 calendar days. | P (description says "eligible") |
| FR19.4 | A booking can have only one open (Pending) request. | P |
| FR19.5 | Approval sets the booking to Cancelled, cancels its tickets and releases its seats. Payment becomes Refunded if it was Successful. | D, effects P |
| FR19.6 | Rejection leaves the booking, tickets, seats and payment unchanged. | P |
| FR19.7 | Only an admin can decide a request, and a decided request cannot change. | D, finality P |
