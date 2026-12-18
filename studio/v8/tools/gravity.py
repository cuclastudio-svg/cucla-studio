"""A visual gag about gravity. Full shot throughout, no voice or external assets."""

import sys, subprocess
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import world, wordmark, comedy, mix, avatar
from ink import *

SHOTS = [
    (0, "idea", 8, "TRỌNG LỰC", "LÀ GÌ?", 0.24),
    (2, "apple", 4, "BUÔNG TAY…", "TÁO RƠI!", 1.86),
    (6, "side", 2, "THÊM MỘT", "VÍ DỤ ĐI!", 0.23),
    (8, "turn", 2, "ĐỂ THẦY", "VẼ…", 0.31),
    (12, "shock", 2, "VẪN ĐANG", "QUAY HẢ?", 0.56),
    (14, "panic", 8, "CẮT!", "CẮT MAU!", 0.32),
]


NIGHT = [
    (0, "coffee", 8, "ĐÊM NAY", "HỌC TỚI SÁNG!", 0.35),
    (2.5, "fan", 4, "BẬT QUẠT", "CHO TỈNH.", 0.56),
    (5, "sneeze", 4, "HẮT…", "XÌ!", 1.8),
    (8, "fail", 5, "PHA THÊM", "LY NỮA…", 0.47),
    (10.5, "tiptoe", 0, "RÓN RÉN", "LẤY SÁCH.", 0.49),
    (13, "book", 0, "ĐỌC HẾT", "MỘT CHƯƠNG?", 0.44),
    (15, "sleep", 8, "HẾT MỖI", "CÁI TỰA.", 1.03),
]


def frame(n, vertical, night=False):
    shots = NIGHT if night else SHOTS
    w, h = (1080, 1920) if vertical else (1920, 1080)
    now = n / 30
    j = max(j for j, k in enumerate(shots) if k[0] <= now)
    start, mode, bg, first, second, cue = shots[j]
    t = now - start
    s = ca.ImageSurface(ca.FORMAT_RGB24, w, h)
    c = ca.Context(s)
    cx, floor, scale = (508, 1452, 1.97) if vertical else (1370, 975, 2.02)
    world.draw(c, bg, now, w, h, cx, floor - 430)
    wordmark.draw(c, 305 if vertical else 122, 156 if vertical else 99, 450)
    if mode == "turn" and t >= 1.57:
        first, second, cue = "VÍ DỤ 2", "CẠP CẠP!", 1.87
    x, y = (516, 389) if vertical else (128, 442)
    size = 111 if vertical else 118
    limit = 821 if vertical else 756
    dx = (1 - punch(t / 0.22)) * 32
    label(c, first, x + dx, y, size, W, "black", limit, "m" if vertical else "l", 5)
    if t >= cue:
        z = 0.8 + 0.2 * punch((t - cue) / 0.19)
        _, width, height, _ = mask(second, size, "black", limit - 45)
        c.save()
        c.translate(x, y + (171 if vertical else 190))
        c.scale(z, z)
        if vertical:
            c.translate(-width / 2 - 28, 0)
        rect(c, 10, 10 - height / 2 - 21, width + 56, height + 42, N, 0.8)
        rect(c, 0, -height / 2 - 21, width + 56, height + 42, Y)
        label(c, second, 28, 0, size, N, "black", limit - 45)
        c.restore()
    if not vertical:
        for k in range(len(shots)):
            rect(c, 131 + 52 * k, 886, 43, 8, Y if k <= j else "546683")
    if mode == "panic":
        cx += -90 * math.sin(t * 2.6) + 1030 * smooth((t - 1.09) / 0.8)
    c.save()
    c.translate(cx - 13, floor)
    c.scale(1, 0.1)
    dot(c, 0, 0, 269, N, 0.65)
    c.restore()
    c.save()
    c.translate(cx - 231 * scale, floor - 437 * scale)
    c.scale(scale, scale)
    if mode == "book":
        avatar.draw(c, 40, 27, 440, 5, t)
    else:
        comedy.draw(c, mode, t)
    c.restore()
    s.flush()
    return s


def slide(start, end, d, amplitude, rasp=0):
    t = mix.axis(d)
    hz = start + (end - start) * (t / d) ** 1.3
    phase = np.cumsum(hz) * mix.TAU / mix.SR
    y = np.sin(phase + rasp * np.sin(2 * phase + 0.4 * np.sin(80 * t)))
    return amplitude * mix.env(t, 0.016, 0.055) * y


