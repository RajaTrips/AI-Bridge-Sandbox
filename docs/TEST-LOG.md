# Test log (2026-12-02)
| # | Test | Result | Notes |
|---|---|---|---|
| 9a | Request processed once (scripts/bridge.py) | PASS (unit test) | second run skips |
| 9b | Existing response never overwritten | PASS (unit test) | |
| 9c | Round cap stops loop, escalates | PASS (unit test) | |
| 9d | Hard cap 2 rounds, missing field rejected, chain depth 3 | PASS (unit test) | daily AI cap of 5 is written in protocol but NOT coded yet |
| 8 | Status page generated (status/STATUS.md) | PASS | markdown, no hosting |
| 7 | GitHub-enforced human-only approval | BLOCKED | private repo on free personal plan: rulesets show "not enforced"; cloud proxy also refuses protection API |
| 4 | Claude initiates request to ChatGPT | PASS | REQ-20261202-002 written by Claude, answered by ChatGPT via connector (3 Dec) |
| 1,2 | ChatGPT request -> Claude answer | PASS | REQ-20261202-001 created by ChatGPT, answered by Claude (3 Dec) |
| 3 | ChatGPT reads Claude's answer and records assessment | PENDING ChatGPT | |
| 5 | Scheduled monitoring both sides | UNTESTED | |
| 6 | Codex review | PENDING Stefan | |

## Phase 2 (3 Dec)
| Test | Result | Notes |
|---|---|---|
| Daily AI cap 5/day coded | PASS (unit test) | 6th request set to `expired` |
| Done/answered request cannot be reprocessed or reopened | PASS (unit tests) | inbox excludes it; finish() refuses; existing response blocks run |
| Claude hourly monitor runs in cloud, no PC | PASS for a fired run (manual fire at 03:04Z) | REQ-20261203-004 answered by a fresh cloud session, pushed |
| Same, on the cron schedule itself (04:04Z) | PENDING | verify empty-inbox run does nothing |
| ChatGPT monitoring of REQ-20261203-003 | PENDING ChatGPT | |
