import importlib
import json
from pathlib import Path
import tempfile
import unittest

import cairocffi as ca
from PIL import Image
import cast41
import cover
import bank_sets

ROOT=Path(__file__).resolve().parents[2]
OUT=ROOT/"work/library-checks"

class LibraryTest(unittest.TestCase):
    def test_catalog_matches_source(self):
        catalog=json.loads((ROOT/"library/scenes.json").read_text())
        self.assertEqual(len({a["id"] for a in catalog["assets"]}),len(catalog["assets"]))
        for a in catalog["assets"]:
            self.assertTrue(callable(getattr(importlib.import_module(a["module"]),a["fn"])),a["id"])
        self.assertEqual(set(cast41.POSES),{p["id"] for p in json.loads((ROOT/"library/poses.json").read_text())["poses"]})

    def test_draw_backgrounds(self):
        OUT.mkdir(parents=True,exist_ok=True)
        for name in ("lab","micro_world","ocean_depth","future_city","desert","snow"):
            with self.subTest(name=name):
                s=ca.ImageSurface(ca.FORMAT_RGB24,1080,1920)
                getattr(bank_sets,name)(ca.Context(s),2.)
                im=cover.surface_image(s)
                self.assertEqual(im.size,(1080,1920))
                self.assertGreater(len(im.resize((30,50)).getcolors(2000)),15)
                im.resize((540,960)).save(OUT/f"{name}.jpg",quality=90)

    def test_fixed_cover(self):
        OUT.mkdir(parents=True,exist_ok=True)
        reports=[]
        for slug,pose,x in (("incursion","turn_front",350),("thoi_loi","look_back",380)):
            story=json.loads((ROOT/"episodes"/slug/"story.json").read_text())
            story["cover"].update(template="bright_v1",mascot={"pose":pose,"x":x,"y":1595,"u":.94})
            result=cover.make(story,OUT/f"{slug}.jpg")
            reports.append(result)
            with Image.open(OUT/f"{slug}.jpg") as im:
                self.assertEqual(im.size,(1080,1920))
        self.assertEqual(reports[0]["mascot_rig_height"],reports[1]["mascot_rig_height"])
        self.assertEqual(reports[0]["logo"],reports[1]["logo"])
        self.assertNotEqual(reports[0]["mascot_anchor"],reports[1]["mascot_anchor"])
        self.assertNotEqual(reports[0]["mascot_pose"],reports[1]["mascot_pose"])
        (OUT/"reports.json").write_text(json.dumps(reports,indent=2))
        story["cover"]["mascot"]["height"]=999
        with self.assertRaisesRegex(ValueError,"scale is fixed"):
            cover.make(story,OUT/"invalid.jpg")


    def test_actual_custom_set_camera(self):
        import director14, stage14
        story=json.loads((ROOT/"episodes/incursion/story.json").read_text())
        plan=director14.direct(story)
        b=plan["beats"][0]
        f=b["start_frame"]+(b["end_exclusive"]-b["start_frame"])//2
        b["camera_intent"]="locked"
        still, a=stage14.frame(plan,0,f)
        b["camera_intent"]="push"
        moving, v=stage14.frame(plan,0,f)
        self.assertEqual(a["camera"][0],1)
        self.assertGreater(v["camera"][0],1.015)
        self.assertNotEqual(bytes(still.get_data()),bytes(moving.get_data()))
        OUT.mkdir(parents=True,exist_ok=True)
        cover.surface_image(still).resize((540,960)).save(OUT/"camera-locked.jpg")
        cover.surface_image(moving).resize((540,960)).save(OUT/"camera-push.jpg")

    def test_editorial_continuity(self):
        import continuity27
        beats=[{"beat_id":"b01","continuity":{"world":"home","location":"room","transition":"open","why":"wake"}},
               {"beat_id":"b02","continuity":{"world":"home","location":"street","transition":"same","why":"look outside"}}]
        with self.assertRaisesRegex(ValueError,"unexplained location change"):
            continuity27.editorial(beats)
        beats[1]["continuity"].update(transition="travel",why="walk through front door")
        self.assertEqual(continuity27.editorial(beats),2)


    def test_bank_background_production_dispatch(self):
        import director14, stage14, science25
        from tools import studio14
        story=json.loads((ROOT/"episodes/incursion/story.json").read_text())
        story["set"]="bank_sets"
        for b in story["beats"]:
            b.update(scene_ids=["lab"], pose41="turn_front",
                     contact={"actors":[{"name":"cucla","surface":"indoor","action":"stand"}]})
        story["science"]["review_hash"]=science25.digest(story)
        plan=director14.direct(story)
        b=plan["beats"][0]
        b["camera_intent"]="push"
        OUT.mkdir(parents=True,exist_ok=True)
        for asset,(_,surface) in bank_sets.LIVE.items():
            b["scene_ids"]=[asset]
            b["contact"]["actors"][0]["surface"]=surface
            bank_sets.prepare([b],"short")
            f=b["start_frame"]+(b["end_exclusive"]-b["start_frame"])//2
            image, qa=stage14.frame(plan,0,f)
            self.assertEqual(qa["rendered_background"],asset)
            cover.surface_image(image).resize((540,960)).save(OUT/f"production-{asset}.jpg")
        # Exercise the actual full-frame visitor on one short fixture shot.
        b["scene_ids"]=["lab"]
        b["contact"]["actors"][0]["surface"]="indoor"
        bank_sets.prepare([b],"short")
        b["end_exclusive"]=b["start_frame"]+12
        evidence=studio14.visit(plan,0)
        self.assertEqual(evidence["background_frames"],{"lab":12})
        self.assertGreater(evidence["camera_usage"]["zoom_max"],1.015)
        (OUT/"background-proof.json").write_text(json.dumps(evidence,indent=2))
        b["scene_ids"]=["ocean_depth"]
        with self.assertRaisesRegex(ValueError,"underwater"):
            bank_sets.prepare([b],"short")


    def test_adaptive_audio_real_premix(self):
        import director14, science25, quiet33, audio26
        from tools import studio14
        import numpy as np
        import wave
        story=json.loads((ROOT/"episodes/incursion/story.json").read_text())
        story["library_schema"]=1
        story["locked_camera_reason"]="fixture: test audio only"
        for i,b in enumerate(story["beats"]):
            b.update(camera_intent="locked",camera_reason="audio test",
                     continuity={"world":"fixture","location":"test","transition":"open" if not i else "same","why":"audio fixture"})
        # Explicit fixture inputs; do not inherit changing production story audio.
        for b in story["beats"]:
            b.pop("humor",None)
            b["audio_intent"]="auto"
        story["beats"][0]["audio_intent"]="reveal"
        story["beats"][1]["audio_intent"]="step"
        story["beats"][2]["humor"]={"kind":"contrast","reason":"bad news reverses good news"}
        story["science"]["review_hash"]=science25.digest(story)
        plan=director14.direct(story)
        self.assertEqual(plan["beats"][0]["audio_selected"],"reveal")
        self.assertEqual(plan["beats"][2]["audio_selected"],"comic")
        plan["beats"]=plan["beats"][:3]
        plan["frames"]=plan["beats"][-1]["end_exclusive"]
        plan["beats"][-1]["exit"]="end"
        mix,report,_=studio14.premix(plan)
        self.assertEqual(report["audio_edition"],34)
        self.assertEqual([x["rendered"] for x in report["events"]],["reveal","step","comic"])
        self.assertLess(report["comic_cues"][0]["music_rms_after"],report["comic_cues"][0]["music_rms_before"])
        self.assertEqual(audio26.check(plan,mix,report),[])
        report["events"][0]["rendered"]="air"
        self.assertTrue(any("planned accent" in x for x in audio26.check(plan,mix,report)))
        report["events"][0]["rendered"]="reveal"
        OUT.mkdir(parents=True,exist_ok=True)
        with wave.open(str(OUT/"adaptive-audio-sample.wav"),"wb") as wav:
            wav.setnchannels(2);wav.setsampwidth(2);wav.setframerate(48000)
            wav.writeframes((np.clip(mix,-1,1)*32767).astype("<i2").tobytes())
        (OUT/"audio-proof.json").write_text(json.dumps(report,indent=2))
        self.assertFalse(np.array_equal(quiet33.accent("reveal",1),quiet33.accent("comic",1)))


    def test_creative_gate_decoded_video(self):
        import director14, stage14, creative_gate, subprocess, hashlib
        from tools import studio14
        story=json.loads((ROOT/"episodes/incursion/story.json").read_text())
        plan=director14.direct(story)
        b=plan["beats"][0]
        b["end_exclusive"]=b["start_frame"]+12
        plan["beats"]=[b]
        plan["frames"]=12
        OUT.mkdir(parents=True,exist_ok=True)
        video=OUT/"creative-fixture.mp4"
        p=subprocess.Popen(["ffmpeg","-v","error","-y","-f","rawvideo","-pixel_format","bgra","-video_size","1080x1920","-framerate","30","-i","-","-c:v","libx264","-threads","2","-preset","ultrafast","-pix_fmt","yuv420p",str(video)],stdin=subprocess.PIPE)
        try:
            proof=studio14.visit(plan,0,p.stdin)
        finally:
            p.stdin.close()
            self.assertEqual(p.wait(),0)
        technical={"errors":[],"decoded_frames":12,"sha256":hashlib.sha256(video.read_bytes()).hexdigest()}
        report=creative_gate.inspect(plan,[proof],video,technical,OUT/"creative_contact.jpg")
        self.assertEqual(report["status"],"review_required")
        self.assertEqual(report["samples"][0]["frame"],5)
        self.assertEqual(report["summary"]["beats"],1)
        self.assertEqual(report["video_sha256"],technical["sha256"])
        (OUT/"creative-proof.json").write_text(json.dumps(report,indent=2))
        # Exercise the real rendered MP4 -> production evidence -> retention
        # consumer on the same exact bytes. Synthetic bins stay in a temporary bank.
        import sys, shutil
        sys.path.insert(0,str(ROOT))
        from learning.record import record
        from learning.retention import report as retention_report
        with tempfile.TemporaryDirectory() as d:
            root=Path(d)
            slug="fixture"
            work=root/"work"/slug
            work.mkdir(parents=True)
            (root/"episodes"/slug).mkdir(parents=True)
            (root/"episodes"/slug/"story.json").write_text(json.dumps({"version":1,"beats":[]}))
            (work/"bundle").mkdir()
            master_sha=technical["sha256"]
            (work/"bundle/media_manifest.json").write_text(json.dumps({"media":{"master":{"sha256":master_sha,"size_bytes":video.stat().st_size}}}))
            (work/"plan.json").write_text(json.dumps(plan))
            (work/"visual.json").write_text(json.dumps({"plan_sha256":hashlib.sha256((work/"plan.json").read_bytes()).hexdigest(),"video_sha256":master_sha,"rows":[proof]}))
            ffprobe=json.loads(subprocess.check_output(["ffprobe","-v","error","-count_frames","-select_streams","v:0","-show_entries","stream=nb_read_frames,r_frame_rate","-of","json",str(video)]))
            stream=ffprobe["streams"][0]
            self.assertEqual(int(stream["nb_read_frames"]),12)
            (work/"qc.json").write_text(json.dumps({"technical":{**technical,"decoded_frames":int(stream["nb_read_frames"]),"fps":stream["r_frame_rate"]}}))
            (work/"creative_review.json").write_text(json.dumps(report))
            shutil.copyfile(OUT/"creative_contact.jpg",work/"creative_contact.jpg")
            bank=root/"test-bank"
            rec=json.loads(record(root,bank,slug,"1","1","a"*40,"success").read_text())
            self.assertEqual(rec["retention_timeline"]["frames"],12)
            self.assertEqual(rec["retention_timeline"]["master_sha256"],master_sha)
            self.assertEqual(rec["retention_timeline"]["beats"][0]["beat_id"],proof["beat_id"])
            (bank/"audience").mkdir()
            (bank/"audience"/"fixture.json").write_text(json.dumps({"observed_at":"2026-12-13T00:00:00Z","videos":[{"platform":"yt","episode":slug,"version":1,"master_sha256":master_sha,"analytics":{"status":"ok","retention":[{"fraction":i/100,"watch_ratio":1-i/200,"relative":.5} for i in range(1,101)]}}]}))
            observed=retention_report(bank)["episodes"][0]
            self.assertEqual(observed["status"],"exploratory_review")
            self.assertEqual(observed["beats"][0]["bins"],100)
            self.assertEqual(len(observed["review_flags"]),1)
            (OUT/"retention-integration-test.json").write_text(json.dumps({"status":"pass","source":"rendered MP4 fixture, synthetic analytics only","master_sha256":master_sha,"verified_frames":12,"matched_bins":100,"not_production_analytics":True},indent=2))

        with self.assertRaisesRegex(ValueError,"wrong MP4"):
            creative_gate.inspect(plan,[proof],video,dict(technical,sha256="bad"),OUT/"bad.jpg")
        proof.pop("composition_midpoint")
        with self.assertRaisesRegex(ValueError,"missing midpoint"):
            creative_gate.inspect(plan,[proof],video,technical,OUT/"bad.jpg")


    def test_preview_actual_renderer(self):
        import director14, creative_gate
        story=json.loads((ROOT/"episodes/incursion/story.json").read_text())
        plan=director14.direct(story)
        plan["beats"]=plan["beats"][:2]
        OUT.mkdir(parents=True,exist_ok=True)
        report=creative_gate.preview(plan,OUT/"preflight-contact.jpg")
        self.assertEqual(len(report["beats"]),2)
        self.assertEqual([len(b["samples"]) for b in report["beats"]],[3,3])
        self.assertEqual(report["beats"][0]["samples"][0]["frame"],0)
        (OUT/"preflight-proof.json").write_text(json.dumps(report,indent=2))

    def test_stem_balance_reports_only_active_speech(self):
        import numpy as np, audio26
        plan={"frames":30,"beats":[{"beat_id":"a","start_frame":0,"end_exclusive":15},{"beat_id":"b","start_frame":15,"end_exclusive":30}]}
        voice=np.full((48000,1),.1,np.float32)
        bed=np.full((48000,2),.01,np.float32)
        voice[24000:]=0
        report=audio26.balance_report(plan,voice,bed)
        self.assertAlmostEqual(report["beats"][0]["median_voice_over_bed_db"],20,places=1)
        self.assertIsNone(report["beats"][1]["median_voice_over_bed_db"])
        bed[:24000]=.1
        self.assertTrue(audio26.balance_report(plan,voice,bed)["beats"][0]["review"])
        with self.assertRaisesRegex(ValueError,"invalid stem"):
            audio26.balance_report(plan,voice[:-1],bed)


    def test_coastal_v2_road_and_flood_render(self):
        import cairocffi as ca
        import numpy as np
        import incursion_sets as coast
        from PIL import Image
        from cover import surface_image
        def render(t,u,flood,rich):
            surf=ca.ImageSurface(ca.FORMAT_RGB24,1080,1920)
            coast.house(ca.Context(surf),t,flood,u,rich)
            return surface_image(surf).convert("RGB")
        old=render(1,.5,True,False)
        road=render(1,.5,False,True)
        a=render(1,.5,True,True)
        b=render(1.5,.5,True,True)
        early=render(1,0,True,True)
        late=render(1,1,True,True)
        arr=lambda im:np.asarray(im).astype(np.int16)
        self.assertGreater(np.abs(arr(a)[1400:1700,550:1000]-arr(old)[1400:1700,550:1000]).mean(),5)
        self.assertGreater(np.abs(arr(a)[1400:1700,550:1000]-arr(b)[1400:1700,550:1000]).mean(),1)
        self.assertGreater(np.abs(arr(early)[1220:1400,650:1000]-arr(late)[1220:1400,650:1000]).mean(),1)
        self.assertTrue(np.array_equal(arr(a)[900:1278,60:430],arr(road)[900:1278,60:430]))
        OUT.mkdir(parents=True,exist_ok=True)
        for name,img in (("coast-v2-road",road),("coast-v2-flood",a),("coast-v2-late",late),("coast-v1-flood",old)):
            img.resize((540,960)).save(OUT/(name+".jpg"),quality=90)


    def test_pain_episode_real_scene_dispatch(self):
        import director14, stage14
        from library import planner
        story=json.loads((ROOT/"episodes/khong_biet_dau/story.json").read_text())
        planner.validate_story(story)
        plan=director14.direct(story)
        OUT.mkdir(parents=True,exist_ok=True)
        cover.make(story,OUT/"khong-biet-dau-cover.jpg")
        observed=set()
        for i,b in enumerate(plan["beats"]):
            f=(b["start_frame"]+b["end_exclusive"]-1)//2
            surf,qa=stage14.frame(plan,i,f)
            self.assertEqual(qa["rendered_background"],b["scene_ids"][0])
            observed.add(qa["rendered_background"])
            cover.surface_image(surf).resize((270,480)).save(OUT/f"pain-{i+1:02}.jpg")
        self.assertEqual(len(observed),10)


    def test_terminal_frame_covers_entire_decoded_narration(self):
        import autoalign
        import numpy as np
        from tools import finish33
        import wave
        # V1 measured 87.380 s: nearest-frame rounding loses 640 samples.
        n=4194240
        frames=autoalign.frame_bounds([0,3.2,87.38],n)
        self.assertEqual(frames,[0,96,2622])
        self.assertEqual(frames[-1]*1600-n,960)
        self.assertEqual(autoalign.frame_bounds([0,1.0],48000),[0,30])
        self.assertEqual(autoalign.frame_bounds([0,1.01],48480),[0,31])
        with self.assertRaisesRegex(ValueError,"differs"):
            autoalign.frame_bounds([0,1.0],49000)
        # Decode a real 24 kHz PCM WAV through the same ffmpeg path as production.
        with tempfile.TemporaryDirectory() as tmp:
            wav=Path(tmp)/"tail.wav"
            with wave.open(str(wav),"wb") as w:
                w.setnchannels(1);w.setsampwidth(2);w.setframerate(24000)
                w.writeframes(np.full(24240,1000,dtype="<i2").tobytes())
            pcm=finish33.decode(wav,1)
            end=autoalign.frame_bounds([0,1.01],len(pcm))[-1]*1600
            padded=np.pad(pcm,((0,end-len(pcm)),(0,0)))
            self.assertTrue(np.array_equal(padded[:len(pcm)],pcm))
            self.assertLess(end-len(pcm),1600)
            self.assertTrue(np.all(padded[len(pcm):]==0))


    def test_grounded_turn_and_stair_path(self):
        import pain_sets,cast41
        self.assertEqual(pain_sets.stair_path(0)[1],920)
        self.assertEqual(pain_sets.stair_path(1)[1],1248)
        ys=[pain_sets.stair_path(i/100)[1] for i in range(101)]
        self.assertTrue(all(a<=b for a,b in zip(ys,ys[1:])))
        for pose in ("turn_front","turn_back","look_back","butt_wiggle"):
            states=[cast41.grounded_turn(pose,i/100,i/30,{}) for i in range(101)]
            self.assertTrue(all(0<=s.yaw<.5 and 0<=s.head_yaw<.5 for s in states))
            self.assertTrue(all(abs(a.yaw-b.yaw)<.06 for a,b in zip(states,states[1:])))


    def test_ring_episode_scene_geometry(self):
        import director14,stage14,ring_sets
        from library import planner
        story=json.loads((ROOT/"episodes/vanh_dai_trai_dat/story.json").read_text())
        planner.validate_story(story)
        plan=director14.direct(story)
        OUT.mkdir(parents=True,exist_ok=True)
        cover.make(story,OUT/"ring-cover.jpg")
        seen=set()
        for j,b in enumerate(plan["beats"]):
            for f in (b["start_frame"],(b["start_frame"]+b["end_exclusive"]-1)//2,b["end_exclusive"]-1):
                surf,qa=stage14.frame(plan,j,f)
                self.assertEqual(qa["rendered_background"],b["scene_ids"][0])
                seen.add(qa["rendered_background"])
            cover.surface_image(surf).resize((270,480)).save(OUT/f"ring-{j+1:02}.jpg")
        self.assertEqual(len(seen),11)
        self.assertGreater(len(ring_sets.arcpts(1.9,29)),50)
        self.assertEqual(ring_sets.window_motion(0),0)
        self.assertEqual(ring_sets.window_motion(1),1)

    def test_short_cover_measured_clearance(self):
        story=json.loads((ROOT/"episodes/arthropleura/story.json").read_text())
        OUT.mkdir(parents=True,exist_ok=True)
        r=cover.make(story,OUT/"arthropleura-safe-cover.jpg")
        self.assertGreaterEqual(r["title_gap_px"],22)
        self.assertGreaterEqual(r["title_bounds"][1],440)
        self.assertLessEqual(r["yellow_panel_bounds"][3],r["mascot_bounds"][1]-20)
        self.assertLessEqual(r["logo_bounds"][3]+16,r["title_bounds"][1])
        with Image.open(OUT/"arthropleura-safe-cover.jpg") as im:
            im.crop((0,420,1080,1500)).save(OUT/"arthropleura-square-crop.jpg")

    def test_smooth_short_world_and_clock(self):
        import director14,stage14,science25,cinema24
        story=json.loads((ROOT/"episodes/arthropleura/story.json").read_text())
        story["editing_standard"]="smooth_v2"
        story["science"]["review_hash"]=science25.digest(story)
        plan=director14.direct(story)
        beats=plan["beats"]
        for b in beats:
            self.assertAlmostEqual(cinema24.set_lens(b,0)[0],1)
            self.assertAlmostEqual(cinema24.set_lens(b,1)[0],1)
        # Real renderer: use a boundary with different shot but no protected reveal.
        j=next(j for j in range(1,len(beats)) if stage14._transition_weight(plan,j,beats[j]["start_frame"])>0)
        b=beats[j];a=b["start_frame"]
        weights=[stage14._transition_weight(plan,j,a+i) for i in range(7)]
        self.assertTrue(all(x>=y for x,y in zip(weights,weights[1:])))
        self.assertEqual(weights[-1],0)
        OUT.mkdir(parents=True,exist_ok=True)
        for k,f in [(j-1,a-1),(j,a),(j,a+2),(j,a+5),(j,a+6)]:
            s,qa=stage14.frame(plan,k,f)
            self.assertTrue(qa["boxes"])
            cover.surface_image(s).resize((270,480)).save(OUT/f"transition-{f}.jpg")
        self.assertAlmostEqual((a/(plan["frames"]-1))-((a-1)/(plan["frames"]-1)),1/(plan["frames"]-1))
        for j,b in enumerate(beats):
            if b.get("protected_reveal"):
                self.assertEqual(stage14._transition_weight(plan,j,b["start_frame"]),0)

    def test_cinematic_bank_layers_and_bilingual_lookup(self):
        import cinematic_bank as CB
        import sys
        sys.path.insert(0,str(ROOT))
        from library import planner
        from PIL import Image
        import numpy as np
        recipes=CB.RECIPES
        self.assertGreaterEqual(len(recipes),30)
        self.assertEqual(set(r["series"] for r in recipes.values()),{s["id"] for s in planner.load("topics.json")["series"]})
        self.assertTrue(all(len(r["cinematic"])>=2 for r in planner.background_plan()))
        for id,r in recipes.items():
            self.assertTrue(any(a["id"]==id for a in planner.search(id,kind="background",limit=20)))
            surface=ca.ImageSurface(ca.FORMAT_RGB24,1080,1920)
            CB.render(ca.Context(surface),id,2)
            image=cover.surface_image(surface)
            self.assertGreater(len(image.resize((30,50)).getcolors(2000)),30,id)
            fx=ca.ImageSurface(ca.FORMAT_ARGB32,1080,1920)
            CB.render(ca.Context(fx),id,2,("fx",))
            fx.flush()
            alpha=np.ndarray((1920,1080,4),np.uint8,buffer=fx.get_data())[:,:,3]
            self.assertEqual(int(alpha.min()),0)
            self.assertGreater(int(alpha.max()),0,id)
            self.assertEqual(id in bank_sets.LIVE,bool(r["surface"]))
        self.assertTrue(any(a["id"]=="coastal_storm" for a in planner.search("sóng biển",limit=15)))
        self.assertTrue(any(a["id"]=="coastal_storm" for a in planner.search("coastal storm",limit=15)))
        self.assertGreaterEqual(len(CB.PROP_RECIPES),12)
        for id,p in CB.PROP_RECIPES.items():
            s=ca.ImageSurface(ca.FORMAT_ARGB32,600,600)
            CB._prop(ca.Context(s),p["kind"],300,345,1.6,2.)
            s.flush();alpha=np.ndarray((600,600,4),np.uint8,buffer=s.get_data())[:,:,3]
            self.assertEqual(int(alpha.min()),0,id)
            self.assertGreater(int(alpha.max()),0,id)
            self.assertTrue(any(a["id"]==id for a in planner.search(id,kind="asset",limit=20)))
