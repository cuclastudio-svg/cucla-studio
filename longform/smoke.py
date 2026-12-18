"""Native full-frame, two-shot layout/audio sample. No narration or publication."""
import sys,json,subprocess
from pathlib import Path
import numpy as np
from scipy.io.wavfile import write
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
sys.path.insert(0,str(ROOT/"studio/v8"))
from cover import surface_image
import quiet33,continuity27,presence15
from longform.fullframe import frame,L
def run(out):
    out.mkdir(parents=True,exist_ok=True)
    clips=[("valley","THẾ GIỚI CỔ ĐẠI","Mọi thứ bắt đầu từ một buổi sáng bình thường.","look_back"),("tundra","KỶ BĂNG HÀ","Một thế giới khác đang chờ được khám phá.","turn_front")]
    n=120;total=n*len(clips);raw=out/"picture.mp4";master=out/"longform-layout-v1.mp4"
    args=["ffmpeg","-y","-v","error","-f","rawvideo","-pix_fmt","bgra","-s","1920x1080","-r","30","-i","-","-an","-c:v","libx264","-preset","veryfast","-crf","18","-threads","2","-pix_fmt","yuv420p",str(raw)]
    proofs=[]
    with subprocess.Popen(args,stdin=subprocess.PIPE) as enc:
        try:
            for j,(scene,ann,sub,pose) in enumerate(clips):
                b=dict(beat_id=f"b{j+1:02}",start_frame=j*n,end_exclusive=(j+1)*n,pose=pose,place="ridge")
                evidence=presence15.Evidence(b);sequence=continuity27.Sequence(b)
                for f in range(n):
                    surf,qa=frame(scene,f,n,ann if f<75 else "",sub,pose)
                    evidence.add(j*n+f,qa);sequence.add(j*n+f,surf)
                    if f in (0,n//2,n-1):surface_image(surf).convert("RGB").save(out/f"{scene}-{f:03}.jpg",quality=90)
                    enc.stdin.write(surf.get_data())
                proofs.append(dict(evidence.finish(),**sequence.finish()))
            enc.stdin.close()
            if enc.wait():raise RuntimeError("encode")
        except BaseException:
            enc.kill();raise
    continuity27.boundaries(proofs)
    # Shared original synthesizer, varied pace and a restrained cue at the cut.
    music,_=quiet33.score(total*1600,brisk=False)
    cue=quiet33.effect("swish",42)
    quiet33.place(music,4*48000-2400,cue*.32,0)
    write(out/"score.wav",48000,np.clip(music,-1,1).astype(np.float32))
    subprocess.run(["ffmpeg","-y","-v","error","-i",str(raw),"-i",str(out/"score.wav"),"-c:v","copy","-af","loudnorm=I=-15:TP=-1.5:LRA=11","-c:a","aac","-b:a","192k","-movflags","+faststart",str(master)],check=True)
    streams=json.loads(subprocess.check_output(["ffprobe","-v","error","-show_streams","-of","json",str(master)]))["streams"]
    video=next(v for v in streams if v["codec_type"]=="video");audio=next(v for v in streams if v["codec_type"]=="audio")
    assert (video["width"],video["height"],video["avg_frame_rate"],int(video["nb_frames"]))==(1920,1080,"30/1",total)
    assert audio["codec_name"]=="aac"
    subprocess.run(["ffmpeg","-v","error","-xerror","-i",str(master),"-f","null","-"],check=True)
    (out/"smoke_report.json").write_text(json.dumps(dict(status="technical_fixture",layout=L["id"],format="longform",dimensions=[1920,1080],fps=30,frames=total,proof={"clip":master.name,"shots":proofs},voice_generated=False,original_score=True,registered=False,published=False),indent=2))
    print("NATIVE FULL FRAME SMOKE OK",total,"frames; original score; no voice or publishing",flush=True)
if __name__=="__main__":run(ROOT/"work/longform-smoke")
