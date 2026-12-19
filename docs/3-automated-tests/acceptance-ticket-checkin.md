# Acceptance criteria: ticket check-in (TDD feature)

**Written before implementation.** The Git history shows this file and the scenarios were committed before any check-in code.

## User story

As the organizer of an event, I want to check in a ticket at the door, so that each ticket lets one person in once.

Requirements: FR18.1, FR18.2, FR18.3.

## Behaviour

The organizer enters a ticket code on the ticket verification page (`/verify_ticket`).

| Ticket | Who is checking | Message shown | Ticket status afterwards |
|---|---|---|---|
| Valid | The event's organizer | "Ticket accepted" | Used |
| Used | The event's organizer | "Ticket already used" | Used |
| Cancelled | The event's organizer | "Ticket cancelled" | Cancelled |
| Unknown code | Any organizer | "Invalid ticket" | Nothing changes |
| Any | Another organizer, a student or an admin | "Access denied" | Unchanged |
| Any | Not logged in | Sent to the login page | Unchanged |

When a ticket is accepted, the page shows the event name and the holder's name. A refused user sees neither.

## Acceptance cases

All cases start from a confirmed booking with one ticket for the event "Future Tech Summit".

| ID | Case | Steps | Expected result | Req. |
|---|---|---|---|---|
| AT-01 | A valid ticket is accepted | The event's organizer checks the code | "Ticket accepted", event and holder shown, status Used | FR18.2 |
| AT-02 | A ticket cannot be used twice | The organizer checks the same code again | "Ticket already used", status stays Used | FR18.3 |
| AT-03 | A cancelled ticket is rejected | The ticket is Cancelled; the organizer checks it | "Ticket cancelled", status stays Cancelled | FR18.3 |
| AT-04 | An unknown code is rejected | The organizer checks a code that does not exist | "Invalid ticket", no ticket changes | FR18.3 |
| AT-05 | Only the event's organizer can check in | A student, an admin and another organizer each check a valid code | "Access denied", status stays Valid | FR18.1 |

## Executable scenarios

[tests/bdd/ticket_checkin.feature](../../tests/bdd/ticket_checkin.feature). The step code that runs them is written during the TDD phase.

## Test data needed

The seeded database needs a second organizer, who does not own the event, for AT-05.

## Not included

Scanning a QR code with a camera, undoing a check-in, and a time window for check-in.
