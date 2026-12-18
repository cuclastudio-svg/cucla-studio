"""V41 · Bộ tư thế mở rộng cho Cục Lạ (toàn thân, đạo cụ, gag).

Cùng hệ tọa độ rig với player14 (chân tại y≈412, tâm x=176, cao 380 đơn vị).
Mỗi tư thế là một hàm u → State (u: 0..1 theo thời lượng cảnh). Bộ vẽ chung lo
phần còn lại: quay cả thân (không chỉ quay đầu), quần theo chân/tụt theo trọng lực,
tay cầm đạo cụ hướng về mục tiêu, hiệu ứng (mồ hôi, dấu chấm than, sao, bụi, tia lửa).

Dùng trong storyboard: beat có "pose41": "<tên>" (xem POSES). Đạo cụ nhắm theo
target của cảnh (look/gaze_y do presence15 tính).
"""

from math import sin, cos, pi, atan2, exp, hypot, radians
from dataclasses import dataclass, field
import avatar as a
from ink import line, dot, poly, label
from comedy import hand_open, rear_head, safety_shorts, drop as sweat, splats

INK = a.INK
STEEL, LIGHT, ICE, SHADE, BRASS = a.STEEL, a.LIGHT, a.ICE, a.SHADE, a.BRASS
Y, NAVY, RED, CYAN, WHITE = "FFC700", "0B1220", "FF4D4D", "4CC9FF", "FFFFFF"

SHOULDER_L, SHOULDER_R = (140, 221), (211, 223)
GRIP_L, GRIP_R = (96, 271), (255, 269)
HIP_Y = 330


def clamp(v, lo=0.0, hi=1.0):
    return lo if v < lo else hi if v > hi else v


def smooth(v):
    v = clamp(v)
    return v * v * (3 - 2 * v)


def ease(u, a0, a1):
    return smooth((u - a0) / (a1 - a0))


def bump(u, m, w):
    return exp(-(((u - m) / w) ** 2))


def arc(u, a0, a1):
    return sin(pi * clamp((u - a0) / (a1 - a0)))


def mix(p, q, k):
    return (p[0] + (q[0] - p[0]) * k, p[1] + (q[1] - p[1]) * k)


@dataclass
class Arm:
    hand: tuple
    elbow: tuple = None
    mode: str = "grip"  # grip | open | point | fist | prop
    angle: float = 0.0


@dataclass
class State:
    yaw: float = 0.0  # 0 mặt trước, 1 quay lưng hẳn (cả thân xoay)
    head_yaw: float = None  # đầu đi trước thân một nhịp; None = theo thân
    glance: float = 0.0  # liếc qua vai khi đang quay lưng
    dip: float = 0.0  # hạ trọng tâm (ngồi xổm, nhún)
    rise: float = 0.0  # nhảy lên khỏi mặt đất
    lean: float = 0.0  # nghiêng cả thân (rad)
    spin: float = 0.0  # xoay quanh hông (ngã)
    shift: float = 0.0
    bend: float = 0.0
    pull: float = 0.0  # kéo lưng quần
    drop: float = 0.0  # 0 quần ở hông, 1 tụt tới mắt cá
    legs: tuple = ((0, 0), (0, 0))
    feet_lift: tuple = (0.0, 0.0)
    wiggle: float = 0.0  # lắc hông ngang
    left: Arm = None
    right: Arm = None
    gaze: float = 0.0
    gaze_y: float = 0.0
    lid: float = 0.97
    focus: float = 0.4
    roll: float = 0.0
    blush: float = 0.0
    prop: str = None
    prop_t: float = 0.0
    aim: float = None  # rad; None = theo mục tiêu cảnh
    fx: list = field(default_factory=list)
    front_hand: bool = False
    prop_eye: float = 0.0  # tay phải vẽ trước đầu (che mắt, chạm mặt)


def default_arms(st, pull=0.0):
    if st.left is None:
        st.left = Arm((GRIP_L[0] - 8 * pull, GRIP_L[1] - 27 * pull), (78 - 10 * pull, 233 - 14 * pull))
    if st.right is None:
        st.right = Arm((GRIP_R[0] + 5 * pull, GRIP_R[1] - 23 * pull), (277 + 6 * pull, 229 - 12 * pull))
    return st


# ---------------------------------------------------------------- tư thế


def turn_back(u, t, ctx):
    """Quay lưng: đầu dẫn trước, vai, hông, chân xoay theo; giữ lưng quần."""
    k = ease(u, 0.12, 0.42)
    st = State(yaw=k, head_yaw=ease(u, 0.08, 0.36), dip=6 * bump(u, 0.1, 0.06) - 4 * bump(u, 0.45, 0.05))
    st.legs = ((-10 * arc(u, 0.14, 0.3), -14 * arc(u, 0.14, 0.3)), (10 * arc(u, 0.26, 0.42), -14 * arc(u, 0.26, 0.42)))
    st.glance = 0.55 * ease(u, 0.62, 0.72) * (1 - ease(u, 0.88, 0.96))
    st.pull = 0.2 * bump(u, 0.44, 0.06)
    return default_arms(st, st.pull)


def turn_front(u, t, ctx):
    st = turn_back(1 - u, t, ctx)
    st.glance = 0
    return st


