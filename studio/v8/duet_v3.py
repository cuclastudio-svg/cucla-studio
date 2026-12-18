"""Cảnh tương tác Cục Lạ ↔ nhân vật phụ (cast V3). Dùng thỉnh thoảng, khi cue có lý do trong truyện.

Beat khai báo: "duet": {"with": "lam", "cue": "shared_test", "side": "left"}
- Bạn diễn bước vào 22 % đầu (đi tới, không trượt), dừng đúng khoảng cách giao tiếp, hai bên nhìn nhau.
- Mỗi cue = chuỗi (động tác bạn diễn, tư thế Cục Lạ) theo nhịp; biểu cảm lấy từ tính cách (people_v3.PERSONA).
- Chỉ dùng góc 3/4 đã có. Đổi hướng = lật ngang đồng tỷ lệ lúc nhún (không bóp mỏng). Không có góc nghiêng 90° hay sau lưng.
draw(c, duet, u, t, cx, gy, ppc) — cx: tâm cặp diễn, gy: mặt đất, ppc: pixel/cm.
"""
import player14
import skin_v3
import people_v3

CUCLA_CM = 110
HEIGHT = {"bip": 40, "mam": 148, "dau": 165, "nhip": 157, "vien": 182, "lam": 168, "tin": 155}
WIDTH = {"bip": 52, "mam": 72, "dau": 60, "nhip": 66, "vien": 54, "lam": 62, "tin": 64}  # cm, nửa rộng ×2
FACES_RIGHT = {"bip": -1}  # PNG gốc: mọi người nhìn sang phải, Bíp nhìn sang trái

# cue → [(từ u, động tác bạn diễn, tư thế Cục Lạ)] — u tính sau đoạn bước vào
PAIRS = {
    "bip": {"follow_vibration": [(0, "follow_vibration", "point"), (.55, "sniff", "magnify")],
            "ground_check": [(0, "sniff", "point"), (.6, "alert", "shock")],
            "false_signal": [(0, "alert", "point"), (.55, "shiver", "facepalm")],
            "greet": [(0, "happy", "idea"), (.6, "talk", "idle")]},
    "lam": {"measure_before_move": [(0, "scan", "think"), (.6, "talk", "idea")],
            "model_conflict": [(0, "talk", "think"), (.55, "think", "shock")],
            "shared_test": [(0, "scan", "magnify"), (.6, "nod", "idea")]},
    "tin": {"repair_signal": [(0, "radio_call", "think"), (.6, "nod", "idea")],
            "old_method_conflict": [(0, "talk", "facepalm"), (.6, "nod", "idle")],
            "listen_to_machine": [(0, "radio_call", "magnify"), (.55, "think", "point")]},
    "mam": {"read_life_sign": [(0, "peer", "magnify"), (.6, "tap_cane", "idea")],
            "protect_or_choose": [(0, "think", "think"), (.55, "talk", "brace")],
            "environment_trace": [(0, "tap_cane", "point"), (.6, "peer", "magnify")]},
    "dau": {"evidence_check": [(0, "note", "map"), (.6, "think", "think")],
            "sequence_rebuild": [(0, "think", "point"), (.55, "note", "idea")],
            "stop_unproven_claim": [(0, "talk", "shock"), (.55, "nod", "facepalm")]},
    "nhip": {"check_vital": [(0, "check_vital", "shiver"), (.6, "talk", "idle")],
             "slow_the_room": [(0, "talk", "brace"), (.6, "nod", "idle")],
             "consent_conflict": [(0, "think", "think"), (.55, "talk", "shock")]},
    "vien": {"scale_compare": [(0, "scope_look", "sky"), (.6, "talk", "shock")],
             "remote_observation": [(0, "scope_look", "sky"), (.55, "nod", "idea")],
             "near_cost_conflict": [(0, "think", "think"), (.55, "talk", "brace")]},
}
for _cid in PAIRS:
    PAIRS[_cid].setdefault("greet", [(0, "happy", "idea"), (.6, "talk", "idle")])

