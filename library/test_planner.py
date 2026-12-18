import json
import tempfile
import unittest
from pathlib import Path
from library import planner

class PlannerTest(unittest.TestCase):
    def test_series(self):
        cfg=planner.load("topics.json")
        self.assertEqual(len(cfg["series"]),15)
        self.assertEqual(sum(s["weight"] for s in cfg["series"]),100)
        self.assertEqual(len({s["id"] for s in cfg["series"]}),15)
        rows=planner.coverage([{"episode":"incursion","series_id":"fiction"}]*3)
        self.assertNotEqual(rows[0]["id"],"fiction")
        self.assertTrue(next(x for x in rows if x["id"]=="fiction")["recently_used"])

    def test_search(self):
        self.assertEqual(planner.search("siêu anh hùng",kind="scene")[0]["id"],"heroes")
        self.assertEqual(planner.search("avengers",kind="scene")[0]["id"],"heroes")
        self.assertEqual(planner.search("phòng thí nghiệm",kind="background")[0]["id"],"lab")
        self.assertEqual(planner.search("deep ocean",kind="background",surface="deep_water")[0]["id"],"ocean_depth")
        # The growing bank includes dry indoor portals with an ocean illustration.
        # Surface describes the actor's footing, not the depicted destination.
        indoor=planner.search("deep ocean",kind="background",surface="indoor")
        self.assertNotIn("ocean_depth",{x["id"] for x in indoor})
        self.assertTrue(all("indoor" in x["surfaces"] for x in indoor))
        self.assertEqual(planner.search("deep ocean",kind="background",surface="indoor",world="ocean_depth"),[])
        portal=planner.search("ocean portal",kind="background",surface="indoor",world="portal_story")
        self.assertIn("portal_ocean",{x["id"] for x in portal})
        self.assertEqual(planner.search("ocean portal",kind="background",surface="deep_water",world="portal_story"),[])
        self.assertEqual(planner.search(""),[])

    def test_pose(self):
        self.assertEqual(len(planner.load("poses.json")["poses"]),15)
        self.assertEqual(planner.poses("đào đất","ground",5)[0]["id"],"shovel")
        self.assertEqual(planner.poses("đào đất","deep_water",5),[])
        self.assertFalse(any(x["id"]=="pants_drop" for x in planner.poses("tụt quần","ground",3)))
        self.assertEqual(planner.poses("abcdefgh","ground",5),[])

    def test_unique_history(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/"records"/"one"
            p.mkdir(parents=True)
            for i,ok in [(1,True),(2,True),(3,False)]:
                row=dict(episode="one",version=i,run_id=str(i),attempt="1",job_outcome="success" if ok else "failure",review_receipt={"id":str(i)} if ok else None)
                (p/f"{i}.json").write_text(json.dumps(row))
            self.assertEqual([r["version"] for r in planner.history(d)],[2])

    def test_legacy_and_gate(self):
        planner.validate_story({"slug":"incursion"})
        with self.assertRaisesRegex(ValueError,"library_schema"):
            planner.validate_story({"slug":"new"})
        sample={"slug":"new","library_schema":1,"series_id":"micro","learning_applied":["L001","L002"],"cover":{"template":"bright_v1"},"beats":[{"scene_ids":["lab"],"pose_intent":"soi kỹ mẫu","pose41":"magnify","seconds":4,"contact":{"actors":[{"name":"cucla","surface":"indoor"}]}}]}
        self.assertTrue(planner.validate_story(sample))
        sample["beats"][0]["contact"]["actors"][0]["surface"]="deep_water"
        with self.assertRaisesRegex(ValueError,"incompatible"):
            planner.validate_story(sample)

    def test_audience_matched_age_and_identity(self):
        from learning.audience import signals
        with tempfile.TemporaryDirectory() as d:
            bank=Path(d)
            (bank/"audience").mkdir()
            videos=[]
            for i in range(4):
                ep=f"test{i}"
                p=bank/"records"/ep
                p.mkdir(parents=True)
                rec={"episode":ep,"version":1,"series_id":"micro","job_outcome":"success","master_sha256":"a"*64}
                (p/"one.json").write_text(json.dumps(rec))
                videos.append({"platform":"yt","episode":ep,"version":1,"master_sha256":"a"*64 if i<3 else "b"*64,"published_at":"2026-12-01T00:00:00Z","views":[100,200,300,99999][i]})
            for i,day in enumerate((2,8)):
                (bank/"audience"/f"{i}.json").write_text(json.dumps({"observed_at":f"2026-12-{day:02}T00:00:00Z","videos":videos}))
            result=signals(bank,planner.load("topics.json"))
            self.assertEqual(result["micro"],{"sample_n":3,"median_day7_views":200,"eligible":True})


    def test_paleo_and_automatic_learning_flags(self):
        from library.paleo import validate
        from learning.followup import tasks,queue
        from copy import deepcopy
        old={"slug":"arthropleura","version":5,"series_id":"prehistoric"}
        self.assertTrue(validate(old))
        with self.assertRaisesRegex(ValueError,"L047"):
            validate(dict(old,version=6))
        s={"slug":"new_paleo","series_id":"prehistoric","learning_applied":["L046","L047"]}
        with self.assertRaisesRegex(ValueError,"declare paleo_realism"):
            validate(s)
        subject={k:"fixture detail" for k in ("name","anatomy","material","motion","scale","habitat","uncertainty")}
        subject["references"]=["https://example.org/fixture"]
        s["paleo_realism"]={"mode":"reconstruction","subjects":[subject]}
        self.assertTrue(validate(s))
        broken=deepcopy(s);del broken["paleo_realism"]["subjects"][0]["uncertainty"]
        with self.assertRaisesRegex(ValueError,"uncertainty"):
            validate(broken)
        self.assertTrue(validate({"slug":"ordinary","series_id":"wildlife"}))
        with self.assertRaisesRegex(ValueError,"L047"):
            validate({"slug":"cross_series","series_id":"wildlife","ancient_life":True})
        r={"episode":"sample","version":1,"run_id":"101","attempt":"1","job_outcome":"failure","completed_stage_stamps":["align"]}
        flags=tasks(r)
        self.assertEqual(flags[0]["kind"],"production_failure")
        self.assertEqual(flags[0]["status"],"review_required")
        self.assertIn("may predate",flags[0]["next_action"])
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/"records"/"sample";p.mkdir(parents=True)
            (p/"one.json").write_text(json.dumps(r))
            self.assertEqual(queue(Path(d))["attempts"][0]["run_id"],"101")
        self.assertEqual(tasks({"job_outcome":"success"}),[])

if __name__=="__main__":
    unittest.main()
