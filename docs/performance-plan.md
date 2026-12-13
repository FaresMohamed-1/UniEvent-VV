# Performance test plan and pass criteria

**Committed before the first run.** The Git history shows this file ahead of every result.

## Pass criteria

| Measure | Criterion at 30 concurrent users |
|---|---|
| 95th percentile response time (all requests) | Under 500 ms |
| Error rate | Under 1% |

A criterion is met only if **each** of the three 30-user runs meets it. The 1 and 10 user levels are for comparison. Throughput and request count are reported without a threshold.

## What is tested

The fixed version of the application on this machine only (127.0.0.1), served by Werkzeug's threaded server with debug mode off. Load tool and server share the machine.

## Workload

Each simulated user is a different student who logs in, then repeats these actions with 1 to 3 seconds between them:

| Action | Weight |
|---|---|
| Open the home page | 3 |
| Search for an event | 3 |
| Open an event | 3 |
| Log in again | 1 |
| Book one ticket (add to cart, pay at event) | 1 |

A response counts as an error if its status is 400 or higher, it takes over 30 seconds, or the page does not show the expected result (for example a booking without the confirmation message).

## Procedure

- Levels: 1, 10 and 30 users. Three runs each, 60 seconds per run.
- All users start within about 3 seconds.
- Every run uses a newly built database and a new server process, so runs start from the same data.
- Data: 32 upcoming events, 30 student accounts, and one booking event with 3000 free seats.

## Same-seat check

Separately, 30 students try to book one seat at the same moment, 10 rounds. It passes only if exactly one booking exists for the seat after every round.
