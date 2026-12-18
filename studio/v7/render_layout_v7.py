"""One compositor; no internal notes in picture; layout director preflight."""

import os, math, json, hashlib, functools, sys
from pathlib import Path
from PIL import Image, ImageDraw
import oxygen_pilot as p

import render_next as old
import branding as brand
import typography as typo
import story
import render_clean_v6 as v6
import layout_director as ld

OUT = Path(os.environ.get("CUCLA_V7_OUT", Path(__file__).parent / "render-v7"))
W, H, FPS = 1080, 1920, 30
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
TITLES = v6.TITLES
TAKE = dict(v6.TAKE)
TAKE.update(
    {
        "hook": "NẾN SẮP TẮT?",
        "pressure": "TAI CÓ THỂ Ù",
        "return": "CHƯA CHẮC TỰ PHỤC HỒI",
    }
)


def fit(im, slot, align="center"):
    l, t, r, b = slot
    w, h = im.size
    scale = min((r - l) / w, (b - t) / h)
    im = im.resize(
        (max(1, int(w * scale)), max(1, int(h * scale))), Image.Resampling.BICUBIC
    )
    x = l + (r - l - im.width) // 2
    y = t + (b - t - im.height) // 2
    return im, (x, y)


@functools.lru_cache(None)
def title(k):
    mask, _, _ = typo.title_mask(TITLES[k], 62, 650, 1)
    w, h = mask.size
    im = Image.new("RGBA", (w + 52, h + 30))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, im.width - 1, im.height - 1), radius=13, fill=v6.NAVY)
    im.paste(v6.CREAM, (26, 15, 26 + w, 15 + h), mask)
    return im


import acting, score, story_revision, director_team as team

TAKE.update(
    hook="NẾN TỰ TẮT?",
    engine="XĂNG CẦN OXY ĐỂ CHÁY",
    **{"return": "NẾN TỰ CHÁY LẠI?"},
    limits="BẤC ĐÃ NGUỘI",
    ending="THẮP HAI LẦN, THỔI MỘT LẦN!"
)
CTA = "THEO DÕI CỤC LẠ"
CONTEXT = {
    "pressure": "NHIỆT ĐỘ VÀ THỂ TÍCH CHƯA ĐỔI",
    "fire": "CHỈ OXY TRONG KHÔNG KHÍ",
}

from fontTools.ttLib import TTFont

ROOT = Path(__file__).resolve().parent
CAKE = (130, 422, 821, 1216)
CROP = dict(
    hook=CAKE,
    fire=CAKE,
    limits=CAKE,
    ending=CAKE,
    engine=(255, 620, 696, 1171),
    pressure=(217, 547, 734, 1064),
    lungs=(149, 545, 802, 1147),
    blood=(26, 600, 925, 1101),
    sky=(70, 438, 851, 1165),
    water=(280, 577, 671, 1126),
    **{"return": (151, 457, 824, 1221)}
)
MATCH = {"fire", "ending"}


# Limits and ending are deliberately paired, as are hook and fire.
def plan():
    q = score.arrange(story.plan(p.plan))
    research = json.loads((ROOT / "research.json").read_text())
    q.update(
        context=CONTEXT,
        cta=CTA,
        sources=research["sources"],
        assumptions=research["assumptions"],
    )
    for s in q["shots"]:
        k = s["id"]
        s.update(
            narration=story_revision.LINES[k],
            title=TITLES[k],
            emphasis=TAKE[k],
            claim_refs=research["claim_refs"][k],
        )
        v = s["visual"]
        v.update(layout=ld.SCENES[k], template=ld.SCENES[k])
        if CROP[k] == CAKE:
            v.update(
                world="birthday",
                subject="candle on cake",
                framing="close" if k in MATCH else "medium",
            )
            s["repeat_justification"] = (
                "Keep the cake registered. Lit, starved of oxygen, cold wick, then hand-lit."
            )
        v["boxes"] = {
            fmt: {
                n: [x / (w if j % 2 == 0 else h) for j, x in enumerate(box)]
                for n, box in ld.slots(k, fmt).items()
            }
            for fmt, (w, h) in old.FORMATS.items()
        }
    q["shots"][0]["hook_event_at"] = story_revision.HOOK_EVENT_AT
    return q


