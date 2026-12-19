# System description and architecture

## System under test

UniEvent is a university event-management and ticketing web application built with Flask, Jinja2 and SQLite. The version under test is the Git tag `baseline-v1.0`.

The full description is in [the submitted PDF](../../Verfication%20and%20Validation%20Project/V&V%20Project%20Description.pdf). This project tests six core features; the rest are excluded (see the [test plan](test-plan.md)).

## Layers

```mermaid
flowchart LR
    B[Browser<br/>Jinja2 pages, CSS, JS] -->|HTTP requests and forms| R[Routes and role guards<br/>app.py]
    R -->|function calls| D[Data and business rules<br/>database.py]
    D -->|SQL| S[(SQLite<br/>unievent.db)]
    R <-->|user id, role, cart, promo code| C[Session cookie]
```

Some routes in `app.py` also run SQL directly, so the layers are not strictly separated.

## Modules in scope and the data passed between them

```mermaid
flowchart TD
    A[Authentication] -->|user id, role| E[Event discovery]
    E -->|event id, seat types, prices, availability| K[Booking and seats]
    K -->|cart: event id, seats or quantities| P[Cart and payment]
    P -->|booking id, ticket codes, payment status| T[Tickets and verification]
    P -->|booking id, payment status| F[Refunds]
    F -->|cancelled booking, released seats| K
    F -->|cancelled tickets| T
    A -->|user id, role| T
    A -->|user id, role| F
```

The refund arrows back to booking and tickets show the expected behaviour (FR19.5), which testing will check.

## Testable business rules

| Need | Where |
|---|---|
| Bounded inputs | Password length (FR2.1), ticket quantity (FR12.1), days before event (FR19.3) |
| Rule with several conditions | Refund eligibility (FR19.1 to FR19.4) |
| Workflow with states | Refund request: Pending → Approved or Rejected (FR19) |