def look_back(u, t, ctx):
    """Quay ra sau nhìn rồi quay lại — dùng khi lời thoại nhắc 'phía sau'."""
    k = ease(u, 0.08, 0.3) - ease(u, 0.7, 0.92)
    hk = ease(u, 0.05, 0.26) - ease(u, 0.66, 0.88)
    st = State(yaw=k, head_yaw=hk)
    st.legs = (
        (-9 * (arc(u, 0.1, 0.24) + arc(u, 0.72, 0.86)), -13 * (arc(u, 0.1, 0.24) + arc(u, 0.72, 0.86))),
        (9 * (arc(u, 0.18, 0.32) + arc(u, 0.8, 0.94)), -13 * (arc(u, 0.18, 0.32) + arc(u, 0.8, 0.94))),
    )
    st.glance = 0.0
    st.gaze_y = -0.6 * ease(u, 0.3, 0.4)
    return default_arms(st, 0.15 * bump(u, 0.3, 0.05))


def pants_drop(u, t, ctx):
    """Gag: quay lưng, buông hai tay vươn vai, quần tụt lộ quần đùi xanh vịt,
    khựng lại, liếc qua vai, ngồi thụp kéo quần, quay lại mặt đỏ."""
    turn = ease(u, 0.03, 0.17) - ease(u, 0.74, 0.86)
    st = State(yaw=turn, head_yaw=ease(u, 0.02, 0.14) - ease(u, 0.72, 0.84))
    st.legs = (
        (-9 * (arc(u, 0.05, 0.13) + arc(u, 0.75, 0.83)), -12 * (arc(u, 0.05, 0.13) + arc(u, 0.75, 0.83))),
        (9 * (arc(u, 0.1, 0.18) + arc(u, 0.8, 0.88)), -12 * (arc(u, 0.1, 0.18) + arc(u, 0.8, 0.88))),
    )
    up = ease(u, 0.19, 0.27) * (1 - ease(u, 0.47, 0.53))  # buông tay, vươn vai
    fall = clamp((u - 0.27) / 0.08)
    fall = fall * fall  # rơi nhanh dần theo trọng lực
    bounce = 0.08 * bump(u, 0.37, 0.02)
    yank = ease(u, 0.6, 0.66)  # ngồi thụp, kéo phắt lên
    st.drop = clamp(fall - bounce) * (1 - yank)
    st.dip = 34 * arc(u, 0.54, 0.68) + 8 * bump(u, 0.36, 0.02)
    st.glance = ease(u, 0.41, 0.46) * (1 - ease(u, 0.56, 0.6))
    st.pull = 0.9 * bump(u, 0.66, 0.025)
    st.blush = ease(u, 0.4, 0.45) * (1 - ease(u, 0.95, 1.0))
    st.lid = 1.25 if 0.36 < u < 0.6 else 0.62 if u > 0.86 else 0.97
    st.gaze = -18 if u > 0.86 else 0
    reach = ease(u, 0.52, 0.58)  # tay chộp xuống cạp quần ở mắt cá
    drop_y = 86 * st.drop
    l_rest, r_rest = (GRIP_L[0], GRIP_L[1] + drop_y), (GRIP_R[0], GRIP_R[1] + drop_y)
    l_up, r_up = (70, 112), (288, 108)
    if u < 0.52:
        lh, rh = mix(l_rest, l_up, up), mix(r_rest, r_up, up)
        le, re = mix((78, 233), (58, 170), up), mix((277, 229), (300, 168), up)
        mode = "open" if up > 0.3 else "grip"
    else:
        low_l, low_r = (GRIP_L[0] + 6, GRIP_L[1] + 86 * (1 - yank)), (GRIP_R[0] - 6, GRIP_R[1] + 86 * (1 - yank))
        lh, rh = mix(l_up, low_l, reach), mix(r_up, low_r, reach)
        le, re = mix((58, 170), (70, 262), reach), mix((300, 168), (288, 258), reach)
        mode = "grip" if reach > 0.8 else "open"
    st.left, st.right = Arm(lh, le, mode), Arm(rh, re, mode)
    if 0.36 < u < 0.5:
        st.fx.append(("bang", (330, 40), ease(u, 0.36, 0.4)))
    if 0.42 < u < 0.62:
        st.fx.append(("sweat", (276, 92 + 60 * ease(u, 0.44, 0.6)), 1))
    if 0.64 < u < 0.74:
        st.fx.append(("speed", (176, 300), 1 - ease(u, 0.66, 0.74)))
    if u > 0.86:
        st.fx.append(("sweat", (110, 120 + 40 * ease(u, 0.87, 1)), 1))
    return st


def butt_wiggle(u, t, ctx):
    """Quay lưng lắc hông ăn mừng, đuôi ve vẩy, rồi quay lại."""
    turn = ease(u, 0.04, 0.2) - ease(u, 0.8, 0.95)
    st = State(yaw=turn, head_yaw=ease(u, 0.02, 0.17) - ease(u, 0.78, 0.92))
    live = ease(u, 0.2, 0.26) * (1 - ease(u, 0.74, 0.8))
    st.wiggle = 22 * sin(2 * pi * 2.6 * u * 4) * live
    st.dip = 8 * live * (0.5 + 0.5 * sin(2 * pi * 2.6 * u * 8))
    st.glance = 0.7 * live * (0.5 + 0.5 * sin(2 * pi * u * 3))
    st.legs = ((-6 * live * sin(2 * pi * 2.6 * u * 4), -10 * live * max(0, sin(2 * pi * 2.6 * u * 4))),
               (6 * live * sin(2 * pi * 2.6 * u * 4), -10 * live * max(0, -sin(2 * pi * 2.6 * u * 4))))
    if live > 0.5:
        st.fx.append(("notes", (320, 80), u))
    return default_arms(st, 0.1 * live)


