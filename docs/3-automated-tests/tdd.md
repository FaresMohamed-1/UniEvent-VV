# TDD: ticket check-in

The acceptance criteria and scenarios were committed before any check-in code: [acceptance-ticket-checkin.md](acceptance-ticket-checkin.md). Each row below is one commit; the test output at that point is in [evidence/tdd](../../evidence/tdd).

| Commit | Step |
|---|---|
| `13fb818` | red: add step code for the check-in scenarios (6 fail; an unknown code is already refused) |
| `85ed2d7` | red: a valid ticket is accepted and becomes Used (FR18.2) |
| `f1d6692` | green: mark the checked ticket as Used |
| `57cdbc5` | red: used, cancelled and unknown tickets are refused (FR18.3) |
| `ed4f94c` | green: refuse tickets that are not Valid |
| `5ae05fd` | refactor: check in with a single conditional update |
| `5fd50d6` | red: only the event's organizer can check in (FR18.1) |
| `f72cb4f` | green: refuse organizers of other events |
| `63c4ded` | refactor: move the ownership query into its own function |
| `2fc6c2b` | green: check tickets in from the verification page, organizer only |
| `bd45f89` | refactor: keep the check-in messages in one table |

Cycles: accept a valid ticket (FR18.2), refuse other tickets (FR18.3), refuse other organizers (FR18.1). The last two commits connect the rule to the page, which turns the BDD and acceptance tests green.

The code is `check_in_ticket` in `database.py`. Run the scenarios with:

```powershell
.venv\Scripts\python -m pytest tests/bdd tests/acceptance
```
