"""V8.1 identity masters. All poses and marks come from the production rig."""

import sys, subprocess
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import avatar as a, wordmark as wm, world
from ink import *

POSES = [
    ("01-Giu-quan", 0, 1.49),
    ("02-Doc-sach", 5, 1.55),
    ("03-Kinh-lup", 2, 1.66),
    ("04-Thi-nghiem", 7, 1.69),
    ("05-Giai-thich", 3, 1.46),
]


def export(root, name, w, h, draw):
    s = ca.SVGSurface(str(root / (name + ".svg")), w, h)
    try:
        if hasattr(s, "set_document_unit"):
            s.set_document_unit(ca.SVG_UNIT_PX)
        draw(ca.Context(s))
    finally:
        s.finish()
    img = ca.ImageSurface(ca.FORMAT_ARGB32, w, h)
    draw(ca.Context(img))
    img.write_to_png(str(root / (name + ".png")))


def plate(root):
    s = ca.ImageSurface(ca.FORMAT_RGB24, 2240, 878)
    c = ca.Context(s)
    world.draw(c, 8, 1.4, 2240, 878, 1250, 450)
    wm.draw(c, 78, 40, 612)
    label(c, "CỤC LẠ", 2154, 96, 60, W, "black", 680, "r")
    label(c, "Một tay luôn giữ cạp quần.", 2154, 168, 38, C, "inter", 920, "r")
    line(c, [(86, 221), (2154, 221)], C, 2, 0.32)
    for j, (_, i, t) in enumerate(POSES):
        cx = 279 + 423 * j
        x = cx - (175 if j == 0 else 204)
        c.save()
        c.translate(x + 165, 701)
        c.scale(1, 0.105)
        dot(c, 0, 0, 138, N, 0.65)
        c.restore()
        a.draw(c, x, 290, 440, i, t)
        label(
            c,
            ["GIỮ QUẦN", "ĐỌC SÁCH", "SOI KỸ", "THÍ NGHIỆM", "GIẢI THÍCH"][j],
            cx,
            779,
            39,
            Y,
            "black",
            380,
            "m",
        )
    s.write_to_png(str(root / "CucLa_V81.png"))


def clips(root):
    for name, i, t in POSES:
        path = root / (name + ".webm")
        args = [
            "ffmpeg",
            "-y",
            "-v",
            "error",
            "-f",
            "rawvideo",
            "-pix_fmt",
            "bgra",
            "-s",
            "630x660",
            "-r",
            "30",
            "-i",
            "-",
            "-an",
            "-vf",
            "format=gbrap,unpremultiply=inplace=1,format=yuva420p",
            "-c:v",
            "libvpx-vp9",
            "-threads",
            "3",
            "-deadline",
            "good",
            "-cpu-used",
            "5",
            "-row-mt",
            "1",
            "-crf",
            "19",
            "-b:v",
            "0",
            "-pix_fmt",
            "yuva420p",
            str(path),
        ]
        with subprocess.Popen(args, stdin=subprocess.PIPE) as enc:
            for f in range(120):
                s = ca.ImageSurface(ca.FORMAT_ARGB32, 630, 660)
                a.draw(ca.Context(s), 0, 0, 660, i, f / 30)
                s.flush()
                enc.stdin.write(s.get_data())
            enc.stdin.close()
            if enc.wait() != 0:
                raise ValueError(name)
        print("Animated pose", name, flush=True)


def create(out):
    root = out / "assets"
    root.mkdir(exist_ok=True, parents=True)
    export(root, "Avatar", 1200, 1200, lambda c: a.face(c, 0, 0, 1200))
    for dark, n in [(False, "Trang"), (True, "Den")]:
        export(
            root,
            "cucla.studio-" + n,
            2000,
            470,
            lambda c: wm.draw(c, 0, 10, 2000, dark),
        )
    for name, i, t in POSES:
        export(root, name, 1680, 1760, lambda c: a.draw(c, 0, 0, 1760, i, t))
    plate(out)
    clips(root)


if __name__ == "__main__":
    create(Path(sys.argv[1]))
