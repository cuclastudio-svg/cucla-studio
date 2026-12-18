import unittest
import tempfile
import json
from pathlib import Path
from hashlib import sha256
from learning.retention import analyze,timeline,report

class RetentionTest(unittest.TestCase):
    def fixture(self):
        v={"master_sha256":"a"*64,"analytics":{"status":"ok","retention":[{"fraction":i/100,"watch_ratio":1.2-i/100,"relative":.5} for i in range(1,101)]}}
        t={"master_sha256":"a"*64,"fps":30,"frames":3000,"beats":[{"beat_id":"b01","start_frame":0,"end_exclusive":1500},{"beat_id":"b02","start_frame":1500,"end_exclusive":3000}]}
        return v,t
    def test_mapping_and_replays(self):
        v,t=self.fixture()
        r=analyze(v,t)
        self.assertEqual(r["status"],"exploratory_review")
        self.assertEqual(r["beats"][0]["bins"],50)
        self.assertEqual(r["beats"][1]["start_seconds"],50)
        self.assertAlmostEqual(r["beats"][0]["mean_watch_ratio"],.945)
        self.assertEqual(len(r["review_flags"]),2)
    def test_no_guess(self):
        v,t=self.fixture()
        self.assertEqual(analyze(v,None)["status"],"missing_verified_timeline")
        t["master_sha256"]="b"*64
        self.assertEqual(analyze(v,t)["status"],"missing_verified_timeline")
        v,t=self.fixture();v["analytics"]["retention"].pop()
        self.assertEqual(analyze(v,t)["status"],"incomplete_retention")
        v,t=self.fixture();v["analytics"]["retention"].append(v["analytics"]["retention"][0])
        self.assertEqual(analyze(v,t)["status"],"invalid_retention")
        v["analytics"]["status"]="no_data"
        self.assertEqual(analyze(v,t)["status"],"awaiting_retention")
    def test_short_beat_not_interpolated(self):
        v,t=self.fixture()
        t["beats"]=[{"beat_id":"a","start_frame":0,"end_exclusive":15},{"beat_id":"b","start_frame":15,"end_exclusive":3000}]
        r=analyze(v,t)
        self.assertIsNone(r["beats"][0]["mean_watch_ratio"])
    def test_verified_timeline(self):
        v,t=self.fixture()
        with tempfile.TemporaryDirectory() as d:
            p=Path(d); plan={"frames":3000,"beats":t["beats"]}
            (p/"plan.json").write_text(json.dumps(plan))
            visual={"plan_sha256":sha256((p/"plan.json").read_bytes()).hexdigest(),"video_sha256":v["master_sha256"],"rows":[{"beat_id":"b01","pose":"idle"},{"beat_id":"b02"}]}
            (p/"visual.json").write_text(json.dumps(visual))
            tech={"sha256":v["master_sha256"],"fps":"30/1","errors":[],"decoded_frames":3000}
            self.assertEqual(timeline(p,v["master_sha256"],tech)["beats"][0]["rendered_pose"],"idle")
            tech["sha256"]="b"*64
            self.assertIsNone(timeline(p,v["master_sha256"],tech))
    def test_report_exact_identity(self):
        v,t=self.fixture();v.update(platform="yt",episode="demo",version=2)
        with tempfile.TemporaryDirectory() as d:
            p=Path(d);(p/"audience").mkdir();(p/"records/demo").mkdir(parents=True)
            (p/"audience/1.json").write_text(json.dumps({"observed_at":"2026-12-13T00:00:00Z","videos":[v]}))
            rec={"episode":"demo","version":1,"master_sha256":v["master_sha256"],"job_outcome":"success","retention_timeline":t}
            (p/"records/demo/1.json").write_text(json.dumps(rec))
            self.assertEqual(report(p)["episodes"][0]["status"],"missing_verified_timeline")
            rec["version"]=2;(p/"records/demo/2.json").write_text(json.dumps(rec))
            self.assertEqual(report(p)["episodes"][0]["status"],"exploratory_review")