FULL = plan()
SHOTS = FULL["shots"]


def fonts():
    report = {}
    manifest = json.loads((ROOT / "config/font_manifest.json").read_text())
    for role, path in dict(old.FONT_PATH, brand=brand.brand_path()).items():
        f = TTFont(path)
        m = manifest[role]
        name = f["name"].getDebugName(1)
        weight = f["OS/2"].usWeightClass
        if not name.startswith(m["family"]) or weight != m.get("weight", 400):
            raise ValueError((role, name, weight))
        text = {
            "brand": " ".join(TITLES.values()) + " cuclastudio U",
            "technical": "O₂ H₂O 0123456789%",
            "emphasis": " ".join(TAKE.values()) + CTA + " ".join(CONTEXT.values()),
            "annotation": "MẤT OXY ÁP SUẤT CÒN LẠI",
            "caption": " ".join(story_revision.LINES.values()),
        }[role]
        if any(ord(c) not in f.getBestCmap() for c in brand.clean(text)):
            raise ValueError("missing glyph " + role)
        report[role] = dict(
            name=name,
            weight=weight,
            sha256=hashlib.sha256(Path(path).read_bytes()).hexdigest(),
        )
    return report


@functools.lru_cache(None)
def bg(fmt):
    im = old.backdrop(fmt).copy()
    x, y = (110, 242) if fmt == "short" else (90, 82)
    mark = Image.new("RGBA", (330, 70))
    brand.watermark(ImageDraw.Draw(mark), 10, 34, False, 34)
    bb = mark.getbbox()
    pos = (x - 10, y - 34)
    im.paste(mark, pos, mark)
    return im, tuple(b + pos[j % 2] for j, b in enumerate(bb))


def center(b):
    return ((b[0] + b[2]) / 2, (b[1] + b[3]) / 2)


