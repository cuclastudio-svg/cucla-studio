"""A short silent-comedy identity reel. Original instrumental cues by the V8 score."""

import sys, subprocess, tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from ink import *
import avatar, world, wordmark, mix
import numpy as np

SHOTS = [
    (0, 8, "SAO CỨ", "GIỮ QUẦN?"),
    (5, 4, "TRA HẾT", "SÁCH VỞ."),
    (2, 2, "SOI TỪNG", "ĐƯỜNG MAY."),
    (7, 7, "LÀM CẢ", "THÍ NGHIỆM."),
    (3, 3, "TÌM RA", "LÝ DO RỒI!"),
    (9, 0, "MUA NHẦM", "CỠ QUẦN!"),
]


def image(n):
    j, k = divmod(n, 90)
    i, bg, h1, h2 = SHOTS[j]
    t = k / 30
    s = ca.ImageSurface(ca.FORMAT_RGB24, 1920, 1080)
    c = ca.Context(s)
    world.draw(c, bg, t, 1920, 1080, 1350, 537)
    wordmark.draw(c, 127, 105, 455)
    x = 130 + round((1 - punch(t / 0.3)) * 53)
    label(c, h1, x, 449, 116, W, "black", 810, "l", 5)
    if k >= 10:
        scale = punch((k - 10) / 7)
        c.save()
        c.translate(128, 636)
        c.scale(0.72 + 0.28 * scale, 0.72 + 0.28 * scale)
        _, w, h, _ = mask(h2, 117, "black", 786)
        rect(c, 11, 12 - h * 0.5 - 20, w + 62, h + 40, N, 0.82)
        rect(c, 0, -h * 0.5 - 20, w + 62, h + 40, Y)
        label(c, h2, 31, 0, 117, N, "black", 786)
        c.restore()
    for a in range(6):
        rect(c, 131 + 52 * a, 883, 43, 8, Y if a <= j else "637699")
    height = 905 - 46 * (1 - punch(t / 0.36))
    if j == 5:
        height += 30 * smooth(t / 1.5)
    x = 1378 - height * (0.39 if i in (0, 9) else 0.46)
    c.save()
    c.translate(x + height * 0.40, 965)
    c.scale(1, 0.104)
    dot(c, 0, 0, 273, N, 0.62)
    c.restore()
    avatar.draw(c, x, 964 - height * 0.937, height, i, t)
    s.flush()
    return s


def reel(root):
    with tempfile.TemporaryDirectory() as folder:
        rng = np.random.default_rng(810)
        music = np.zeros((mix.SR * 18, 2), np.float32)
        mix.section(1, 0, 12, music, rng)
        mix.section(3, 12, 18, music, rng)
        for j, key in enumerate(["engine", "pressure", "water", "sky", "limits"]):
            mix.transition(music, 3 * (j + 1), key, rng)
        for j, (i, bg, _, _) in enumerate(SHOTS):
            at = j * 3 + avatar._POSES[i][0] + 0.11
            mix.place(music, at, mix.pulse(71 - 2 * j, 0.31, 0.17), 0.16)
            mix.place(music, at + 0.12, mix.pulse(78 - j, 0.23, 0.14), -0.12)
        music[-24000:] *= np.linspace(1, 0, 24000)[:, None]
        mix.master(Path(folder), music)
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
            "1920x1080",
            "-r",
            "30",
            "-i",
            "-",
            "-i",
            folder + "/mix.wav",
            "-c:v",
            "libx264",
            "-threads",
            "5",
            "-preset",
            "veryfast",
            "-tune",
            "animation",
            "-crf",
            "16",
            "-pix_fmt",
            "yuv420p",
            "-c:a",
            "aac",
            "-b:a",
            "192k",
            "-movflags",
            "+faststart",
            str(root / "CucLa_V81_Mascot.mp4"),
        ]
        with subprocess.Popen(args, stdin=subprocess.PIPE) as enc:
            for n in range(540):
                s = image(n)
                enc.stdin.write(s.get_data())
            enc.stdin.close()
            if enc.wait() != 0:
                raise RuntimeError("encoder")


if __name__ == "__main__":
    reel(Path(sys.argv[1]))
