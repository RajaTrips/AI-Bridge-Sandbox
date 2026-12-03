#!/usr/bin/env python3
"""AI Bridge helper (stdlib only). Commands: validate | process <ID> <author> | status
Enforces: required fields, run-once, round cap, chain depth cap, daily cap."""
import json, re, sys, pathlib, datetime
ROOT = pathlib.Path(__file__).resolve().parent.parent
REQ, RESP, STAT = ROOT/"requests", ROOT/"responses", ROOT/"status"
REQUIRED = ["request_id","sender","recipient","objective","source_documents",
            "required_action","status","human_approval_required","max_review_rounds"]
HARD_CAP, MAX_CHAIN, DAILY_AI = 2, 3, 5

def front(path):
    t = path.read_text(encoding="utf-8")
    m = re.match(r"^---\n(.*?)\n---", t, re.S)
    if not m: return {}
    d, key = {}, None
    for line in m.group(1).splitlines():
        line = line.split("  #")[0].rstrip()
        if re.match(r"^\s+-\s", line) and key: d.setdefault(key, []).append(line.split("-",1)[1].strip()); continue
        if ":" in line:
            key, v = line.split(":",1); key=key.strip(); v=v.strip()
            d[key] = v if v else []
    return d

def load_status(rid):
    p = STAT/f"{rid}.json"
    return json.loads(p.read_text()) if p.exists() else None

def chain_depth(rid):
    n, seen = 1, set()
    while True:
        f = REQ/f"{rid}.md"
        if not f.exists() or rid in seen: return n
        seen.add(rid); par = front(f).get("parent_request","none")
        if par in ("none",""): return n
        n += 1; rid = par

AI_SENDERS = {"chatgpt","claude","codex"}

def daily_rank(rid):
    """1-based rank of this request among AI-sent requests created the same UTC day (by id order)."""
    d = front(REQ/f"{rid}.md")
    if d.get("sender") not in AI_SENDERS: return 0
    day = d.get("created","")[:10]
    same = sorted(p.stem for p in REQ.glob("REQ-*.md")
                  if front(p).get("sender") in AI_SENDERS and front(p).get("created","")[:10] == day)
    return same.index(rid)+1 if rid in same else 0

def validate(rid):
    f = REQ/f"{rid}.md"
    if not f.exists(): return False, "no such request"
    d = front(f); missing = [k for k in REQUIRED if k not in d]
    if missing: return False, "rejected-invalid: missing "+",".join(missing)
    if int(d["max_review_rounds"]) > HARD_CAP: return False, "rejected-invalid: max_review_rounds above hard cap 2"
    if chain_depth(rid) > MAX_CHAIN: return False, "escalate: chain deeper than 3"
    if daily_rank(rid) > DAILY_AI: return False, "expired: daily AI cap of 5 reached"
    return True, "ok"

def process(rid, author):
    """Returns (acted: bool, message). Safe to call repeatedly."""
    st = load_status(rid)
    if st is None: return False, "no status file"
    if st["state"] != "open" or st.get("response_file"): return False, f"skip: state={st['state']} (already processed)"
    ok, msg = validate(rid)
    if not ok:
        st["state"] = ("rejected-invalid" if msg.startswith("rejected") else
                       "expired" if msg.startswith("expired") else "escalated")
        (STAT/f"{rid}.json").write_text(json.dumps(st, indent=2)+"\n"); return False, msg
    rf = RESP/f"{rid}-R1.md"
    if rf.exists(): return False, "skip: response file already exists (never overwritten)"
    if st["round"] >= st["max_rounds"]:
        st["state"] = "escalated"; (STAT/f"{rid}.json").write_text(json.dumps(st, indent=2)+"\n")
        return False, "stop: round cap reached, escalated to founder"
    return True, "go"   # caller (the AI) now writes the response, then calls finish()

def inbox(recipient):
    """Request ids a recipient may act on now. Empty list = do nothing."""
    out = []
    for p in sorted(STAT.glob("REQ-*.json")):
        st = json.loads(p.read_text())
        if st["recipient"] != recipient or st["state"] != "open" or st.get("response_file"): continue
        if (RESP/f"{st['request_id']}-R1.md").exists(): continue
        if validate(st["request_id"])[0]: out.append(st["request_id"])
    return out

def finish(rid, author):
    st = load_status(rid)
    if st["state"] != "open": raise SystemExit("refuse: request is not open")
    st.update(state="answered", round=st["round"]+1, processed_by=author,
        processed_at=datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%MZ"), response_file=f"responses/{rid}-R1.md")
    (STAT/f"{rid}.json").write_text(json.dumps(st, indent=2)+"\n")

def status_md():
    rows = [json.loads(p.read_text()) for p in sorted(STAT.glob("REQ-*.json"))]
    out = ["# Bridge status (generated, read-only)", "", f"Generated {datetime.datetime.now(datetime.timezone.utc):%Y-%m-%d %H:%M} UTC", ""]
    def sect(title, sel):
        out.append(f"## {title}")
        items = [r for r in rows if sel(r)]
        out.extend([f"- `{r['request_id']}` to {r['recipient']} (round {r['round']}/{r['max_rounds']}, {r['state']})" for r in items] or ["- none"])
        out.append("")
    sect("Open requests", lambda r: r["state"]=="open")
    sect("Blockers (escalated, invalid, expired)", lambda r: r["state"] in ("escalated","rejected-invalid","expired"))
    sect("Waiting for human approval", lambda r: r.get("human_approval_required") and not r.get("approval_file") and r["state"]!="done")
    sect("Answered / done", lambda r: r["state"] in ("answered","done"))
    approvals = [p.stem for p in (ROOT/"approvals").glob("REQ-*.md")]
    out += ["## Approvals on record (human-merged)"] + ([f"- `{a}`" for a in approvals] or ["- none"]) + [""]
    return "\n".join(out)

if __name__ == "__main__":
    c = sys.argv[1] if len(sys.argv)>1 else ""
    if c=="validate": ok,m = validate(sys.argv[2]); print(m); sys.exit(0 if ok else 1)
    if c=="process": a,m = process(sys.argv[2], sys.argv[3]); print(m); sys.exit(0 if a else 1)
    if c=="inbox": ids = inbox(sys.argv[2]); print("\n".join(ids) or "inbox empty")
    if c=="finish": finish(sys.argv[2], sys.argv[3])
    if c=="status": (ROOT/"status"/"STATUS.md").write_text(status_md()); print("written status/STATUS.md")
