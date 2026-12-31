import copy,json,pathlib,subprocess,sys,tempfile,unittest
from main import audit
ROOT=pathlib.Path(__file__).parent
DEMO=json.loads((ROOT/"demo.json").read_text())
def run(d):
    with tempfile.TemporaryDirectory() as folder:
        p=pathlib.Path(folder)/"fixture.json"
        p.write_text(d if isinstance(d,str) else json.dumps(d))
        return subprocess.run([sys.executable,str(ROOT/"main.py"),str(p)],capture_output=True,text=True)
def rows(d):
    return {(r["session"],r["suggestion"]):r for r in audit(d)["suggestions"]}
class Tests(unittest.TestCase):
    def test_demo_cli(self):
        p=run(DEMO);self.assertEqual(p.returncode,1)
        o=json.loads(p.stdout);self.assertEqual((o["matched"],o["held"]),(1,4))
    def test_suggestion_edit(self):
        self.assertEqual(rows(DEMO)["catalog","sorting-copy"]["reasons"],["SUGGESTION_REVISION_MISMATCH"])
    def test_controller_epoch(self):
        self.assertEqual(rows(DEMO)["report","column-label"]["reasons"],["CONTROLLER_EPOCH_MISMATCH"])
    def test_task_revision(self):
        self.assertEqual(rows(DEMO)["newsletter","wording"]["reasons"],["TASK_REVISION_MISMATCH"])
    def test_missing_review(self):
        self.assertEqual(rows(DEMO)["newsletter","layout"]["reasons"],["REVIEW_MISSING"])
    def test_different_reviewer(self):
        x=copy.deepcopy(DEMO);x["reviews"][0]["reviewer"]="Rio"
        self.assertEqual(rows(x)["catalog","sample-check"]["reasons"],["REVIEWER_MISMATCH"])
    def test_declined_pending(self):
        for decision in ("declined","pending"):
            x=copy.deepcopy(DEMO);x["reviews"][0]["decision"]=decision
            self.assertEqual(rows(x)["catalog","sample-check"]["reasons"],["NO_ACCEPTED_REVIEW"])
    def test_session_context_missing(self):
        x=copy.deepcopy(DEMO);del x["sessions"][0]
        self.assertEqual(rows(x)["catalog","sample-check"]["reasons"],["SESSION_CONTEXT_MISSING"])
    def test_all_matched(self):
        x=copy.deepcopy(DEMO);x["reviews"][1]["revision"]="r3";x["reviews"][2]["epoch"]="e4";x["reviews"][3]["task_revision"]="t8"
        x["reviews"].append(dict(x["reviews"][3],suggestion="layout",revision="r1"))
        p=run(x);self.assertEqual(p.returncode,0);self.assertEqual(json.loads(p.stdout)["matched"],5)
    def test_same_suggestion_id_another_session(self):
        x=copy.deepcopy(DEMO);x["suggestions"].append({"session":"report","suggestion":"sample-check","revision":"r1"})
        self.assertEqual(rows(x)["report","sample-check"]["reasons"],["REVIEW_MISSING"])
    def test_duplicates(self):
        for key in ("sessions","suggestions","reviews"):
            x=copy.deepcopy(DEMO);x[key].append(x[key][0]);self.assertEqual(run(x).returncode,2)
    def test_malformed_deep(self):
        for bad in ("{",'{"sessions":[],"sessions":[]}',"["*15000+"0"+"]"*15000,[],dict(DEMO,reviews=[[]])):
            p=run(bad);self.assertEqual(p.returncode,2);self.assertNotIn("Traceback",p.stderr)
    def test_order(self):
        x=copy.deepcopy(DEMO)
        for k in x:x[k].reverse()
        self.assertEqual(audit(x),audit(DEMO))
if __name__=="__main__":unittest.main()
