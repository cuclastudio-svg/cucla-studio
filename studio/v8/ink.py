"""Sharp-edged typesetting. Load the supplied files directly, never via font substitution."""

import functools, os, hashlib, math, unicodedata
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
from fontTools.ttLib import TTFont
import cairocffi as ca

ROOT = Path(__file__).resolve().parent
PATH = Path(
    os.environ.get("CUCLA_FONTS", str(ROOT.parents[2] / "fonts/STAGWARH_Fonts"))
)
FONTS = {
    "black": (
        "Unbounded-Black.ttf",
        "81c810acd015ee862ecc4e6279b585a1c2aac1a336b97bdb797ad92a375a4709",
    ),
    "bold": (
        "Unbounded-Bold.ttf",
        "fc52ddc50cb1aea918f6485791b17934c76567bef447c512a1ce00e25f229a9c",
    ),
    "inter": (
        "Inter-Bold.otf",
        "00fd6f4691ee8884a33b46bf45851b341927c37c30064f558e1befb242971c49",
    ),
    "medium": (
        "Inter-Medium.otf",
        "1e65171fccd6f445b7742728454620ec2867356c849af78e71bf2c4f0e3d97ba",
    ),
}
Y = "FFC700"
C = "4CC9FF"
W = "FFFFFF"
N = "070F22"
R = "FF4D4D"
cache = functools.lru_cache


@cache(None)
def cmap(f):
    name, h = FONTS[f]
    p = PATH / name
    if hashlib.sha256(p.read_bytes()).hexdigest() != h:
        raise ValueError("Unverified font: " + name)
    with TTFont(p) as a:
        return a.getBestCmap()


@cache(500)
def mask(s, size, face="black", maximum=9999):
    s = unicodedata.normalize("NFC", s)
    if any(ord(a) not in cmap(face) for a in s):
        raise ValueError("Missing glyph: " + s)
    while size >= 22:
        font = ImageFont.truetype(str(PATH / FONTS[face][0]), size)
        l, u, r, b = font.getbbox(s)
        if r - l <= maximum:
            break
        size -= 1
    else:
        raise ValueError(s)
    m = Image.new("L", (r - l + 32, b - u + 32))
    ImageDraw.Draw(m).text((16 - l, 16 - u), s, font=font, fill=255)
    box = m.getbbox()
    if min(box[:2]) < 1 or box[2] >= m.width or box[3] >= m.height:
        raise ValueError("clipped " + s)
    m = m.crop(box)
    w, h = m.size
    stride = ca.ImageSurface.format_stride_for_width(ca.FORMAT_A8, w)
    pad = Image.new("L", (stride, h))
    pad.paste(m)
    surface = ca.ImageSurface.create_for_data(
        bytearray(pad.tobytes()), ca.FORMAT_A8, w, h, stride
    )
    return surface, w, h, size


@cache(None)
def _raw(h):
    return tuple(int(h[i : i + 2], 16) / 255 for i in (0, 2, 4))


# Chuẩn hóa màu cảnh cũ về bảng màu chung (palette.py) — chỉ bật khi vẽ NỀN, không bao giờ
# khi vẽ mascot/nhân vật. stage14/cover bật qua ink.grading(True/False).
GRADE = [False]


def grading(on):
    GRADE[0] = bool(on)


@cache(None)
def _graded(h):
    import colorsys
    import palette
    pal = palette.all_colors()
    r, g, b = _raw(h)
    if h.upper() in pal:
        return (r, g, b)
    H, L, S = colorsys.rgb_to_hls(r, g, b)
    if L < 0.16 or L > 0.95 or S < 0.08 and L > 0.85:
        return (r, g, b)            # nét mực, chữ trắng/ngà giữ nguyên
    def dist(p):
        pr, pg, pb = _raw(p)
        return 2 * (pr - r) ** 2 + 4 * (pg - g) ** 2 + 3 * (pb - b) ** 2
    near = _raw(min(pal, key=dist))
    k = 0.72                           # kéo về họ màu của bảng, vẫn giữ một phần đa dạng gốc
    mr, mg, mb = (x + (y - x) * k for x, y in zip((r, g, b), near))
    H, L, S = colorsys.rgb_to_hls(mr, mg, mb)
    return colorsys.hls_to_rgb(H, min(0.93, L + 0.04), min(1.0, S * 1.38 + 0.06))


def rgb(h):
    return _graded(h) if GRADE[0] else _raw(h)


def src(c, col, a=1):
    c.set_source_rgba(*rgb(col), a)


def line(c, pts, col, width=3, a=1):
    c.new_path()
    for pt in pts:
        c.line_to(*pt)
    src(c, col, a)
    c.set_line_width(width)
    c.stroke()


def poly(c, pts, col, a=1):
    c.new_path()
    for pt in pts:
        c.line_to(*pt)
    c.close_path()
    src(c, col, a)
    c.fill()


def rect(c, x, y, w, h, col, a=1):
    c.rectangle(x, y, w, h)
    src(c, col, a)
    c.fill()


def dot(c, x, y, r, col, a=1):
    c.arc(x, y, r, 0, math.tau)
    src(c, col, a)
    c.fill()


def glow(c, x, y, r, col, a=1):
    g = ca.RadialGradient(x, y, 0, x, y, r)
    for k, v in [(0, a), (0.45, a * 0.40), (1, 0)]:
        g.add_color_stop_rgba(k, *rgb(col), v)
    c.set_source(g)
    c.rectangle(x - r, y - r, 2 * r, 2 * r)
    c.fill()


def label(c, s, x, y, size, col=W, face="black", limit=9999, align="l", shadow=0):
    m, w, h, _ = mask(s, size, face, limit)
    x = round(x - {"l": 0, "m": w / 2, "r": w}[align])
    y = round(y - h / 2)
    if shadow:
        src(c, N, 0.78)
        c.mask_surface(m, x + shadow, y + shadow)
    src(c, col)
    c.mask_surface(m, x, y)
    return [x, y, x + w, y + h]


def smooth(t):
    u = min(1, max(0, t))
    return u * u * (3 - 2 * u)


def punch(t):
    x = min(1, max(0, t)) - 1
    return 1 + x * x * (2.12 * x + 1.12)
