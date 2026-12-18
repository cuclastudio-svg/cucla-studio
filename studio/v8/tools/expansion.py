"""Export all comic performances at 30 fps, plus the V8.2 model sheet."""

import sys, subprocess
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import comedy, world, wordmark, assets
from ink import *


def plate(root):
    s = ca.ImageSurface(ca.FORMAT_RGB24, 2240, 1970)
    c = ca.Context(s)
    world.draw(c, 8, 1.4, 2240, 1970, 1270, 850)
    rect(c, 0, 0, 2240, 1970, N, 0.38)
    wordmark.draw(c, 91, 51, 620)
    label(c, "MỘT MẮT, MƯỜI HAI TRÒ", 2140, 105, 64, W, "black", 1310, "r")
    label(c, "CỤC LẠ    /    8.2", 2140, 179, 34, C, "black", 870, "r")
    line(c, [(100, 240), (2140, 240)], C, 2, 0.42)
    for j, (mode, title, t) in enumerate(comedy.ACTIONS):
        cx = 330 + 525 * (j % 4)
        top = 256 + 552 * (j // 4)
        c.save()
        c.translate(cx, top + 436)
        c.scale(1, 0.09)
        dot(c, 0, 0, 147, N, 0.78)
        c.restore()
        c.save()
        c.translate(cx - 230, top)
        comedy.draw(c, mode, t)
        c.restore()
        label(c, title, cx, top + 494, 40, Y, "black", 460, "m")
    s.write_to_png(str(root / "CucLa_V82.png"))


def build(item):
    root, j = item
    mode, _, t = comedy.ACTIONS[j]
    name = f"{j+6:02d}-{mode}"

    def pose(c):
        c.scale(3, 3)
        comedy.draw(c, mode, t)

    assets.export(root, name, 1440, 1440, pose)
    args = (
        "ffmpeg -y -v error -f rawvideo -pix_fmt bgra -s 600x600 -r 30 -i - -an -filter_threads 1 -vf format=gbrap,unpremultiply=inplace=1,format=yuva420p -c:v libvpx-vp9 -threads 2 -deadline good -cpu-used 5 -row-mt 1 -crf 19 -b:v 0 -pix_fmt yuva420p"
    ).split() + [str(root / (name + ".webm"))]
    with subprocess.Popen(args, stdin=subprocess.PIPE) as enc:
        for n in range(120):
            s = ca.ImageSurface(ca.FORMAT_ARGB32, 600, 600)
            c = ca.Context(s)
            c.scale(1.25, 1.25)
            comedy.draw(c, mode, n / 30)
            s.flush()
            alpha = np.frombuffer(s.get_data(), np.uint8).reshape(600, 600, 4)[:, :, 3]
            if alpha[[0, -1], :].any() or alpha[:, [0, -1]].any():
                raise ValueError((mode, n, "bounds"))
            enc.stdin.write(s.get_data())
        enc.stdin.close()
        if enc.wait():
            raise RuntimeError(name)
    return name


if __name__ == "__main__":
    root = Path(sys.argv[1])
    dest = root / "assets"
    dest.mkdir(exist_ok=True, parents=True)
    plate(root)
    with ProcessPoolExecutor(4) as pool:
        for a in pool.map(build, [(dest, j) for j in range(len(comedy.ACTIONS))]):
            print(a, flush=True)