def slip_fall(u, t, ctx):
    """Trượt chân trên bùn: chân trước vọt ra, chới với, bay ngửa, ngã ngồi phịch
    (bụi), sao quay quanh đầu, rồi đứng dậy. Hai tay buông lưng quần lúc chới với."""
    slide = ease(u, 0.05, 0.16)
    air = arc(u, 0.14, 0.3)
    land = ease(u, 0.27, 0.31)
    up = ease(u, 0.74, 0.9)
    sit = land * (1 - up)
    st = State()
    st.spin = (-0.22 * slide - 0.55 * air) * (1 - land) + 0.06 * bump(u, 0.31, 0.02)
    st.rise = 46 * air * (1 - land)
    st.dip = 46 * sit + 10 * bump(u, 0.31, 0.025)
    fwd = (1 - up) * max(slide, land)
    st.legs = ((62 * fwd, -40 * air * (1 - land) - 6 * sit), (30 * fwd * (1 - 0.3 * air), -26 * air * (1 - land)))
    st.lid = 1.25 if 0.12 < u < 0.3 else 0.55 if 0.31 < u < 0.74 else 0.97
    st.roll = 0.16 * sit * sin(2 * pi * u * 3)
    st.gaze = 22 * sin(2 * pi * u * 3) * sit
    flail = arc(u, 0.1, 0.32)
    if flail > 0.15:
        st.left = Arm((58 - 20 * flail, 205 - 70 * flail), (66, 214 - 24 * flail), "open")
        st.right = Arm((302 + 20 * flail, 196 - 80 * flail), (292, 208 - 28 * flail), "open")
    else:
        default_arms(st, 0.6 * bump(u, 0.92, 0.03))
    if 0.29 < u < 0.42:
        st.fx.append(("dust", (176, 404), ease(u, 0.29, 0.42)))
    if 0.33 < u < 0.74:
        st.fx.append(("stars", (176, 36 + st.dip), u))
    return st


def shiver(u, t, ctx):
    """Run cầm cập (lạnh/sợ): rung tần số cao, quần tụt dần, giật lên."""
    st = State()
    k = ease(u, 0.05, 0.15) * (1 - ease(u, 0.85, 0.95))
    st.shift = 4 * k * sin(t * 70)
    st.roll = 0.03 * k * sin(t * 61)
    sag = (u * 3) % 1
    st.drop = 0.18 * k * smooth(sag / 0.85) * (1 - smooth((sag - 0.85) / 0.1))
    st.pull = 0.8 * k * bump(sag, 0.92, 0.03)
    st.lid = 1.2
    st.dip = 6 * k
    st.fx.append(("shake", (176, 200), k))
    if k > 0.5:
        st.fx.append(("sweat", (280, 90 + 50 * ((u * 2) % 1)), 1))
    default_arms(st, st.pull)
    st.left.hand = (st.left.hand[0], st.left.hand[1] + 86 * st.drop)
    st.right.hand = (st.right.hand[0], st.right.hand[1] + 86 * st.drop)
    return st


def facepalm(u, t, ctx):
    """Tay vỗ lên mắt, đầu cúi, thở dài."""
    k = ease(u, 0.15, 0.3) * (1 - ease(u, 0.8, 0.92))
    st = State(roll=0.1 * k, dip=10 * k, lid=0.97 - 0.5 * k)
    default_arms(st)
    st.right = Arm(mix(GRIP_R, (196, 158), k), mix((277, 229), (292, 214), k), "open" if k > 0.6 else "grip")
    st.front_hand = k > 0.3
    if 0.32 < u < 0.38:
        st.fx.append(("slap", (205, 150), 1))
    if 0.45 < u < 0.8:
        st.fx.append(("sigh", (290, 170 + 0 * u), ease(u, 0.45, 0.8)))
    return st


def _prop_pose(name, reach=(318, 238), elbow=(272, 268), lean=0.0, dip=0.0):
    def pose(u, t, ctx):
        k = ease(u, 0.12, 0.3) * (1 - ease(u, 0.9, 1.0))
        st = State(prop=name, prop_t=u, lean=lean * k, dip=dip * k, focus=0.85)
        default_arms(st)
        hand = mix(GRIP_R, reach, k)
        st.right = Arm(hand, mix((277, 229), elbow, k), "prop" if k > 0.15 else "grip")
        st.gaze = 26 * k
        return _prop_motion(name, st, u, t, k)

    return pose


def _prop_motion(name, st, u, t, k):
    if name == "magnify":
        eye = ease(u, 0.14, 0.3) * (1 - ease(u, 0.55, 0.68))
        # Kính đặt ngay trước con mắt: tay ở dưới, cán dựng đứng.
        st.right = Arm(mix(st.right.hand, (196, 250), eye), mix(st.right.elbow, (296, 262), eye), "prop")
        st.aim = -1.4 if eye > 0.5 else None
        st.front_hand = True
        st.lid = 1.15
        st.gaze = 6 * eye + st.gaze * (1 - eye)
        st.lean += 0.05 * eye
        st.prop_eye = eye
    if name == "shovel":
        st.aim = 1.05
        for m in (0.4, 0.68):
            d = arc(u, m - 0.12, m + 0.04)
            st.dip += 18 * d
            st.lean += 0.12 * d
            if m < u < m + 0.14:
                st.fx.append(("dirt", (380, 404), (u - m) / 0.14))
    elif name == "pickaxe":
        st.aim = 0.55
        for m in (0.38, 0.55, 0.72):
            if m - 0.02 < u < m + 0.06:
                st.fx.append(("sparks", None, (u - m + 0.02) / 0.08))
    elif name == "tape":
        if 0.78 < u < 0.86:  # thước dây bật ngược vào mặt
            st.fx.append(("bang", (300, 40), 1))
            st.lid = 0.3
    elif name == "camera":
        if 0.5 < u < 0.56:
            st.fx.append(("flash", None, (u - 0.5) / 0.06))
    elif name == "map":
        if 0.62 < u < 0.82:  # gió thổi tấm bản đồ úp vào mặt
            st.fx.append(("wind", (60, 120), u))
    elif name == "flashlight":
        if u < 0.32:
            st.prop_t = -1 if int(u * 40) % 3 == 0 else u  # chập chờn khi bật
    return st


