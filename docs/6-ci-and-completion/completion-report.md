# Test completion report

UniEvent, CSC 411. Report date 2026-12-13.

## Recommendation: No-go

**Do not release this version.** The logged Critical and High defects are fixed and all acceptance tests pass, but code review found serious problems that are still in the code and were never turned into tests:

| Finding | Severity | What can happen |
|---|---|---|
| SR-02 | Critical | The session key is written in the source code, so anyone who reads it can forge an Admin login |
| SR-11 | High | Profile picture upload accepts any file type and serves it from the site |
| SR-21 | High | `app.py` starts in debug mode, which can let an attacker run code |
| SR-34 | High | Forged requests are not blocked; for example, a link can make an admin approve a refund |

The [test plan](../1-planning-and-review/test-plan.md)'s decision table counts defects, and on logged defects alone it would allow "Go". We decided more strictly, because these findings are not safe to release just because no test exercises them.

**For "Go":** fix the four findings, add a test for each, and pass the full suite and CI again.

## Version tested

| | |
|---|---|
| Baseline | Git tag `baseline-v1.0`, the application as received |
| After fixes | Application code as of commit `b3790e6` |
| Environment | Windows 11, Python 3.14.2, Flask 3.1.2, SQLite, Chromium 153; CI on Ubuntu |

## Execution summary

| | Cases | Pass | Fail | Inconclusive | Not run |
|---|---|---|---|---|---|
| Baseline | 145 | 86 | 50 | 2 | 7 |
| After fixes | 145 | 127 | 18 | 0 | 0 |

The 7 cases not run on the baseline were written later, during TDD and the fixes. The 2 inconclusive ones passed only because password change did not work at all.

| Level | Cases | Minimum required |
|---|---|---|
| Component | 31 | 10 |
| Integration | 96 | 5 |
| System | 11 | 5 |
| Acceptance | 7 | 3 |

Some cases run with several inputs, so the runner counts more tests than cases: 160 in the regression run, 141 passed and 19 failed ([log](../../evidence/regression/pytest.txt)).

## Defects

| Severity | Found | Fixed | Open |
|---|---|---|---|
| Critical | 6 | 6 | 0 |
| High | 10 | 10 | 0 |
| Medium | 10 | 2 | 8 |
| Low | 7 | 0 | 7 |

See the [register](../5-defects-and-regression/defects.csv) and [root causes](../5-defects-and-regression/defect-analysis.md). Fixed defects passed their own tests again (confirmation) and the full suite (regression). No second person has retested them yet.

## Coverage

| Kind | Result |
|---|---|
| Requirements | All 58 have at least one executed test; 13 still have a failing one ([traceability](../2-test-design/traceability.md)) |
| `create_booking_with_details` | 52% statements and 34% branches at first, 98% and 95% on the fixed code |
| `create_refund_request` | 85% statements and 100% branches at first, 100% and 100% on the fixed code |

Details are in [coverage.md](../3-automated-tests/coverage.md).

## Performance

Both criteria were met at 30 users: p95 of 140 to 150 ms (limit 500 ms) and 0% errors (limit 1%). The same-seat check passed ([report](../4-performance/performance-report.md)).

## Exit criteria

| Criterion (from the test plan) | Met |
|---|---|
| Every in-scope requirement has an executed test | Yes |
| At least 10 component, 5 integration, 5 system, 3 acceptance tests | Yes |
| White-box functions at 90% statements and 80% branches, or gaps explained | Yes |
| Every failure linked to a defect or corrected as a test error | Yes |
| Fixed defects pass confirmation; affected tests pass regression | Yes |
| Performance reported at three load levels against criteria | Yes |

## Open risks

| Risk | Detail |
|---|---|
| The four findings above | The reason for No-go |
| Other untested findings | SR-10 (login can redirect to another site), SR-19 (failed cart items are lost), SR-20 (guessable ticket codes), SR-35, SR-36 |
| Open Medium defects | For example: organizers and admins can book, a double submission books twice, a refund can be requested twice, the exact 3-day refund boundary is refused, and ticket codes are sent to an outside QR service |
| Certificate download | Static analysis shows it would crash (undefined `make_response`). It is outside the tested scope |
| Older databases | The first start after upgrading permanently erases stored card secrets and hashes passwords |

The [risk register](../1-planning-and-review/risk-register.md) lists the risks estimated before testing. R1 to R7 turned out to be real faults.

## Limitations

- Only the core features in the [test plan](../1-planning-and-review/test-plan.md) were tested. Other parts of the application were not.
- The black-box cases were designed by someone who had already read the code.
- Some password tests had to change when passwords became hashed.
- The QR image defect and the certificate crash have no test.
- Performance was measured on one laptop with the development server for 60 seconds per run.
- Testing was on one browser engine (Chromium) and one screen size.

## How this work was produced

The test design, test code, fixes and documents were prepared and run with Claude Code, an AI coding assistant, at the team's direction. Its commits carry a `Co-Authored-By` line. Each member's own contribution is described in their reflection.

## Retrospective

**What worked**
- Agreeing numbered requirements first gave every test a clear expected result.
- Tagging the untouched baseline made "before and after" easy to show.
- Writing performance criteria and check-in acceptance criteria before any result kept them honest.
- Linking each test to a case ID let the result sheet and traceability be filled automatically.

**What did not work**
- Some tests depended on how data was stored (plain-text passwords), so a correct fix broke them.
- Two tests passed only because the feature they guarded was broken.
- One static finding (SR-13, a booking race) was overstated; the test did not reproduce it.
- Serious security findings were recorded in review but never given tests, so they stayed out of the defect register and the fix list. This is why the result is No-go.

**What we would do differently**
- Write a reproducing test for every Critical and High review finding in the same week.
- Check behaviour ("can the user log in?") rather than stored values.
- Set up CI before writing the first tests, not after the fixes.