ENTER = .22


def validate(duet):
    cid, cue = duet.get("with"), duet.get("cue")
    if cid not in PAIRS or cue not in PAIRS[cid]:
        raise ValueError(f"HOLD duet: chưa có cảnh tương tác {cid}/{cue}")
    if duet.get("view") in ("side", "back"):
        raise ValueError("HOLD duet: chưa có bản vẽ góc nghiêng/sau lưng; dùng góc 3/4 + lật, hoặc che khuất bằng cảnh")


def draw(c, duet, u, t, cx, gy, ppc):
    validate(duet)
    cid, cue = duet["with"], duet["cue"]
    side = -1 if duet.get("side", "left") == "left" else 1      # bạn diễn đứng bên nào của Cục Lạ
    wide_prop = any(s[2] in ("map", "magnify", "point", "camera", "tape") for s in PAIRS[cid][cue])
    gap = (WIDTH[cid] / 2 + 34 + 26 + (30 if wide_prop else 0) + (40 if any(s[2] == "map" for s in PAIRS[cid][cue]) else 0)) * ppc  # khoảng cách giao tiếp, đạo cụ không đè bạn diễn
    px_end, kx = cx + side * gap / 2, cx - side * gap / 2
    facing = -side * FACES_RIGHT.get(cid, 1)                    # bạn diễn nhìn về Cục Lạ
    if u < ENTER:                                               # bước vào, dừng mềm
        k = u / ENTER
        k = k * k * (3 - 2 * k)
        px = px_end + side * (1 - k) * 2.2 * WIDTH[cid] * ppc
        act, au, pose = ("walk" if cid != "bip" else "scamper"), u / ENTER, "idle"
    else:
        px = px_end
        v = (u - ENTER) / (1 - ENTER)
        steps = PAIRS[cid][cue]
        i = max(n for n, s in enumerate(steps) if v >= s[0])
        start = steps[i][0]
        end = steps[i + 1][0] if i + 1 < len(steps) else 1.0
        act, pose = steps[i][1], steps[i][2]
        au = (v - start) / max(end - start, 1e-6)
    # vẽ người đứng sau trước: bạn diễn cao hơn đứng lùi nửa bước (mặt đất cao hơn 6 px) để có chiều sâu
    back = HEIGHT[cid] > CUCLA_CM
    def partner():
        # nhìn nhau: người cao cúi đầu về phía Cục Lạ, Bíp ngẩng lên; tăng dần khi đã đứng lại
        look = 0.0 if u < ENTER else min(1.0, (u - ENTER) / 0.08)
        tilt = (-5.0 if back else 5.0) * look
        skin_v3.draw(c, cid, act, min(au, 1), px, gy - (6 if back else 0), HEIGHT[cid] * ppc, facing=facing, t=t, gaze=tilt)
    def cucla():
        h = CUCLA_CM * ppc * 380 / 365
        # đạo cụ và cử chỉ của Cục Lạ hướng về bạn diễn: lật đồng tỷ lệ quanh chính chân Cục Lạ
        c.save()
        if side < 0:
            c.translate(kx, 0); c.scale(-1, 1); c.translate(-kx, 0)
        # Cục Lạ ngước nhìn người cao hơn, cúi nhìn Bíp; mắt hướng về bạn diễn (đã lật về phía bạn diễn)
        gy_look = -0.75 if back else 0.6
        acting = dict(gaze_y=gy_look, duration=2.2, energy=.6, role="talk", hit=.35)
        player14.draw(c, pose, t, min(au, 1) if u >= ENTER else (t % 2) / 2, kx, gy, h, 0, 1, acting=acting)
        c.restore()
    if back:
        partner(); cucla()
    else:
        cucla(); partner()
    return dict(partner=(px, gy), cucla=(kx, gy), act=act, pose=pose)
