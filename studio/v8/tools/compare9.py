"""Sequential A/B of the same 10 seconds. Labels describe the 70s mixes."""

import sys, subprocess, json
from pathlib import Path
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import ink

root = Path(sys.argv[1]).resolve()
font = ink.PATH / ink.FONTS["black"][0]
dest = root / "Oxy_V9_AB.mp4"
args = "ffmpeg -y -v error -filter_complex_threads 2".split()
parts = []
for j, m in enumerate("AB"):
    args += "-threads 2 -ss 8 -t 10 -i".split() + [str(root / f"Oxy_V9_{m}_short.mp4")]
    count = json.loads((root / m / "events.json").read_text())["sfx_count"]
    parts += [
        f"[{j}:v]setpts=PTS-STARTPTS,drawbox=x=96:y=1594:w=864:h=118:color=0x070f22:t=fill,drawtext=fontfile='{font}':text='{m}   /   {count} HIỆU ỨNG TRONG 70 GIÂY':fontsize=40:fontcolor=0xffc700:x=(w-text_w)/2:y=1625[v{j}]",
        f"[{j}:a]asetpts=PTS-STARTPTS,afade=t=in:d=0.025,afade=t=out:st=9.96:d=0.04[a{j}]",
    ]
parts.append("[v0][a0][v1][a1]concat=n=2:v=1:a=1[v][a]")
args += (
    ["-filter_complex", ";".join(parts), "-map", "[v]", "-map", "[a]"]
    + "-r 30 -fps_mode cfr -vcodec libx264 -preset veryfast -crf 17 -threads 5 -pix_fmt yuv420p -acodec aac -b:a 192k -movflags +faststart".split()
    + [str(dest)]
)
subprocess.run(args, check=True)
v, a = json.loads(
    subprocess.check_output(
        ["ffprobe", "-v", "error", "-show_streams", "-of", "json", str(dest)]
    )
)["streams"]
assert (
    v["nb_frames"] == "600"
    and v["avg_frame_rate"] == "30/1"
    and float(v["duration"]) == float(a["duration"]) == 20
)


def signal(p, at, d):
    data = subprocess.check_output(
        [
            "ffmpeg",
            "-v",
            "error",
            "-xerror",
            "-ss",
            str(at),
            "-t",
            str(d),
            "-i",
            str(p),
            "-vn",
            "-ar",
            "16000",
            "-ac",
            "1",
            "-f",
            "f32le",
            "-",
        ]
    )
    return np.frombuffer(data, "<f4")


clip = signal(dest, 0, 20)
for j, m in enumerate("AB"):
    ref = signal(root / f"Oxy_V9_{m}_short.mp4", 8, 10)
    correlation = np.corrcoef(clip[j * 160000 : (j + 1) * 160000], ref)[0, 1]
    print(m, correlation)
    assert correlation > 0.985
subprocess.run(
    ["ffmpeg", "-xerror", "-v", "error", "-i", str(dest), "-f", "null", "-"], check=True
)