POSES = {
    "turn_back": (turn_back, 0.3),
    "turn_front": (turn_front, 0.7),
    "look_back": (look_back, 0.35),
    "pants_drop": (pants_drop, 0.32),
    "butt_wiggle": (butt_wiggle, 0.4),
    "slip_fall": (slip_fall, 0.28),
    "shiver": (shiver, 0.3),
    "facepalm": (facepalm, 0.34),
    "magnify": (_prop_pose("magnify", (322, 300), (282, 300), lean=-0.06, dip=10), 0.35),
    "flashlight": (_prop_pose("flashlight", (318, 250), (275, 270)), 0.35),
    "shovel": (_prop_pose("shovel", (300, 300), (270, 285), dip=4), 0.4),
    "tape": (_prop_pose("tape", (320, 262), (278, 278)), 0.4),
    "camera": (_prop_pose("camera", (240, 168), (292, 220)), 0.5),
    "pickaxe": (_prop_pose("pickaxe", (318, 230), (285, 250)), 0.4),
    "map": (_prop_pose("map", (300, 230), (280, 255)), 0.4),
}
PEAK = {k: v[1] for k, v in POSES.items()}
# Tư thế được phép rời cả hai tay khỏi lưng quần (gag có chủ đích).
FREE_HANDS = {"pants_drop", "slip_fall"}
BACK_VIEW = {"turn_back", "look_back", "pants_drop", "butt_wiggle"}

# Gợi ý tư thế theo từ khóa lời đọc (đạo diễn tự chọn khi story bật "cast41": "auto").
HINTS = [
    (("kính lúp", "soi kỹ", "nhìn kỹ", "quan sát kỹ"), "magnify"),
    (("đèn pin", "bóng tối", "hang", "tối om"), "flashlight"),
    (("đào", "xẻng", "khai quật", "dưới lòng đất"), "shovel"),
    (("đo", "dài bao nhiêu", "rộng bao nhiêu", "kích thước"), "tape"),
    (("chụp", "ghi lại", "bức ảnh", "hình ảnh"), "camera"),
    (("gõ", "đập", "tảng đá", "mẫu đá"), "pickaxe"),
    (("bản đồ", "đường đi", "lộ trình"), "map"),
    (("phía sau", "sau lưng", "quay lại nhìn"), "look_back"),
    (("trơn", "trượt", "té", "ngã"), "slip_fall"),
    (("lạnh", "run", "sợ", "rợn"), "shiver"),
    (("hóa ra", "trời ơi", "ủa", "vô lý"), "facepalm"),
    (("ăn mừng", "tuyệt vời", "quá đã"), "butt_wiggle"),
    (("xấu hổ", "quê", "ngượng"), "pants_drop"),
]


def suggest(text):
    low = text.lower()
    for words, pose in HINTS:
        if any(w in low for w in words):
            return pose
    return None


# ---------------------------------------------------------------- vẽ


def _hand(c, arm, sign):
    x, y = arm.hand
    if arm.mode == "grip":
        a.grip(c, arm.hand, sign)
    elif arm.mode == "open":
        c.save()
        c.translate(x, y)
        c.scale(sign, 1)
        hand_open(c, 0, 0)
        c.restore()
    elif arm.mode == "point":
        a.point(c, arm.hand)


def _limb(c, shoulder, arm):
    elbow = arm.elbow or mix(shoulder, arm.hand, 0.5)
    a.arm(c, shoulder, elbow, arm.hand)


def _leg_tubes(c, legs, lifts):
    for (hx, fx), (dx, dy) in zip(((140, 123), (212, 224)), legs):
        for col, w in ((INK, 29), (STEEL, 19), (ICE, 6)):
            line(c, [(hx, HIP_Y), (fx + dx, 388 + dy)], col, w)


def _back_pants(c, st, drop):
    """Mặt sau quần: đường may giữa, hai túi sau, che nút trước."""
    y0 = 320 + 86 * drop
    sq = 1 - 0.7 * drop
    c.save()
    c.translate(0, y0)
    c.scale(1, sq)
    c.translate(0, -320)
    dot(c, 178, 322, 11, "F2A00B")
    line(c, [(178, 316), (178, 368)], "BD5708", 5)
    for x0 in (112, 196):
        a.path(c, "EF9904", [(x0, 330), (x0 + 48, 330), (x0 + 44, 356), (x0 + 24, 366), (x0 + 4, 356)], 4, "AD5E07")
        line(c, [(x0 + 6, 336), (x0 + 42, 336)], "FFE369", 3)
    c.restore()


def _pants(c, st, left, right, t):
    if st.drop <= 0:
        a.pants(c, left, right, st.pull, t, legs=st.legs)
        return
    s = st.drop
    scale = 1 - 0.74 * s
    c.save()
    c.translate(0, 270 + 86 * s)
    c.scale(1, scale)
    c.translate(0, -270)
    a.pants(c, (left[0], 270 + (left[1] - 270 - 86 * s) / scale), (right[0], 270 + (right[1] - 270 - 86 * s) / scale), st.pull, t, legs=st.legs)
    c.restore()


