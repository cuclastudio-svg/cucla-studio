"""Tư thế + tính cách cho 6 nhân vật người (skin rig V3, cùng cách với Bíp).

Mỗi người có nhịp (tempo), biên độ (energy) và động tác riêng với đạo cụ (use_prop).
Góc dương = ngược chiều kim đồng hồ trên màn hình. Đơn vị nâng người: px ảnh gốc.
"""
from math import sin, pi

import rig_v3

PERSONA = {
    #        tempo  energy  dáng đứng/tính cách                    đạo cụ & động tác riêng
    "mam":  dict(tempo=.65, energy=.6, sign="tap_cane",
                 trait="hiền, chậm, quan sát sự sống nhỏ", prop="gậy gỗ + kính lúp đồng"),
    "dau":  dict(tempo=.9, energy=.8, sign="think",
                 trait="thận trọng, đánh số mọi dấu vết", prop="sổ ô vuông + bút chì"),
    "nhip": dict(tempo=1.35, energy=1.2, sign="check_vital",
                 trait="nhanh, ấm, đọc tín hiệu cơ thể", prop="vòng đo sinh hiệu ở cổ tay"),
    "vien": dict(tempo=.75, energy=.7, sign="scope_look",
                 trait="điềm tĩnh, nhìn khung lớn", prop="ống quan sát gập"),
    "lam":  dict(tempo=1.0, energy=.85, sign="scan",
                 trait="chính xác, đo trước khi làm", prop="bảng đo / máy quét"),
    "tin":  dict(tempo=.85, energy=.9, sign="radio_call",
                 trait="cộc nhưng tốt bụng, giữ lời", prop="bộ đàm cũ"),
}
COMMON = ("idle", "talk", "nod", "walk", "surprise", "happy", "think", "use_prop", "turn", "shiver")
SIGNATURE = {"mam": ("tap_cane", "peer"), "dau": ("think", "note"), "nhip": ("check_vital", "ready"),
             "vien": ("scope_look",), "lam": ("scan",), "tin": ("radio_call",)}
ACTIONS = {cid: COMMON + tuple(a for a in SIGNATURE[cid] if a not in COMMON) for cid in PERSONA}


def _e(v):
    v = max(0.0, min(1.0, v))
    return v * v * (3 - 2 * v)


def _arc(v):
    return sin(pi * max(0.0, min(1.0, v)))


def _hold(u, a=.2, b=.85):
    """Lên trong [0,a], giữ, xuống trong [b,1]."""
    return _e(u / a) * (1 - _e((u - b) / (1 - b)))


def make(cid):
    P = PERSONA[cid]
    T, E = P["tempo"], P["energy"]

    def pose(action, u, t):
        if action == "use_prop":
            action = P["sign"]
        if action not in ACTIONS[cid]:
            raise ValueError(f"HOLD people_v3: {cid} chưa có động tác '{action}'")
        j = dict(body=.5 * sin(2 * pi * .3 * T * t), head=.9 * sin(2 * pi * .35 * T * t + 1),
                 prop_arm=.8 * sin(2 * pi * .3 * T * t + 2))
        lift, bx, flip = 0.0, 0.0, False
        if action == "idle":
            pass
        elif action == "talk":
            j["head"] = 2.2 * E * sin(2 * pi * 1.8 * T * t)
            j["prop_arm"] = 2.5 * E * sin(2 * pi * .9 * T * t)
            j["body"] = .8 * sin(2 * pi * .9 * T * t)
        elif action == "nod":
            j["head"] = -5 * _arc((u * 2) % 1) * (u < .95)
        elif action == "walk":
            ph = 2 * pi * 1.6 * T * t
            # ảnh toàn thân phẳng: hai chân chỉ lệch nhẹ (xoay ngược nhiều sẽ xé đáy quần)
            j["leg_l"] = 2.2 * sin(ph)
            j["leg_r"] = 2.2 * sin(ph + .6)
            j["body"] = 1.6 * sin(ph)
            j["head"] = 1.5 * sin(2 * ph + .5)
            j["arm_r"] = -6 * sin(ph)
            lift = 10 * E * abs(sin(ph))
        elif action == "surprise":
            k = _arc(u / .45)
            j["head"] = 6 * k
            j["body"] = 2.5 * k
            j["prop_arm"] = 3 * k
            lift = 28 * E * _arc(u / .3)
        elif action == "happy":
            b = abs(sin(2 * pi * 1.5 * T * t))
            lift = 22 * E * b
            j["head"] = 3 * sin(2 * pi * 1.5 * T * t)
            j["prop_arm"] = 3 * b
            j["arm_r"] = 4 * b
        elif action == "think":
            k = _e(u / .25)
            j["head"] = 4 * k
            j["prop_arm"] = (2.5 * sin(2 * pi * 2.2 * t) if cid == "dau" else -3) * k
            j["body"] = -1 * k
        elif action == "turn":
            flip = u >= .5
            lift = -6 * _arc(u)
        elif action == "shiver":
            j["body"] = .8 * sin(2 * pi * 13 * t)
            j["head"] = 1.5 * sin(2 * pi * 11 * t)
            j["prop_arm"] = 1.2 * sin(2 * pi * 12 * t)
        # ---- động tác riêng với đạo cụ ----
        elif action == "tap_cane":      # Cụ Mầm gõ gậy hai lần, nghiêng đầu cười
            tap = _arc((u * 2.5) % 1) if u < .8 else 0
            j["prop_arm"] = 3.5 * tap
            j["head"] = 3 * _hold(u) + .8 * tap
            j["body"] = 1 * tap
        elif action == "peer":          # Cụ Mầm cúi nhìn sát vật nhỏ
            k = _hold(u, .3, .8)
            j["head"] = -7 * k
            j["body"] = -2.5 * k
            j["prop_arm"] = 2 * k
        elif action == "note":          # Anh Dấu nâng sổ, cúi ghi
            k = _hold(u)
            j["book_arm"] = -7 * k
            j["head"] = -5 * k + .6 * sin(2 * pi * 4 * t) * k
            j["prop_arm"] = 4 * k
        elif action == "check_vital":   # Bé Nhịp nâng cổ tay xem vòng sinh hiệu
            k = _hold(u, .18, .82)
            j["prop_arm"] = -14 * k
            j["head"] = -6 * k
            j["body"] = -1 * k
        elif action == "ready":         # Bé Nhịp nhún sẵn sàng
            b = abs(sin(2 * pi * 2.2 * t))
            lift = 14 * b
            j["arm_r"] = 6 * b
            j["head"] = 2 * sin(2 * pi * 2.2 * t)
        elif action == "scope_look":    # Anh Viễn nâng ống quan sát, ngẩng nhìn xa
            k = _hold(u, .25, .85)
            j["prop_arm"] = 10 * k
            j["head"] = 2.5 * k
            j["body"] = .8 * k
        elif action == "scan":          # Chị Lam nâng bảng đo, liếc xuống đọc số
            k = _hold(u, .2, .85)
            j["prop_arm"] = 8 * k + 1.2 * sin(2 * pi * 1.3 * t) * k
            j["head"] = -5 * k
        elif action == "radio_call":    # Bác Tín đưa bộ đàm sát miệng, nghiêng đầu nói
            k = _hold(u, .2, .85)
            j["prop_arm"] = 4 * k
            j["head"] = -2.5 * k + 1.5 * sin(2 * pi * 2.4 * t) * k
            j["body"] = .8 * k
        return j, lift, bx, flip

    return pose


for _cid in PERSONA:
    rig_v3.POSES[_cid] = (make(_cid), ACTIONS[_cid])
