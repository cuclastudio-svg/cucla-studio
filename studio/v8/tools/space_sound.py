"""V8.3. One flash, two soundtracks. A visual science sketch at native 30 fps."""

from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import sys, subprocess
from math import sin, cos, pi

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import world, wordmark, nova, studio_props, speaker, earth, foley83
from ink import *
from comedy import hit
import assets
import numpy as np

# Title, beat, action and secondary text use a common 30 fps clock.
CUTS = [
    (0, 8, "SAO NỔ", "MÀ IM RE?", 0.83, "flash"),
    (90, 2, "LOA HỎNG", "RỒI À?", 0.32, "radio"),
    (180, 4, "KHÔNG KHÍ", "TRUYỀN ÂM", 0.25, "air"),
    (300, 2, "CHÂN KHÔNG", "KHÔNG TRUYỀN ÂM", 0.24, "vacuum"),
    (420, 8, "ÁNH SÁNG", "VẪN ĐI QUA!", 0.42, "light"),
    (525, 0, "THẾ TIẾNG NỔ", "TRONG PHIM?", 0.31, "clap"),
    (615, 8, "THÊM VÀO", "LÚC DỰNG!", 0.66, "replay"),
    (705, 3, "BẢN GIÁ RẺ", "CẠP CẠP!", 0.95, "duck"),
]


def title(c, vertical, j, t):
    _, _, h1, h2, at, mode = CUTS[j]
    if j == 1 and t >= 1.6:
        h1, h2, at = "Ơ KÌA,", "VẪN KÊU!", 1.9
    x, y = (512, 380) if vertical else (116, 411)
    maxw = 833 if vertical else 788
    size = 111 if vertical else 122
    dx = (1 - punch(t / 0.26)) * 37
    label(c, h1, x + dx, y, size, W, "black", maxw, "m" if vertical else "l", 5)
    if t >= at:
        _, width, height, _ = mask(h2, size, "black", maxw - 44)
        z = 0.81 + 0.19 * punch((t - at) / 0.17)
        c.save()
        c.translate(x, y + (173 if vertical else 187))
        c.scale(z, z)
        if vertical:
            c.translate(-width / 2 - 28, 0)
        rect(c, 10, 10 - height / 2 - 20, width + 56, height + 40, N, 0.93)
        rect(c, 0, -height / 2 - 20, width + 56, height + 40, Y)
        label(c, h2, 28, 0, size, N, "black", maxw - 44)
        c.restore()
    if not vertical:
        for k in range(len(CUTS)):
            rect(c, 118 + 48 * k, 898, 39, 7, Y if k <= j else "566588")


def light(c, t):
    # Stylised light pulses cross the space between the star and the globe.
    c.save()
    c.translate(-251, -125)
    c.scale(0.43, 0.43)
    nova.draw(c, 1.13 + t * 0.48)
    c.restore()
    for j in range(4):
        k = (t * 0.74 + j * 0.25) % 1
        if j * 0.25 > t * 0.74 and t < 1.02:
            continue
        u = -181 + 338 * k
        v = -90 + 169 * k
        glow(c, u, v, 85, Y, 0.58)
        line(c, [(u - 80, v - 40), (u, v)], Y, 8, 0.62)
        line(c, [(u - 36, v - 18), (u, v)], W, 5)
        world.star(c, u, v, 22, W)
    c.save()
    c.translate(205, 112)
    c.scale(0.65, 0.65)
    glow(c, 0, 0, 356, C, 0.72)
    earth._globe(c, t)
    earth._rim(c, 263, "7BEFFF", 6, 0.83)
    c.restore()
    if t > 1.08:
        glow(c, 57, 42, 109, "FFF784", 0.6 + 0.2 * sin(t * 17))


def cinema(c, t):
    # Film sprockets distinguish the replay even on mute.
    for sign in (-1, 1):
        y = sign * 342
        rect(c, -416, y - 21, 832, 42, N, 0.89)
        for i in range(17):
            x = -405 + 49 * i + (t * 110) % 49
            if x < 396:
                rect(c, x, y - 9, 25, 18, "B0C1DF", 0.89)


