"""Side-by-side crops from the two delivered portrait masters, frame for frame."""

from pathlib import Path
import subprocess, sys, tempfile, json

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import wordmark
from ink import ca, W, Y, N, label, rect

# Frame numbers are half-open. Keep both columns on precisely the same frame.
CUTS = [
    (48, 111, "NHẮM MẮT ƯỚC", True),
    (303, 360, "ỦA, AI THỔI?", True),
    (645, 719, "Ù TAI RỒI!", False),
    (1035, 1110, "ĐỌC ĐẾN ĐÂU RỒI?", False),
    (1641, 1740, "NGHĨ RA RỒI!", True),
    (2038, 2100, "THẮP HAI LẦN, THỔI MỘT LẦN", True),
]


def backing(path, i, title):
    s = ca.ImageSurface(ca.FORMAT_RGB24, 1600, 900)
    c = ca.Context(s)
    rect(c, 0, 0, 1600, 900, N)
    wordmark.draw(c, 60, 22, 238)
    label(c, title, 800, 49, 44, W, "black", 926, "m")
    label(c, f"0{i+1}   /   0{len(CUTS)}", 1540, 49, 29, Y, "black", 191, "r")
    for j in range(len(CUTS)):
        rect(c, 60 + 247 * j, 89, 241, 6, Y if j <= i else "31415C")
    for x, txt, col, fg in [(60, "V10", "213350", W), (820, "V12", Y, N)]:
        rect(c, x, 820, 720, 62, col)
        label(c, txt, x + 360, 851, 35, fg, "black", 540, "m")
    s.write_to_png(str(path))


def run(old, out):
    sources = [old / "Oxy_V10_B_short.mp4", out / "Oxy_V12_B_short.mp4"]
    with tempfile.TemporaryDirectory(dir=out) as folder:
        folder = Path(folder)
        parts = []
        for i, (a, b, title, large) in enumerate(CUTS):
            png = folder / f"{i}.png"
            backing(png, i, title)
            crop = "814:814:102:626" if large else "322:322:58:1182"
            filters = []
            inputs = []
            for j, src in enumerate(sources):
                inputs += ["-ss", str(a / 30), "-threads", "2", "-i", str(src)]
                filters.append(
                    f"[{j}:v]trim=end_frame={b-a},setpts=PTS-STARTPTS,crop={crop},scale=720:720:flags=lanczos,setsar=1[v{j}]"
                )
            inputs += ["-loop", "1", "-framerate", "30", "-i", str(png)]
            filters += [
                "[2:v][v0]overlay=60:100:shortest=1[bg]",
                "[bg][v1]overlay=820:100:shortest=1[clip]",
                f"[1:a]atrim=end_sample={(b-a)*1600},asetpts=PTS-STARTPTS,afade=t=in:d=0.021,afade=t=out:st={(b-a)/30-.04}:d=0.04[sound]",
            ]
            part = folder / f"{i}.mov"
            subprocess.run(
                [
                    "ffmpeg",
                    "-v",
                    "error",
                    "-xerror",
                    "-y",
                    *inputs,
                    "-filter_complex_threads",
                    "3",
                    "-filter_complex",
                    ";".join(filters),
                    "-map",
                    "[clip]",
                    "-map",
                    "[sound]",
                    "-c:v",
                    "libx264",
                    "-threads",
                    "4",
                    "-crf",
                    "15",
                    "-preset",
                    "veryfast",
                    "-pix_fmt",
                    "yuv420p",
                    "-c:a",
                    "pcm_s16le",
                    str(part),
                ],
                check=True,
            )
            parts.append(f"file '{part.name}'\nduration {(b-a)/30:.8f}\n")
        listing = folder / "parts.txt"
        listing.write_text("".join(parts))
        dest = out / "CucLa_V10_V12.mp4"
        subprocess.run(
            [
                "ffmpeg",
                "-v",
                "error",
                "-y",
                "-f",
                "concat",
                "-safe",
                "1",
                "-i",
                str(listing),
                "-c:v",
                "copy",
                "-c:a",
                "aac",
                "-b:a",
                "224k",
                "-ar",
                "48000",
                "-movflags",
                "+faststart",
                str(dest),
            ],
            check=True,
        )
        streams = json.loads(
            subprocess.check_output(
                ["ffprobe", "-v", "error", "-show_streams", "-of", "json", str(dest)]
            )
        )["streams"]
        if (
            int(streams[0]["nb_frames"]) != sum(b - a for a, b, *_ in CUTS)
            or abs(float(streams[0]["duration"]) - float(streams[1]["duration"])) > 0.02
        ):
            raise ValueError("Montage duration")


if __name__ == "__main__":
    run(*(Path(p).resolve() for p in sys.argv[1:]))