def _briefs(c, st):
    """Quần đùi xanh hình vịt (comedy.safety_shorts), thu nhỏ vừa hông."""
    c.save()
    c.translate(176, 330)
    c.scale(0.72, 0.62)
    c.translate(-176, -318)
    safety_shorts(c)
    c.restore()


def _blush(c, k):
    if k <= 0:
        return
    for x0 in (62, 178):
        for j in range(3):
            line(c, [(x0 + 11 * j, 186), (x0 + 11 * j + 8, 175)], "FF6F91", 5, k)


def _fx(c, st, t, aim_pt):
    for kind, pos, k in st.fx:
        if kind == "bang":
            x, y = pos
            line(c, [(x, y), (x, y + 60 * k)], Y, 14)
            if k > 0.8:
                dot(c, x, y + 82, 8, Y)
        elif kind == "sweat":
            sweat(c, pos[0], pos[1], 11)
        elif kind == "stars":
            x, y = pos
            for j in range(4):
                ang = 2 * pi * (k * 2.2 + j / 4)
                _star(c, x + 95 * cos(ang), y + 22 * sin(ang), 15)
        elif kind == "dust":
            x, y = pos
            for j in range(6):
                r = 14 + 22 * k
                dot(c, x + (j - 2.5) * 40 * (0.6 + k), y - 8 * sin(j), r * (1 - 0.5 * k), "E9D6B5", 1 - k)
        elif kind == "speed":
            x, y = pos
            for j in range(4):
                line(c, [(x - 120 + 70 * j, y + 70), (x - 120 + 70 * j, y + 70 - 90 * k)], WHITE, 5, k)
        elif kind == "notes":
            x, y = pos
            for j in range(2):
                yy = y - 50 * ((k * 3 + j * 0.5) % 1)
                dot(c, x + 40 * j, yy, 10, NAVY)
                line(c, [(x + 40 * j + 9, yy), (x + 40 * j + 9, yy - 34)], NAVY, 4)
        elif kind == "shake":
            if k > 0.2:
                for side in (-1, 1):
                    for j in range(3):
                        xx = 176 + side * (150 + 10 * j)
                        line(c, [(xx, 220 + 30 * j), (xx + side * 12, 232 + 30 * j)], WHITE, 4, k)
        elif kind == "slap":
            splats(c, pos[0] + 30, pos[1] - 20, 0.7)
        elif kind == "sigh":
            x, y = pos
            dot(c, x + 30 * k, y - 10 * k, 16 * (1 - 0.5 * k), "E8F4FF", 1 - k)
            dot(c, x + 52 * k, y - 22 * k, 10 * (1 - 0.5 * k), "E8F4FF", 1 - k)
        elif kind == "dirt":
            x, y = pos
            for j in range(7):
                vx, vy = 60 + 25 * j, -260 - 30 * (j % 3)
                px, py = x + vx * k, y + vy * k + 420 * k * k
                dot(c, px, py, 7 + j % 3 * 2, "7A4E33")
        elif kind == "sparks" and aim_pt:
            x, y = aim_pt
            for j in range(6):
                ang = -pi / 2 + (j - 2.5) * 0.45
                r = 20 + 60 * k
                line(c, [(x + r * 0.5 * cos(ang), y + r * 0.5 * sin(ang)), (x + r * cos(ang), y + r * sin(ang))], Y, 5, 1 - k)
        elif kind == "flash" and aim_pt:
            from ink import glow
            glow(c, aim_pt[0], aim_pt[1], 260 * (1 - k) + 40, WHITE, 1 - k)
        elif kind == "wind":
            x, y = pos
            for j in range(3):
                xx = x + 220 * ((k * 4 + j * 0.3) % 1)
                line(c, [(xx, y + 30 * j), (xx + 60, y + 30 * j - 6)], WHITE, 4, 0.8)


def _star(c, x, y, r):
    pts = []
    for j in range(10):
        rr = r if j % 2 == 0 else r * 0.45
        ang = -pi / 2 + j * pi / 5
        pts.append((x + rr * cos(ang), y + rr * sin(ang)))
    a.path(c, Y, pts, 3)


# --- đạo cụ: vẽ trong hệ cổ tay, trục +x hướng về mục tiêu


