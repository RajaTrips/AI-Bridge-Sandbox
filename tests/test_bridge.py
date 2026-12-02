import json, shutil, sys, pathlib, tempfile, unittest, importlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent/"scripts"))
import bridge
T = pathlib.Path(__file__).resolve().parent.parent/"templates"
def mk(rid, recipient="claude", rounds=1, parent="none", drop=None):
    txt = (T/"request.md").read_text().replace("REQ-YYYYMMDD-NNN", rid).replace("max_review_rounds: 1 ", f"max_review_rounds: {rounds} ")
    txt = txt.replace("parent_request: none ", f"parent_request: {parent} ")
    if drop: txt = "\n".join(l for l in txt.splitlines() if not l.startswith(drop+":"))
    (bridge.REQ/f"{rid}.md").write_text(txt)
    st = json.loads((T/"status.json").read_text()); st.update(request_id=rid, recipient=recipient, max_rounds=rounds)
    (bridge.STAT/f"{rid}.json").write_text(json.dumps(st))
class T1(unittest.TestCase):
    def setUp(self):
        self.d = pathlib.Path(tempfile.mkdtemp())
        for n in ("requests","responses","status","approvals"): (self.d/n).mkdir()
        bridge.REQ, bridge.RESP, bridge.STAT, bridge.ROOT = self.d/"requests", self.d/"responses", self.d/"status", self.d
    def test_processed_once(self):
        mk("REQ-20261202-901")
        a, _ = bridge.process("REQ-20261202-901", "claude"); self.assertTrue(a)
        (bridge.RESP/"REQ-20261202-901-R1.md").write_text("answer"); bridge.finish("REQ-20261202-901","claude")
        a, m = bridge.process("REQ-20261202-901", "claude"); self.assertFalse(a); self.assertIn("already processed", m)
    def test_existing_response_never_overwritten(self):
        mk("REQ-20261202-902"); (bridge.RESP/"REQ-20261202-902-R1.md").write_text("x")
        a, m = bridge.process("REQ-20261202-902","claude"); self.assertFalse(a)
    def test_round_cap_escalates(self):
        mk("REQ-20261202-903"); st = bridge.load_status("REQ-20261202-903"); st["round"]=1
        (bridge.STAT/"REQ-20261202-903.json").write_text(json.dumps(st))
        a, m = bridge.process("REQ-20261202-903","claude"); self.assertFalse(a)
        self.assertEqual(bridge.load_status("REQ-20261202-903")["state"], "escalated")
    def test_hard_cap_rejects_rounds_3(self):
        mk("REQ-20261202-904", rounds=3); ok,_ = bridge.validate("REQ-20261202-904"); self.assertFalse(ok)
    def test_missing_field_rejected(self):
        mk("REQ-20261202-905", drop="objective"); ok,m = bridge.validate("REQ-20261202-905"); self.assertFalse(ok); self.assertIn("objective", m)
    def test_chain_depth_cap(self):
        mk("REQ-20261202-911"); mk("REQ-20261202-912", parent="REQ-20261202-911")
        mk("REQ-20261202-913", parent="REQ-20261202-912"); mk("REQ-20261202-914", parent="REQ-20261202-913")
        self.assertTrue(bridge.validate("REQ-20261202-913")[0]); self.assertFalse(bridge.validate("REQ-20261202-914")[0])
    def test_status_page(self):
        mk("REQ-20261202-906"); self.assertIn("REQ-20261202-906", bridge.status_md())
if __name__ == "__main__": unittest.main()
