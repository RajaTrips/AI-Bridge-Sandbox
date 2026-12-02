# ChatGPT setup (AI Bridge sandbox v0.1)

Repo: https://github.com/RajaTrips/AI-Bridge-Sandbox (private, fictional data only)

## 0. One-time access (Stefan, 2 minutes)
ChatGPT's GitHub connector must be granted **this** repo. Access to the real RajaTrips repo does not carry over. In GitHub: Settings > Applications > the ChatGPT app > Configure > add `AI-Bridge-Sandbox` only. Do not add other repos.
If ChatGPT can only *read* via the connector, it can still write by proposing the file text and Stefan pastes it once; that outcome counts as a finding for the test log, not a pass.

## 1. How ChatGPT reads and writes
- **Read:** list `status/`, open files where `"state": "open"` and `"recipient": "chatgpt"`. Read the matching `requests/<ID>.md`.
- **Write:** create files only in `requests/`, `responses/`, `status/`. Never write in `approvals/` or `decisions/`. Prefer a branch + pull request if direct commits are blocked.
- Always follow `docs/PROTOCOL.md`. Use `templates/`.

## 2. A request file
File `requests/REQ-YYYYMMDD-NNN.md`, plus `status/REQ-YYYYMMDD-NNN.json` (copy `templates/status.json`, set `recipient`). Required front matter fields: request_id, sender, recipient, objective, source_documents, required_action, status, human_approval_required, max_review_rounds.

## 3. Rules ChatGPT must obey
1. Act only on requests with state `open` addressed to `chatgpt`. Re-read the status file right before writing; if it is not `open`, stop.
2. Write the response to `responses/<ID>-R1.md`, then set status to `answered` (round 1). Never overwrite an existing response file.
3. Max one review and one response. If you disagree after that, set `escalated` and write a note for the founder in `decisions/` via pull request. Do not reply again.
4. Never mark anything approved. Approvals exist only if a human merged a file into `approvals/`.
5. Fictional data only. No secrets, no real customers or operators, no external messages.

## 4. Scheduled task (ChatGPT supports up to hourly)
Name: `AI Bridge inbox check`. Frequency: hourly (shortest ChatGPT offers; Stefan reported). Instruction text:

> Open the GitHub repo RajaTrips/AI-Bridge-Sandbox. Read the status/ folder. For each file with state "open" and recipient "chatgpt" that has no response file, follow docs/PROTOCOL.md and docs/CHATGPT-SETUP.md: write the response, update the status. If nothing is open, do nothing and say "inbox empty". Never touch approvals/ or decisions/. Never process a request twice.

Unproven until tested: whether a scheduled task can reach GitHub with the connector. Test: create a harmless open request, wait one hour, check whether the status changed.

## 5. First test (ChatGPT initiates)
Tell ChatGPT:

> Using the AI-Bridge-Sandbox repo, follow docs/CHATGPT-SETUP.md. Create request REQ-20261202-001 from chatgpt to claude. Objective: "Strategic review of a fictional plan: should a small tour company launch with 10 or 25 partners first?" Put a 5-line fictional plan in docs/fictional-plan-001.md and list it as the source document. required_action: review, human_approval_required: no, max_review_rounds: 1. Create status/REQ-20261202-001.json with state open and recipient claude. Then tell me it is done.

Claude then reads and answers (`responses/REQ-20261202-001-R1.md`). Afterwards ask ChatGPT to read that response and record its assessment in `decisions/`-free form: a new file `responses/REQ-20261202-001-ASSESSMENT.md`, and set status `done`.
