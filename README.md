# AI-Bridge-Sandbox

Private proof of concept: can our AI tools (ChatGPT, Claude, Codex) talk to each other through files in a GitHub repo, with no copy-and-paste, and with a human always holding the approval decision?

**Fictional data only.** Nothing here touches the real RajaTrips repository, production, customers, operators, payments or outreach. No secrets or tokens are ever stored here.

## Folders

| Folder | What goes in it | Who writes |
|---|---|---|
| `requests/` | One file per request, `REQ-YYYYMMDD-NNN.md` | Any AI or founder |
| `responses/` | One file per answer, `REQ-...-R1.md` | The recipient |
| `status/` | One small marker file per request, `REQ-....json`, the single source of truth for state | The recipient (and the sender when closing) |
| `approvals/` | Human approval records only | **Humans only** (enforced by GitHub, see below) |
| `decisions/` | Founder decisions on escalated disagreements | **Humans only** |
| `templates/` | Request, response and approval templates | Founders |
| `docs/` | Protocol and setup instructions | Founders |

## How it works (short)

1. Sender writes `requests/REQ-<date>-<nnn>.md` using `templates/request.md` and a matching `status/REQ-....json` with `"state": "open"`.
2. Recipient checks `status/` for open requests addressed to it, writes `responses/REQ-...-R1.md`, then sets status to `answered`.
3. Sender reads the response and sets status to `done` (or `escalated` if it disagrees).
4. Anything needing approval waits for a record in `approvals/` created by a human account. An AI writing "approved" in text is not an approval.

Full rules: [docs/PROTOCOL.md](docs/PROTOCOL.md).