def frame(n, vertical):
    w, h = (1080, 1920) if vertical else (1920, 1080)
    j = max(k for k, v in enumerate(CUTS) if n >= v[0])
    start, bg, _, _, _, mode = CUTS[j]
    t = (n - start) / 30
    s = ca.ImageSurface(ca.FORMAT_RGB24, w, h)
    c = ca.Context(s)
    cx, cy = (510, 1050) if vertical else (1380, 532)
    world.draw(c, bg, n / 30, w, h, cx, cy)
    wordmark.draw(c, 305 if vertical else 112, 151 if vertical else 98, 450)
    c.save()
    c.translate(cx, cy)
    if mode in ("flash", "replay"):
        if mode == "replay":
            cinema(c, t)
            k = hit(t, 0.78, 0.134)
            c.translate(11 * k * sin(t * 63), 9 * k * sin(t * 83))
        z = 1.04 if vertical else 1.16
        if mode == "replay":
            z = 0.94
        c.scale(z, z)
        nova.draw(c, t)
    elif mode in ("radio", "duck", "clap"):
        c.save()
        c.translate(-20, 392)
        c.scale(1, 0.09)
        dot(c, 0, 0, 255, N, 0.66)
        c.restore()
        c.scale(1.98, 1.98)
        c.translate(-223, -239)
        studio_props.draw(c, mode, t)
    elif mode in ("air", "vacuum"):
        if vertical:
            c.translate(0, -92)
        # Darken the experimental area in both cases. No graphical particles
        # from the background should be mistaken for air in the vacuum.
        glow(c, 0, 0, 555, N, 0.98)
        glow(c, 0, 0, 355, N, 0.72)
        c.scale(1.04 if vertical else 1.11, 1.04 if vertical else 1.11)
        speaker.draw(c, t, mode == "vacuum")
    else:
        c.translate(0, -75 if vertical else -60)
        light(c, t)
    c.restore()
    title(c, vertical, j, t)
    if j in (2, 3):
        lines = (
            ("Màng loa rung làm các phân tử khí", "dao động và truyền âm tới micro.")
            if j == 2
            else (
                "Màng loa vẫn rung, nhưng không có",
                "hạt vật chất để truyền dao động.",
            )
        )
        x, y = (510, 1306) if vertical else (1375, 838)
        for row, txt in enumerate(lines):
            label(
                c,
                txt,
                x,
                y + 65 * row,
                48 if vertical else 43,
                W if row == 0 else C,
                "inter",
                844,
                "m",
                4,
            )
    if j == 4:
        for row, txt in enumerate(
            ("Khí giữa các sao quá loãng để ta", "nghe được tiếng nổ từ xa.")
        ):
            label(
                c,
                txt,
                510 if vertical else 1375,
                (1350 if vertical else 824) + 62 * row,
                48 if vertical else 43,
                W if row == 0 else C,
                "inter",
                844,
                "m",
                4,
            )
    s.flush()
    return s


def motion(root, mode, name):
    args = (
        "ffmpeg -y -v error -f rawvideo -pix_fmt bgra -s 600x600 -r 30 -i - -an -filter_threads 1 -vf format=gbrap,unpremultiply=inplace=1,format=yuva420p -c:v libvpx-vp9 -threads 2 -deadline good -cpu-used 5 -row-mt 1 -crf 19 -b:v 0 -pix_fmt yuva420p"
    ).split() + [str(root / (name + ".webm"))]
    with subprocess.Popen(args, stdin=subprocess.PIPE) as enc:
        for n in range(120):
            s = ca.ImageSurface(ca.FORMAT_ARGB32, 600, 600)
            c = ca.Context(s)
            c.scale(1.25, 1.25)
            studio_props.draw(c, mode, n / 30)
            s.flush()
            alpha = np.frombuffer(s.get_data(), np.uint8).reshape(600, 600, 4)[:, :, 3]
            if alpha[[0, -1], :].any() or alpha[:, [0, -1]].any():
                raise ValueError((mode, n, "bounds"))
            enc.stdin.write(s.get_data())
        enc.stdin.close()
        if enc.wait():
            raise RuntimeError(name)


def export(out):
    dst = out / "assets"
    dst.mkdir(exist_ok=True, parents=True)
    for j, (mode, t) in enumerate([("radio", 1.98), ("clap", 0.4), ("duck", 1.11)]):

        def draw(c):
            c.scale(3, 3)
            studio_props.draw(c, mode, t)

        motion(dst, mode, str(18 + j) + "-" + mode)
        assets.export(dst, str(18 + j) + "-" + mode, 1440, 1440, draw)


def render(item):
    out, vertical = item
    name = "CucLa_V83_" + ("9x16" if vertical else "16x9")
    wh = "1080x1920" if vertical else "1920x1080"
    args = (
        "ffmpeg -y -v error -f rawvideo -pix_fmt bgra -s".split()
        + [wh, "-r", "30", "-i", "-", "-i", str(out / "mix.wav")]
        + (
            "-filter_threads 1 -c:v libx264 -threads 3 -preset veryfast -tune animation -crf 16 -pix_fmt yuv420p -c:a aac -b:a 192k -movflags +faststart"
        ).split()
        + [str(out / (name + ".mp4"))]
    )
    with subprocess.Popen(args, stdin=subprocess.PIPE) as p:
        for n in range(780):
            s = frame(n, vertical)
            p.stdin.write(s.get_data())
            if n == 49:
                s.write_to_png(str(out / (name + ".png")))
        p.stdin.close()
        if p.wait():
            raise RuntimeError(name)
    return name


if __name__ == "__main__":
    out = Path(sys.argv[1])
    export(out)
    foley83.score(out)
    with ProcessPoolExecutor(2) as pool:
        print(list(pool.map(render, [(out, True), (out, False)])))