def score(root):
    rng = np.random.default_rng(82)
    a = np.zeros((16 * mix.SR, 2), np.float32)
    mix.section(1, 0, 9.1, a, rng)
    mix.section(3, 11.56, 14, a, rng)
    mix.section(2, 14, 16, a, rng)
    for at, key in [
        (2, "engine"),
        (6, "fire"),
        (8.47, "water"),
        (10.8, "return"),
        (11.3, "pressure"),
        (14, "sky"),
        (15.54, "pressure"),
    ]:
        mix.transition(a, at, key, rng)
    put = lambda at, y, p=0: mix.place(a, at, y, p)
    for at, note in [
        (0.29, 71),
        (0.51, 78),
        (6.23, 78),
        (6.79, 65),
        (8.91, 71),
        (12.57, 55),
        (12.66, 50),
        (14.03, 73),
        (14.34, 76),
    ]:
        put(at, mix.pulse(note, 0.42, 0.165))
    put(3.26, slide(860, 155, 0.59, 0.069), 0.24)
    for at, level in [(3.86, 1), (4.17, 0.63), (4.34, 0.37)]:
        put(at, mix.kick(rng) * level, 0.2)
        put(at, slide(227, 103, 0.119, 0.19 * level, 0.36), 0.2)
        put(at, mix.rim(rng) * level, 0.2)
    put(9.29, slide(806, 114, 0.28, 0.088))
    put(9.58, mix.rim(rng) * 1.7)
    # A pair of rubber-duck squeaks, then a beat of silence for the glance.
    put(9.86, slide(573, 343, 0.163, 0.142, 1.14), -0.09)
    put(10.065, slide(513, 264, 0.226, 0.14, 1.14), 0.09)
    put(10.675, slide(186, 985, 0.238, 0.086))
    put(10.931, mix.kick(rng) * 0.77)
    for at in np.arange(14, 15.8, 0.148):
        put(at, 0.73 * mix.rim(rng), 0.4 * (at - 14))
    a[-17280:] *= np.linspace(1, 0, 17280)[:, None]
    mix.master(root, a)


def night_score(root):
    rng = np.random.default_rng(823)
    a = np.zeros((18 * mix.SR, 2), np.float32)
    mix.section(2, 0, 7.82, a, rng)
    mix.section(1, 8.33, 10.4, a, rng)
    mix.section(0, 10.7, 14.72, a, rng)
    for at, key in [
        (1, "sky"),
        (2.5, "pressure"),
        (5, "fire"),
        (6.8, "engine"),
        (8.65, "blood"),
        (10.5, "ending"),
        (13, "water"),
    ]:
        mix.transition(a, at, key, rng)

    def air(at, d, band, level):
        t = mix.axis(d)
        mix.place(
            a,
            at,
            level
            * mix.wind(t, rng, band, band * 0.46)
            * mix.env(t, d * 0.34, d * 0.48),
        )

    mix.place(a, 0.92, slide(236, 888, 0.37, 0.104, 0.49))
    air(2.93, 2.02, 648, 0.043)
    air(5.8, 0.92, 1860, 0.047)
    air(6.68, 0.39, 2580, 0.146)
    air(7.13, 0.29, 2140, 0.063)
    mix.place(a, 8.63, mix.kick(rng) * 1.55)
    mix.place(a, 8.69, slide(853, 171, 0.65, 0.116, 0.76))
    air(8.54, 0.69, 478, 0.138)
    for i, at in enumerate([10.8, 11.54, 12.7, 13.5, 14.15]):
        mix.place(a, at, mix.pulse(73 - i * 2, 0.34, 0.122), (-1) ** i * 0.2)
    air(13.13, 0.47, 3376, 0.043)
    air(15.65, 1.22, 261, 0.071)
    mix.place(a, 15.78, slide(94, 154, 0.98, 0.104, 0.94))
    mix.place(a, 17.14, slide(632, 955, 0.54, 0.061))
    mix.master(root, a)
    (root / "mix.wav").replace(root / "night.wav")


def encode(item):
    root, vertical, night = item
    path = root / ("CucLa_V82_short.mp4" if vertical else "CucLa_V82_long.mp4")
    if night:
        path = root / (
            "CucLa_V82_HocKhuya.mp4" if vertical else "CucLa_V82_HocKhuya_169.mp4"
        )
    dims = "1080x1920" if vertical else "1920x1080"
    args = (
        "ffmpeg -v error -y -f rawvideo -pix_fmt bgra -s".split()
        + [
            dims,
            "-r",
            "30",
            "-i",
            "-",
            "-i",
            str(root / ("night.wav" if night else "mix.wav")),
        ]
        + "-filter_threads 1 -c:v libx264 -threads 3 -preset veryfast -tune animation -crf 16 -pix_fmt yuv420p -c:a aac -b:a 192k -movflags +faststart".split()
        + [str(path)]
    )
    with subprocess.Popen(args, stdin=subprocess.PIPE) as enc:
        for n in range(540 if night else 480):
            s = frame(n, vertical, night)
            enc.stdin.write(s.get_data())
        enc.stdin.close()
        if enc.wait():
            raise RuntimeError(path)
    return str(path)


if __name__ == "__main__":
    root = Path(sys.argv[1])
    root.mkdir(exist_ok=True, parents=True)
    night_score(root)
    score(root)
    with ProcessPoolExecutor(2) as p:
        for path in p.map(
            encode, [(root, v, n) for n in (False, True) for v in (True, False)]
        ):
            print(path)
