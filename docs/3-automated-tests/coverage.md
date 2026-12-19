# White-box testing: coverage

## Functions chosen

| Function (`database.py`) | Why |
|---|---|
| `create_booking_with_details` | Creates the booking, tickets and seat changes; holds the discount and selection logic |
| `create_refund_request` | Holds the multi-condition refund eligibility rule |

## Results

| Function | Measurement | Statements | Branches |
|---|---|---|---|
| `create_booking_with_details` | Initial | 28/54 (52%) | 11/32 (34%) |
| `create_booking_with_details` | Final | 54/54 (100%) | 32/32 (100%) |
| `create_refund_request` | Initial | 17/20 (85%) | 6/6 (100%) |
| `create_refund_request` | Final | 20/20 (100%) | 6/6 (100%) |

### After the defect fixes

The fixes changed both functions' surroundings, so they were measured again with the same direct tests.

| Function | Statements | Branches |
|---|---|---|
| `create_booking_with_details` | 61/62 (98%) | 36/38 (95%) |
| `create_refund_request` | 20/20 (100%) | 6/6 (100%) |

| Uncovered in the booking function | Why |
|---|---|
| Refusing an event that is not open | Added by a fix. It is tested through the routes (TC-BK-10 to 12), not by a direct test |
| The case where a seat is not found when updating the sold count | Cannot happen now: an unknown seat is refused a few lines earlier |

**Initial** means only the component tests designed from the requirements. Integration tests also call these functions through the routes; they are left out on purpose, so the figures show what the direct tests reach.

Reports are in [evidence/coverage](../../evidence/coverage).

## Gaps found and tests added

| Gap in the initial run | Added test |
|---|---|
| Booking by chosen seats never ran | TC-WB-01 |
| Unknown promo code | TC-WB-02 |
| Seat or seat type that does not exist | TC-WB-03, TC-WB-04 |
| "Not enough seats" error inside the function | TC-WB-05 |
| Empty selection, which creates a general admission ticket | TC-WB-06 (fails) |
| Transport link | TC-WB-07 |
| Error handler for an unreadable event date | TC-WB-08 |

These tests were written after reading the code, so they are not black-box tests.

## Remaining gaps

No statement or branch of either function is left uncovered. That does not show the functions are correct:

- `create_booking_with_details` is fully covered and still books an already booked seat. The missing status check is code that does not exist, so coverage cannot point to it.
- Coverage counts branches, not input values or orders of events. The refund function is fully covered and still refuses the exact 3-day boundary and accepts a second pending request.

## Repeat the measurement

In Git Bash:

```bash
bash tools/measure_coverage.sh initial-booking create_booking_with_details tests/component/test_booking_rollback.py
bash tools/measure_coverage.sh initial-refund create_refund_request tests/component/test_refund_request.py
bash tools/measure_coverage.sh final-booking create_booking_with_details tests/component/test_booking_rollback.py tests/component/test_whitebox.py
bash tools/measure_coverage.sh final-refund create_refund_request tests/component/test_refund_request.py tests/component/test_whitebox.py
```
