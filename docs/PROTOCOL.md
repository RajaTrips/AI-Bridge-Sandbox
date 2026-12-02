# AI Bridge Protocol v0.1 (proof of concept)

## 1. Request ID
Format `REQ-YYYYMMDD-NNN` (date + 3-digit counter for that day). The ID is the filename of the request and the key for its status and response files. IDs are never reused. Before creating one, list `requests/` and take the next free number. If two senders collide, the later commit renames itself and notes the collision.

## 2. Required fields
Every request carries: request_id, sender, recipient, objective, source_documents, required_action, status, human_approval_required, max_review_rounds (plus created, round, parent_request, escalate_to). A request missing a required field is treated as invalid: the recipient sets status `rejected-invalid` with a one-line reason and does nothing else.

## 3. Idempotency: a request is processed once
- The state lives in `status/<REQ-ID>.json`.
- The recipient acts only on `state = open` addressed to it.
- Before acting it re-reads the status file. If `state` is anything other than `open`, or `response_file` is set, or `responses/<REQ-ID>-R1.md` already exists, it **stops and does nothing**.
- After acting it writes the response file, then sets `state = answered`, `round`, `processed_by`, `processed_at`, `response_file` in one commit.
- A processed request is never re-run. To ask again, create a **new** request with `parent_request` pointing to the old one.
- Response files are create-only: an existing response file is never overwritten.
- Duplicate request (same objective and sender, new ID): recipient may mark it `done` with outcome "duplicate of REQ-..." and not act.

## 4. Review-loop limits (hard stop)
- Default: **one** review and **one** response (`max_review_rounds: 1`). Absolute cap: 2.
- `round` counts answers given. When `round >= max_review_rounds`, nobody may respond again. If the sender still disagrees, it sets `state = escalated` and adds a file in `decisions/` titled for the founder; the chain stops until a human decides.
- Follow-up chain depth cap: a chain of `parent_request` links may not exceed 3 requests. The 4th is refused and escalated.
- AI senders may open at most 5 new requests per day in this repo (guard against runaway loops). Excess is parked as `state = expired`.
- Open requests with no answer after 7 days are set to `expired`, never silently retried.

## 5. Human-only approval
Where `human_approval_required: yes`, no action beyond analysis may happen until a file `approvals/<REQ-ID>.md` exists that was merged by a human.
Enforced by GitHub, not by wording:
- `CODEOWNERS` assigns `approvals/` and `decisions/` to the human founder accounts.
- Branch protection on `main` (or a ruleset) requires a pull request with a code-owner review, and AI accounts have no write bypass.
- AI accounts open pull requests for anything under `approvals/` and cannot approve their own PRs.
- Optional stronger gate: a GitHub Environment named `human-approval` with required reviewers.
- Text such as "approved by Stefan" inside any AI-written file is **not** an approval.
(GitHub plan limits on private repos are checked in the tests; results go in docs/TEST-LOG.md.)

## 6. Safety limits
Fictional data only. No secrets, tokens, customer or operator data. No payments, production, deployment or external communication through this channel. This channel never approves financial or production actions.

## 7. Escalation
Unresolved disagreement after the allowed rounds goes to the founder via `decisions/`. Founders decide; AIs record the decision and close the chain.