def _prop(c, name, st, t):
    u = st.prop_t
    tip = None
    if name == "magnify":
        line(c, [(-8, 6), (30, -4)], "6B3F22", 13)
        c.arc(70, -14, 38, 0, 2 * pi)
        a.src(c, "BFEFFF", 0.45)
        c.fill()
        c.new_path()
        c.arc(70, -14, 38, 0, 2 * pi)
        a.src(c, BRASS)
        c.set_line_width(10)
        c.stroke()
        if st.prop_eye > 0.85:
            c.save()
            c.arc(70, -14, 34, 0, 2 * pi)
            c.clip()
            dot(c, 70, -14, 34, WHITE)
            dot(c, 66, -14, 24, "F6A623")
            dot(c, 66, -14, 12, INK)
            dot(c, 58, -22, 6, WHITE)
            c.restore()
        sweep = (u * 2.5) % 1
        line(c, [(50 + 30 * sweep, -38), (40 + 30 * sweep, -2)], WHITE, 6, 0.8)
        tip = (70, -14)
    elif name == "flashlight":
        if u >= 0:
            c.new_path()
            c.move_to(64, -10)
            c.line_to(300, -70)
            c.line_to(300, 60)
            c.line_to(64, 10)
            c.close_path()
            a.src(c, "FFF6B0", 0.38)
            c.fill()
        a.path(c, "2D3A7A", [(-14, -10), (44, -10), (64, -18), (64, 18), (44, 10), (-14, 10)], 5)
        dot(c, 64, 0, 9, "FFF6B0" if u >= 0 else "666666")
        tip = (300, 0)
    elif name == "shovel":
        a.path(c, "8A5A33", [(-60, -5), (110, -5), (110, 5), (-60, 5)], 4)
        a.path(c, "B8C4D6", [(108, -24), (160, -20), (176, 0), (160, 20), (108, 24)], 5)
        tip = (176, 0)
    elif name == "tape":
        a.path(c, Y, [(-22, -22), (22, -22), (22, 22), (-22, 22)], 5)
        dot(c, 0, 0, 9, NAVY)
        out = 330 * ease(u, 0.3, 0.55) * (1 - ease(u, 0.76, 0.8))
        if out > 4:
            line(c, [(22, 8), (22 + out, 8)], "FFE36E", 9)
            for j in range(int(out // 30)):
                line(c, [(32 + 30 * j, 4), (32 + 30 * j, 12)], NAVY, 2)
            a.path(c, STEEL, [(18 + out, -2), (28 + out, -2), (28 + out, 18), (18 + out, 18)], 3)
        tip = (22 + out, 8)
    elif name == "camera":
        a.path(c, "2D3A7A", [(-34, -26), (34, -26), (34, 26), (-34, 26)], 5)
        dot(c, 0, 0, 16, INK)
        dot(c, 0, 0, 9, CYAN)
        a.path(c, Y, [(14, -34), (30, -34), (30, -26), (14, -26)], 3)
        tip = (0, 0)
        if u > 0.56:  # ảnh lấy liền trượt ra
            k = ease(u, 0.56, 0.7)
            a.path(c, WHITE, [(-26, 26), (26, 26), (26, 26 + 56 * k), (-26, 26 + 56 * k)], 3)
    elif name == "pickaxe":
        swing = sum(arc(u, m - 0.1, m + 0.02) for m in (0.38, 0.55, 0.72))
        c.rotate(-0.9 * swing)
        a.path(c, "8A5A33", [(-30, -5), (120, -5), (120, 5), (-30, 5)], 4)
        a.path(c, "B8C4D6", [(112, -8), (118, -54, 150, -78, 176, -84), (140, -56, 132, -30, 128, -8),
                              (128, 8), (132, 30, 140, 56, 176, 84), (150, 78, 118, 54, 112, 8)], 4)
        a.path(c, "5C6B82", [(108, -16), (134, -16), (134, 16), (108, 16)], 4)
        tip = (176, 84)
    elif name == "map":
        flap = 0.12 * sin(t * 9)
        cover = ease(u, 0.62, 0.7) * (1 - ease(u, 0.8, 0.86))
        c.save()
        c.translate(-40 * cover, -60 * cover)
        c.transform(a.ca.Matrix(1, flap, 0, 1, 0, 0))
        a.path(c, "F6E7C1", [(0, -70), (150, -70), (150, 70), (0, 70)], 4)
        for x0 in (50, 100):
            line(c, [(x0, -68), (x0, 68)], "D9C59A", 3)
        line(c, [(8, -40), (40, -20), (60, 10), (100, 30), (146, 20)], "4CC9FF", 6)
        for j in range(6):
            dot(c, 24 + 18 * j, 44 - 12 * j, 3.5, RED)
        line(c, [(120, -46), (136, -30)], RED, 5)
        line(c, [(136, -46), (120, -30)], RED, 5)
        c.restore()
        tip = (75, 0)
    return tip


def grounded_turn(pose,u,t,ctx):
    """Motivated three-quarter turn, never mirror-flip the flat rig.
    Head leads, torso follows, weight transfers over the supporting foot.
    For these look/reaction shots a partial turn is more readable than 180°.
    """
    if pose=='turn_front':
        body=.37*(1-ease(u,.12,.55))
        head=.44*(1-ease(u,.06,.42))
        phase=arc(u,.10,.53)
    elif pose=='turn_back':
        body=.38*ease(u,.15,.58)
        head=.46*ease(u,.06,.46)
        phase=arc(u,.15,.58)
    else:
        body=.37*(ease(u,.10,.42)-ease(u,.68,.96))
        head=.45*(ease(u,.04,.34)-ease(u,.61,.90))
        phase=arc(u,.10,.42)+arc(u,.68,.96)
    st=State(yaw=body,head_yaw=head,shift=6*phase,dip=4*phase,
             roll=-.04*phase,gaze=10*phase)
    first=arc(u,.13,.30)+arc(u,.72,.85)
    second=arc(u,.29,.52)+arc(u,.83,.97)
    st.legs=((-7*first,-8*first),(8*second,-8*second))
    if pose=='butt_wiggle':
        st.wiggle=9*sin(t*8)*body
    return default_arms(st)

def stair_performance(u,t,ctx):
    if u<.52:
        # Alternating foot lifts before the actual slip; torso follows trajectory.
        st=State(yaw=.22,head_yaw=.31,dip=4*sin(pi*clamp(u/.52))**2,
                 gaze_y=.45)
        st.legs=((-14*arc(u,.02,.20),-16*arc(u,.02,.20)),
                 (15*arc(u,.20,.40),-20*arc(u,.20,.40)))
        return default_arms(st)
    # Map the old flail/impact/settle to the descending portion.
    q=(u-.52)/.48
    st=slip_fall(min(.74,q*.74),t,ctx)
    # Vertical descent comes from shared stair_path, not a second fake jump.
    st.rise*=.28
    return st

def draw(c, pose, t, u, x, y, h, lean, look, *, acting=None, on_anchor=None, on_sole=None, on_glass=None):
    fn, _ = POSES[pose]
    u = clamp(u)
    acting = acting or {}
    # Quay người có khối là mặc định cho cả clip ngắn và dài (chủ kênh 14/12/2026).
    # Chỉ khi khai báo turn_style="flip" mới dùng kiểu lật phẳng cũ.
    TURNS = ('turn_front','turn_back','look_back','butt_wiggle')
    if pose in TURNS and not acting.get('turn_style'):
        acting = dict(acting, turn_style='grounded_quarter')
    if acting.get('window_action') and pose=='look_back':
        k=ease(u,0,.40)
        st=State(head_yaw=.30*ease(u,.15,.60),roll=-.05*ease(u,.25,.58),gaze_y=-.8*ease(u,.25,.65))
        default_arms(st)
        st.right=Arm((305,236),(275,251),'open')
    elif acting.get('turn_style')=='grounded_quarter' and pose in ('turn_front','turn_back','look_back','butt_wiggle'):
        st=grounded_turn(pose,u,t,acting)
    elif acting.get('stair_style')=='descent_v2' and pose=='slip_fall':
        st=stair_performance(u,t,acting)
    else:st = fn(u, t, acting)
    default_arms(st)
    gy = acting.get("gaze_y") or 0.0
    aim = st.aim if st.aim is not None else atan2(0.6 * gy, max(0.25, abs(look)))
    yaw = clamp(st.yaw)
    head_yaw = clamp(st.head_yaw if st.head_yaw is not None else yaw)
    back = yaw >= 0.5
    # Cartoon turn: bề ngang co còn ~45% ở góc nghiêng rồi lật mặt, không thành que.
    cy = cos(pi * yaw)
    sx = (1 if cy >= 0 else -1) * (0.45 + 0.55 * abs(cy))
    ch = cos(pi * head_yaw)
    hx = (1 if ch >= 0 else -1) * (0.62 + 0.38 * abs(ch))
    volume = acting.get("turn_style") == "grounded_quarter" and pose in TURNS and max(yaw,head_yaw)<.5
    turn = 0.
    if volume:
        # Elliptical cross sections. Project the features independently of the shell.
        side = 1 if look >= 0 else -1
        turn = side * sin(pi*head_yaw)
        pivot = side * sin(pi*yaw)
        sx = hypot(cy, .90*pivot)
        hx = hypot(ch, .96*turn)
        st.shift *= .35
        if 'stride' in acting:
            stride=acting['stride']
            # Project two alternating steps around a translating hip.
            stride_length=88*380/484
            st.legs=tuple(((clamp(2*stride-j)-stride)*stride_length/sx,
                           -15*sin(pi*clamp(2*stride-j))) for j in (0,1))[::-1]
            st.dip -= 4*sin(2*pi*stride)**2
        st.lean = acting.get("tilt", 0.) + .046*pivot
        for arm, sign in ((st.left,-1),(st.right,1)):
            far = max(0, sign*pivot)
            arm.hand = (arm.hand[0]+16*pivot-11*sign*far, arm.hand[1]-6*far)
            arm.elbow = (arm.elbow[0]+21*pivot-27*sign*far, arm.elbow[1]+9*far)
        st.roll += .055*turn
    breath = sin(t * 2.87)

    c.save()
    c.new_path()
    c.set_line_join(1)
    c.set_line_cap(1)
    c.translate(x, y)
    floor = acting.get("floor_angle", radians(lean))
    c.rotate(floor)
    c.scale(h / 380, h / 380)
    c.translate(-176, -412)
    # Bóng đổ co theo khi nhảy, giãn khi ngồi phịch.
    dot_w = 120 * (1 - 0.3 * clamp(st.rise / 60) + 0.25 * clamp(st.dip / 70))
    c.save()
    c.translate(176, 412)
    c.scale(1, 0.16)
    dot(c, 0, 0, dot_w, NAVY, 0.18)
    c.restore()

    # Xoay quanh hông khi ngã.
    c.translate(176, HIP_Y + 40)
    c.rotate(st.spin)
    c.translate(-176, -(HIP_Y + 40))
    c.translate(st.shift, -st.rise)
    # Cả thân xoay: thu hẹp và lật ngang quanh trục giữa (không chỉ đầu).
    c.save()
    c.translate(176 + st.wiggle * 0.25, 0)
    c.scale(sx, 1)
    c.translate(-176, 0)

    if not back:
        c.save()
        c.translate(st.wiggle, st.dip)
        a.ribbon(c, t, st.pull)
        c.restore()
    for (fx, ang), (dx, dy) in zip(((123, -0.024), (224, 0.01)), st.legs):
        c.save()
        c.translate(dx, dy)
        if on_sole is not None:
            # Đế giày tính theo đúng góc xoay của bàn chân (kể cả khi nhấc/ngã).
            c.save()
            c.translate(fx, 394)
            c.rotate(ang + 0.004 * dy)
            on_sole(*c.user_to_device(5, 13))
            c.restore()
        a.foot(c, fx, 394, ang + 0.004 * dy)
        c.restore()
    # Thân trên (hạ theo dip, hông lắc theo wiggle).
    c.save()
    c.translate(0, st.dip)
    if st.drop > 0.05 or st.dip > 12 or any(abs(v) > 12 for leg in st.legs for v in leg):
        c.save()
        c.translate(st.wiggle, 0)
        _leg_tubes(c, [(dx, dy - st.dip) for dx, dy in st.legs], st.feet_lift)
        c.restore()
    c.save()
    c.translate(0, 300)
    if volume: c.rotate(st.lean)
    c.transform(a.ca.Matrix(1, 0, -st.shift / 100, 1 - st.bend / 100, 0, 0))
    c.translate(0, -300)
    a.torso(c)
    c.restore()
    left, right = st.left, st.right
    shoulder_dx = 76*st.lean if volume else 0.
    _limb(c, (SHOULDER_L[0]+shoulder_dx, SHOULDER_L[1]), left)
    if not st.front_hand:
        _limb(c, (SHOULDER_R[0]+shoulder_dx, SHOULDER_R[1]), right)
    c.save()
    c.translate(st.wiggle, 0)
    if st.drop > 0.02:
        _briefs(c, st)
    legs_rel = tuple((dx, dy - st.dip) for dx, dy in st.legs)
    st_l = State(**{**st.__dict__, "legs": legs_rel})
    pin_l = left.hand if left.mode == "grip" else (GRIP_L[0], GRIP_L[1] + 86 * st.drop)
    pin_r = right.hand if right.mode == "grip" else (GRIP_R[0], GRIP_R[1] + 86 * st.drop)
    _pants(c, st_l, pin_l, pin_r, t)
    if back:
        _back_pants(c, st, st.drop)
    c.restore()
    if back:
        c.save()
        c.translate(176 + st.wiggle * 1.4, 336 + 86 * st.drop * 0.6)
        c.rotate(-1.15 + 0.22 * sin(t * 6) + 0.02 * st.wiggle)
        c.scale(0.8, 0.8)
        c.translate(-134, -306)
        a.ribbon(c, t, st.pull)
        c.restore()
    grips = 0
    for arm, sign in ((left, 1), (right, -1)):
        if arm.mode == "grip":
            grips += 1
        if arm.mode != "prop" and not (st.front_hand and arm is right):
            _hand(c, arm, sign)
    if on_anchor is not None:
        g = left.hand if left.mode == "grip" else right.hand if right.mode == "grip" else left.hand
        # Bàn tay mỏng đi khi thân đang xoay nghiêng: thu bán kính kiểm theo bề ngang.
        base = 11 * h / 380
        # Không thu dưới ngưỡng kiểm 9,6 px (bàn tay vẫn đủ rộng ở mọi cỡ ≥ 286 px).
        on_anchor("grip", *c.user_to_device(g[0] - 4, g[1] - 1), max(base * max(0.62, abs(sx)), min(base, 9.6)))
    c.restore()  # dip
    c.restore()  # squash

    # Đầu: đi trước thân một nhịp, thu hẹp riêng theo head_yaw.
    c.save()
    c.translate(0, st.dip * 0.95)
    c.translate(176 + st.wiggle * 0.3, 0)
    c.scale(hx, 1)
    c.translate(-176, 0)
    if head_yaw < 0.5:
        c.save()
        side = sin(pi * head_yaw)
        travel = 110*st.lean + 5*turn if volume else 22*side
        c.translate(48 + st.shift + travel, 14 + st.bend + 2 * breath)
        gaze = st.gaze + (30 * side if look >= 0 else -30 * side) + 20 * look * (1 - side)
        if volume:
            gaze = 19*look + 6*turn
            st.roll += st.lean*.62
            for mark in acting.get("blinks", (.22,.81)):
                st.lid *= 1-.92*bump(u,mark,.017)
        a.head(c, t, u * 2.15, 0, st.roll - 0.04, max(-33, min(33, gaze)), max(-14, min(14, 10 * gy + 14 * st.gaze_y)), st.lid, st.focus, on_glass=on_glass, turn=turn)
        if on_anchor is not None:
            c.translate(123, 190)
            c.rotate(st.roll - 0.04)
            on_anchor("face", *c.user_to_device(142 + 32*turn - 123, 137 - 190), 26 * h / 380)
        c.restore()
        c.save()
        c.translate(48, 14)
        _blush(c, st.blush)
        c.restore()
    else:
        rear_head(c, t, clamp(max(1 - head_yaw, st.glance)) if head_yaw < 0.999 or st.glance else 0, st.roll - 0.04 + 0.2 * st.glance)
        if on_anchor is not None:
            on_anchor("face", *c.user_to_device(176, 150), 26 * h / 380)
    c.restore()

    if st.front_hand:
        c.save()
        c.translate(0, st.dip)
        _limb(c, SHOULDER_R, right)
        if right.mode != "prop":
            _hand(c, right, -1)
        c.restore()
    # Đạo cụ + tay cầm, vẽ sau đầu để không bị che.
    aim_pt = None
    if st.prop:
        c.save()
        c.translate(0, st.dip)
        c.translate(*right.hand)
        c.rotate(aim + right.angle)
        c.scale(1.35, 1.35)
        tip = _prop(c, st.prop, st, t)
        dev = c.user_to_device(*tip) if tip else None
        c.restore()
        if dev:
            aim_pt = c.device_to_user(*dev)
        c.save()
        c.translate(0, st.dip)
        a.grip(c, right.hand, -1, "prop")
        c.restore()
    _fx(c, st, t, aim_pt)
    c.restore()
    return grips
