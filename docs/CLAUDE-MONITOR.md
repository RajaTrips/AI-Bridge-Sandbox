# Claude scheduled inbox monitor (Phase 2)
Runs hourly (the shortest interval the Claude scheduler allows) as a fresh cloud session. No PC needed.
Each run: clone this repo, `python3 -I scripts/bridge.py inbox claude`. If it prints "inbox empty", stop silently. Otherwise for each id: `process`, write `responses/<ID>-R1.md`, `finish`, regenerate status page, push.
Guards in scripts/bridge.py: run-once status, existing response never overwritten, round cap, chain depth 3, 5 AI requests/day per UTC day (6th is set to `expired`), finish() refuses unless state is `open`. Never touches approvals/ or decisions/.
Stop: disable the scheduled task.
