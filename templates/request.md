---
request_id: REQ-YYYYMMDD-NNN        # unique, never reused
created: YYYY-MM-DDTHH:MMZ
sender: chatgpt | claude | codex | founder
recipient: chatgpt | claude | codex | founder
objective: one sentence, what we want to know or get done
source_documents:                   # paths in this repo only (fictional data)
  - docs/example.md
required_action: review | answer | implement | summarise   # pick one
status: open                        # open | answered | done | escalated | expired
human_approval_required: no         # yes | no
max_review_rounds: 1                # default 1 review + 1 response; hard cap 2
round: 0                            # incremented by the recipient when it answers
parent_request: none                # REQ id this follows up, or none
escalate_to: founder                # where an unresolved disagreement goes
---

## Context
(Short. Link to documents instead of pasting them.)

## Question / task
(What exactly should the recipient do?)

## Done when
(How the sender will know it is answered.)
