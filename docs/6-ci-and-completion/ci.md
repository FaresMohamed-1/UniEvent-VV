# Continuous integration

The workflow is [.github/workflows/ci.yml](../../.github/workflows/ci.yml). It runs on every push, on Ubuntu with Python 3.14.

| Stage | What it runs |
|---|---|
| Install | `requirements-dev.txt` and Chromium |
| Static analysis | `python tools/static_gate.py` |
| Test environment checks | `tests/test_environment.py` |
| Component | `tests/component` |
| Integration | `tests/integration` |
| System | `tests/system` |
| Acceptance and BDD | `tests/acceptance`, `tests/bdd` |

A failing stage stops the job. The test reports are kept as an artifact of the run.

One command runs the whole functional suite locally:

```powershell
.venv\Scripts\python -m pytest
```

## The static analysis gate

It runs Ruff's error rules and Bandit's medium and high findings, and fails only on a finding that is not listed in [tools/static_accepted.txt](../../tools/static_accepted.txt). The accepted list is not a list of harmless findings. It includes real faults still open: debug mode is on (SR-21) and certificate download would crash on an undefined `make_response` ([static review](../1-planning-and-review/static-review.md)). Remove a line when its cause is fixed.

## Known defects

Tests for the open defects are strict expected failures, listed with their defect IDs in [tests/known_defects.py](../../tests/known_defects.py). They show as `xfail`. If one starts passing, the run fails until its line is removed. The QR image defect has no test.

## Evidence

| Run | Result | Record |
|---|---|---|
| [Passing run](https://github.com/FaresMohamed-1/UniEvent-VV/actions/runs/49115787585) on `main` | All stages passed | [passing-run.txt](../../evidence/ci/passing-run.txt) |
| [Failing run](https://github.com/FaresMohamed-1/UniEvent-VV/actions/runs/49116017768) on `ci-demo-failure` | Stopped at integration tests; system and acceptance skipped | [failing-run.txt](../../evidence/ci/failing-run.txt) |

For the failing run, the ticket ownership check was removed on purpose. The branch is kept as evidence and must not be merged.