@functools.lru_cache(None)
def label(k, fmt, sub, context=False):
    w = (
        484
        if sub
        or (fmt == "short" and ld.SCENES["ending" if k == "cta" else k] != "split")
        else 678 if fmt == "short" else 740
    )
    # Prefer balanced two-line emphasis. Avoid orphaning the last word.
    if fmt == "long" and k == "blood":
        w = 550
    msg = CONTEXT[k] if context else CTA if k == "cta" else TAKE[k]
    im = Image.new("RGBA", (w, 240))
    d = ImageDraw.Draw(im)
    n = 54 if fmt == "short" else 73
    for size in range(n, 33, -1):
        f = old.font("emphasis", size)
        words = msg.split()
        measure = lambda m: d.textlength(m, font=f)
        if measure(msg) <= w - 8:
            break
        options = [
            (" ".join(words[:i]), " ".join(words[i:])) for i in range(1, len(words))
        ]
        if k == "pressure" and context:
            options = [("NHIỆT ĐỘ VÀ", "THỂ TÍCH CHƯA ĐỔI")]
        a, b = min(options, key=lambda pair: max(map(measure, pair)))
        if max(measure(a), measure(b)) <= w - 8:
            msg = a + "\n" + b
            break
    else:
        raise ValueError(msg)
    d.multiline_text(
        (w // 2, 120), msg, font=f, fill=v6.INK, anchor="mm", align="center", spacing=5
    )
    bb = im.getbbox()
    if min(bb[0], bb[1], w - bb[2], 240 - bb[3]) <= 0:
        raise ValueError(msg)
    return im.crop(bb)


def role_txt(d, x, y, text, n=40, c=v6.INK, anchor="mm", limit=720):
    import re

    role = (
        "technical"
        if text in {"O₂", "H₂O", "H", "O"} or re.fullmatch(r"\d+%", text)
        else "annotation"
    )
    msg = brand.clean(text)
    if not all(ord(ch) in old.glyph(old.FONT_PATH[role]) for ch in msg):
        raise ValueError(msg)
    if d.textlength(msg, font=old.font(role, n)) > limit:
        raise ValueError("overflow " + msg)
    d.text((x, y), msg, font=old.font(role, n), fill=c, anchor=anchor)


def make_subject(s, t, slot, zoom):
    # Supersample the vector art, using one stable crop across the entire shot.
    x, y, r, b = CROP[s["id"]]
    w, h = r - x, b - y
    scale = min((slot[2] - slot[0]) / w, (slot[3] - slot[1]) / h) * zoom
    a = Image.new("RGBA", (w * 2, h * 2))
    d = old.Subject(ImageDraw.Draw(a), 2, (2 * (475 - x), 2 * (850 - y)))
    p.draw_subject(s, t, d, role_txt)
    bb = a.getbbox()
    if not bb or min(bb[0], bb[1], a.width - bb[2], a.height - bb[3]) < 2:
        raise ValueError(("crop", s["id"], t, bb))
    return a.resize((round(w * scale), round(h * scale)), Image.Resampling.BICUBIC)


def frame(i, t, fmt, sub=False, caption=None):
    s = SHOTS[i]
    k = s["id"]
    duration = s["end"] - s["start"]
    left = duration - t
    if fmt == "long" and (sub or caption):
        raise ValueError("long captions disabled")
    L = ld.slots(k, fmt, sub)
    base, mark = bg(fmt)
    im = base.copy()
    boxes = {"watermark": mark}

    def place(key, a, xy, alpha=1):
        if key in boxes:
            raise ValueError("duplicate " + key)
        if alpha <= 0:
            return
        if alpha < 1:
            a = a.copy()
            a.putalpha(a.getchannel("A").point(lambda j: round(j * alpha)))
        b = a.getbbox()
        if not b:
            return
        pos = tuple(round(z - n / 2) for z, n in zip(xy, a.size))
        boxes[key] = tuple(n + pos[j % 2] for j, n in enumerate(b))
        im.paste(a, pos, a)

    # Matched cuts hold the cake. Other outgoing subjects compress toward the
    # next action before the incoming subject settles. No stacked scene layers.
    in_u = p.smooth(t / 0.40) if i and k not in MATCH else 1
    out_u = p.smooth(left / 0.30) if i < 10 and SHOTS[i + 1]["id"] not in MATCH else 1
    # The piston cuts directly to the dial. Airflow opens onto blood flow.
    # Light builds ray by ray. The returning pairs need no additional zoom.
    if k in {"pressure", "blood", "sky", "return"}:
        in_u = 1
    if k in {"engine", "lungs", "blood", "water"}:
        out_u = 1
    slot = L["subject"]
    cx, cy = center(slot)
    xmove = (1 - in_u) - (1 - out_u)
    axis = ld.SCENES[k]
    if k in ("hook", "limits"):
        z = 0.941 + 0.059 * p.smooth(t / (duration - 0.1))
    elif k in MATCH:
        z = 1 - 0.04 * p.ease(t, 2.5, duration)
    else:
        z = 0.939 + 0.061 * p.ease(t, 0.42, duration - 0.4)
    if k == "blood":
        z = 1 - 0.13 * p.smooth(t / 1.3)
        cx += round((1 - z) * 120 * p.smooth(t / duration))
    if k == "sky":
        z = 0.78 + 0.22 * p.ease(t, 0.12, 3.75)
        cx -= round(245 * (1 - z))
    if k == "pressure":
        z = 0.86 + 0.14 * p.ease(t, 0.75, 2.45)
    shift = round(70 * xmove)
    if axis == "reveal":
        cy += shift
    else:
        cx += shift
    su = make_subject(s, t, slot, z * (0.68 + 0.32 * min(in_u, out_u)))
    place("subject", su, (cx, cy), 0.42 + 0.58 * min(in_u, out_u))
    a, _ = fit(title(k), L["title"])
    title_in = p.ease(t, 0, 0.22) if i else 1
    place(
        "title",
        a,
        center(L["title"]),
        min(title_in, p.smooth(left / 0.18) if i < 10 else 1),
    )
    beat = s["events"]["beat"]
    reveal = {"fire": 2.6, "pressure": 2.38, "ending": 1.97, "return": 3.0}.get(
        k, beat + 0.25
    )
    opacity = p.ease(t, reveal, reveal + 0.22)
    if i < 10:
        opacity *= (
            p.ease(left, 0.84, 1.13)
            if axis == "split" and fmt == "short"
            else p.ease(left, 0.16, 0.42)
        )
    if k == "ending":
        opacity *= p.ease(left, 1.65, 1.90)
    if k == "ending" and left < 1.65:
        opacity = p.ease(t, 5.35, 5.56)
    context = False
    if k in CONTEXT and not sub:
        switch = 3.55 if k == "pressure" else 2.97
        context = t < switch
        if context:
            opacity = p.ease(t, 0.12, 0.34) * p.ease(switch - t, 0, 0.2)
        else:
            opacity *= p.ease(t, switch, switch + 0.2)
    if opacity:
        ta = label("cta" if k == "ending" and left < 1.65 else k, fmt, sub, context)
        place("takeaway", ta, center(L["takeaway"]), opacity)
    # Move through the empty left rail while the takeaway is absent.
    rail = p.smooth(t / 0.78) * p.smooth(left / 0.78)
    if fmt == "short":
        mx, my, sz = (224, 1305, 277) if not sub else (224, 1077, 240)
        if axis == "split":
            my += (823 - my) * rail
    else:
        mx, my, sz = 467, 791, 444
        if axis == "reveal":
            mx += 34 * rail
            my -= 50 * rail
        if k == "blood":
            mx -= 147 * rail
    action = math.exp(-(((t - beat - 0.24) / 0.23) ** 2))
    mx += 7 * action
    my -= 10 * action
    # Follow the wick, the fading piston and the pressure needle.
    if CROP[k] == CAKE:
        cy -= su.height * 0.29
    if k == "engine":
        cy -= su.height * 0.21
    if k == "pressure":
        angle = math.radians(400 - 54.6 * p.ease(t, beat, beat + 1.3))
        cx += su.width * 0.26 * math.cos(angle)
        cy += su.height * 0.26 * math.sin(angle)
    if k == "sky":
        cx += su.width * (0.47 * p.ease(t, 0.5, 3.55) - 0.30)
    if k == "blood":
        cx += su.width * 0.24 * math.sin(t * 1.2)
    norm = max(1, math.hypot(cx - mx, cy - my))
    follow = min(p.smooth(t / 0.42), p.smooth(left / 0.42))
    gaze = (
        0.59 + follow * ((cx - mx) / norm - 0.59),
        -0.48 + follow * ((cy - my) / norm + 0.48),
    )
    a = acting.sprite(s, t, gaze).resize((sz, sz), Image.Resampling.BICUBIC)
    place("mascot", a, (mx + sz * 11 / 300, my - sz * 6 / 300))
    if caption:
        if not sub:
            raise ValueError("No caption slot")
        from engine.captions import draw_caption

        layer = Image.new("RGBA", im.size)
        draw_caption(layer, caption, old.FONT_PATH["caption"])
        place("caption", layer, (540, 960))
        if not ld.rect_ok(boxes["caption"], L["caption"]):
            raise ValueError("Caption spill")
    ld.validate_visible(boxes, fmt)
    return im, boxes
