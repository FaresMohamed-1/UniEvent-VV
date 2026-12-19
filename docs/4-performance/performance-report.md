# Performance test report

Run on 2026-12-13 against the criteria in [performance-plan.md](performance-plan.md), which was committed before the first run.

## Result

| Criterion at 30 users | Limit | Measured (3 runs) | Met |
|---|---|---|---|
| p95 response time | under 500 ms | 150, 140, 150 ms | Yes |
| Error rate | under 1% | 0%, 0%, 0% | Yes |

![95th percentile response time at 1, 10 and 30 users](../../evidence/performance/chart.svg)

## All runs

| Users | Run | Requests | Errors | Error rate | Throughput (req/s) | p95 (ms) |
|---|---|---|---|---|---|---|
| 1 | 1 | 38 | 0 | 0.0% | 0.65 | 130 |
| 1 | 2 | 36 | 0 | 0.0% | 0.61 | 110 |
| 1 | 3 | 34 | 0 | 0.0% | 0.59 | 128 |
| 10 | 1 | 326 | 0 | 0.0% | 5.49 | 130 |
| 10 | 2 | 333 | 0 | 0.0% | 5.59 | 110 |
| 10 | 3 | 330 | 0 | 0.0% | 5.55 | 110 |
| 30 | 1 | 975 | 0 | 0.0% | 16.41 | 150 |
| 30 | 2 | 967 | 0 | 0.0% | 16.28 | 140 |
| 30 | 3 | 975 | 0 | 0.0% | 16.41 | 150 |

## By request (median p95 of three runs)

| Request | p95 at 1 user | p95 at 10 users | p95 at 30 users |
|---|---|---|---|
| Book: add to cart | 21 ms | 21 ms | 29 ms |
| Book: pay at event | 37 ms | 48 ms | 86 ms |
| Event details | 21 ms | 22 ms | 33 ms |
| Home | 27 ms | 20 ms | 26 ms |
| Log in | 136 ms | 150 ms | 370 ms |
| Search | 12 ms | 21 ms | 28 ms |

## What the numbers show

- Logging in is the slowest request and grows the most, from 136 ms to 370 ms at 30 users. The likely reason is password hashing, added to fix the plain-text password defect: it is slow on purpose and uses the processor. No profiling was done to confirm this.
- Throughput rose with the number of users (about 0.6, 5.5 and 16 requests per second). Users pause between actions, so this is the demand they created, not the most the server can handle.

## Same seat at the same moment

30 students tried to book one seat together, 10 rounds. Every round gave exactly one confirmation and one ticket: **passed** ([log](../../evidence/performance/same-seat.txt)). No seat was sold twice in any load run either.

## Limits

- The load tool and the server shared one laptop (Intel Core i7-13620H, 16 GB RAM, Windows 11, Python 3.14.2), so network delay is not included.
- The server is Werkzeug's development server, not a production server.
- Each run lasted 60 seconds. Long-running behaviour and growing data were not tested.
- 30 users is the highest level tried, so the point where the application stops coping is unknown.
- The 1 user level has few requests (34 to 38 per run), so its percentiles are rough.

## Repeat

```powershell
.venv\Scripts\python perf\run.py
```

```powershell
.venv\Scripts\python perf\report.py
```

```powershell
.venv\Scripts\python perf\same_seat.py
```

Raw Locust files for the nine runs are in [evidence/performance](../../evidence/performance).
