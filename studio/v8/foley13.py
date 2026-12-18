"""Oxygen, original stereo Foley for the 2,100-frame edit.

build('short'|'long') returns a dry effects bus and the actual cue sheet.
The same semantic hits land on both edits. Short has quicker camera passes
and extra small performance details. No external recordings or music.
"""

from math import tau
import numpy as np
from scipy.signal import butter, sosfilt

SR, FPS, N = 48000, 30, 70 * 48000
SCENES = "hook fire engine pressure lungs blood sky water return limits ending".split()
CUTS = (0, 6, 12, 18, 25, 32, 39, 45, 51, 58, 63)


def time(d):
    return np.arange(round(d * SR)) / SR


def taper(t, a=0.002, r=0.015):
    return (
        np.sin(np.clip(t / a, 0, 1) * tau / 4) ** 2
        * np.sin(np.clip((t[-1] - t) / r, 0, 1) * tau / 4) ** 2
    )


def band(t, rng, lo, hi):
    noise = sosfilt(
        butter(2, (lo, hi), fs=SR, btype="bandpass", output="sos"),
        rng.standard_normal(len(t)),
    )
    return noise / noise.std()


def oscillator(frequency):
    return np.sin((tau / SR) * np.cumsum(frequency))


def contour(t, *values):
    return np.interp(t, np.linspace(0, t[-1], len(values)), values)


def modal(t, hz, damping, ratios=(1, 1.73, 2.38, 3.91)):
    return sum(
        np.sin(tau * hz * r * t) * np.exp(-(1 + i * 0.45) * damping * t) / (i + 1)
        for i, r in enumerate(ratios)
    )


def layer(dst, at, y):
    j = round(at * SR)
    if not 0 <= j < len(dst):
        raise ValueError("Bad offset")
    m = min(len(dst) - j, len(y))
    dst[j : j + m] += y[:m]


def contact(d, hz, rng, hardness=0.5):
    t = time(d)
    strike = band(t, rng, 900, 8000) * np.exp(-150 * t)
    shell = modal(t, hz, 4.8 / d)
    return taper(t, 0.0007, 0.014) * (shell + hardness * strike)


def wick(t, rng):
    # Small, irregularly spaced oil pops superposed on a thin hot hiss.
    y = 0.067 * band(t, rng, 1900, 7800)
    for at in rng.uniform(0.005, t[-1] - 0.015, round(t[-1] * 18)):
        crack = contact(0.024, rng.uniform(970, 3300), rng, 0.94)
        layer(y, at, rng.uniform(0.11, 0.59) * crack)
    return y * taper(t, 0.011, 0.075)


def rubber(t, rng):
    # Waistband: cloth tension release, then decaying elastic oscillation.
    fabric = band(t, rng, 720, 4600) * np.exp(-19 * t)
    elastic = oscillator(
        168 + 236 * np.exp(-38 * t) + 37 * np.sin(59 * t) * np.exp(-10 * t)
    )
    y = 0.38 * fabric + elastic * np.exp(-11 * t)
    layer(y, 0.036, contact(0.134, 216, rng))
    return y * taper(t)


def motor(t, rng):
    # The same two-revolution crank integral as the animated piston. During
    # the last 1.7 s the shaft coasts and no new ignition strokes are added.
    d = np.clip(t - 1.3, 0, 1.7)
    cycles = 2 * (np.minimum(t, 1.3) + d - d * d / 3.4 - 0.08)
    phase = tau * cycles
    air = band(t, rng, 230, 1040)
    bore = (
        0.41 * np.sin(phase * 39)
        + 0.23 * np.sin(phase * 78)
        + 0.15 * np.sin(phase * 117)
    )
    friction = 0.2 * air * (0.61 + 0.39 * np.cos(phase))
    y = (bore + friction) * (1 - d / 1.7) ** 0.76
    for c in range(6):
        j = np.searchsorted(cycles, c)
        if j >= len(t):
            break
        firing = c % 2 == 0 and t[j] < 1.3
        layer(
            y,
            t[j],
            contact(0.132, 132 if firing else 374, rng, 0.57)
            * (0.83 if firing else 0.36),
        )
    return y * taper(t, 0.009, 0.11)


def sweep(d, rng, lo, hi):
    # Continuous spectral migration with a strong 20 ms focus at the cut.
    t = time(d)
    x = t / d
    body = band(t, rng, lo * 0.55, lo * 1.42)
    air = band(t, rng, hi * 0.64, hi * 1.41)
    edge = np.exp(-(((x - 0.5) / 0.157) ** 2))
    y = 0.41 * body + edge * (
        0.65 * air + 0.22 * oscillator(contour(t, hi * 0.39, lo, lo * 0.67))
    )
    return y * np.sin(np.pi * x) ** 2.1


def rustle(t, rng):
    y = band(t, rng, 780, 2600) + 0.39 * band(t, rng, 3000, 9200)
    return y * (0.25 + 0.58 * np.sin(31 * t) ** 4) * taper(t, 0.027, 0.093)


def breath(t, rng, inhale):
    u = t / t[-1]
    x = u if inhale else 1 - u
    throat = band(t, rng, 212, 690)
    lip = band(t, rng, 970, 1690)
    wind = band(t, rng, 2250, 5270)
    tone = throat * (1 - 0.65 * x) + lip * (0.14 + 0.72 * x) + 0.24 * wind * x
    wave = 0.9 + 0.08 * np.sin(15 * t) + 0.025 * np.sin(87 * t)
    profile = contour(
        t,
        *(
            (0.10, 0.71, 1, 0.65, 0.83, 0.21, 0)
            if inhale
            else (0.26, 1, 0.63, 0.34, 0.12, 0)
        )
    )
    return tone * profile * wave * taper(t, 0.052, 0.21)


def vessel(rng):
    y = np.zeros(round(1.83 * SR))
    t = time(0.221)
    for n, at in enumerate((0, 0.176, 0.822, 0.996, 1.612)):
        lo = 83 if not n % 2 else 121
        body = oscillator(lo + 52 * np.exp(-38 * t)) + 0.28 * oscillator(
            2 * lo + 79 * np.exp(-38 * t)
        )
        thump = (
            (body + 0.21 * band(t, rng, 56, 290))
            * taper(t, 0.016, 0.115)
            * np.exp(-13 * t)
        )
        layer(y, at, thump * (1, 0.67, 0.91, 0.58, 0.71)[n])
    return y


def liquid(t, rng):
    y = band(t, rng, 310, 1970) * np.exp(-10 * t) * 0.11
    for offset in np.sort(rng.uniform(0.019, t[-1] * 0.76, 28)):
        x = time(rng.uniform(0.038, 0.098))
        f = rng.uniform(364, 2090)
        bubble = (
            oscillator(f * (1 + 4.9 * x)) * np.exp(-42 * x) * taper(x, 0.002, 0.019)
        )
        layer(y, offset, bubble * rng.uniform(0.16, 0.59) * np.exp(-3 * offset))
    return y * taper(t)


def build(fmt):
    if fmt not in ("short", "long"):
        raise ValueError("Expected short or long")
    brisk = fmt == "short"
    rng = np.random.default_rng(1313)
    out = np.zeros((N, 2), np.float32)
    cues = []

    def add(name, at, y, peak, why, pan=0.0, priority=2, lead=0.0, width=0.17):
        # Constant-power pan and short, opposite-polarity room reflections.
        # Mid stays intact when folded to mono. Keep sub energy centered.
        start = round((at - lead) * SR)
        end = start + len(y)
        if start < 0 or end > N or any(e["asset_id"] == name for e in cues):
            raise ValueError(name)
        t = np.arange(len(y)) / SR
        mid = y * taper(t, 0.00075, 0.008)
        hi = sosfilt(butter(2, 640, btype="highpass", fs=SR, output="sos"), mid)
        side = np.zeros_like(mid)
        for offset, g in ((0.0064, 0.87), (0.0108, -0.61), (0.0193, 0.35)):
            layer(side, offset, g * hi)
        side *= width * taper(t, 0.001, 0.023)
        angle = (np.asarray(pan) + 1) * tau / 8
        stereo = np.column_stack(
            (mid * np.cos(angle) + side, mid * np.sin(angle) - side)
        )
        level = peak * (1 if brisk or priority == 1 else 0.78)
        stereo *= level / np.abs(stereo).max()
        out[start:end] += stereo
        power = np.sum(stereo**2, axis=1)
        if lead:
            measured = int(np.argmax(np.convolve(power, np.ones(576), "same")))
        else:
            measured = int(np.flatnonzero(power > 0.0004 * power.max())[0])
        frame = round(at * FPS)
        actual = round((start + measured) * FPS / SR)
        if abs(actual - frame) > 2:
            raise ValueError((name, frame, actual))
        cues.append(
            dict(
                asset_id=name,
                bus="SFX",
                scene=SCENES[np.searchsorted(CUTS, at, "right") - 1],
                at=round(at, 6),
                timestamp=round(start / SR, 6),
                duration=round(len(y) / SR, 6),
                frame=frame,
                measured_frame=actual,
                sync="peak" if lead else "onset",
                gain_db=round(float(20 * np.log10(level)), 2),
                fade_in=0.00075,
                fade_out=0.008,
                priority=priority,
                license="original",
                semantic_reason=why,
            )
        )

    def passby(name, at, d, p, lo, hi, level, why):
        d = round(d * (0.84 if brisk else 1), 4)
        x = time(d)
        add(
            name,
            at,
            sweep(d, rng, lo, hi),
            level,
            why,
            pan=p * np.tanh((x / d - 0.5) * 5),
            lead=d / 2,
            width=0.22,
        )

    # A quiet candle and three small stars, with a clean space before the loss.
    add("hot_wick", 0.02, wick(time(0.91), rng), 0.27, "Bấc nến đang cháy.")
    t = time(0.127)
    add(
        "question",
        0.4,
        oscillator(contour(t, 435, 735, 519)) * np.exp(-27 * t),
        0.39,
        "Dấu hỏi về năm giây.",
    )
    passby("wish_push", 1.6, 0.205, 0.39, 386, 2430, 0.41, "Máy tiến gần khi nhắm mắt.")
    y = time(0.935) * 0
    for i, hz in enumerate((1386, 1849, 2076)):
        x = time(0.57)
        layer(
            y, 0.17 * i, modal(x, hz, 8, (1, 2.02, 2.87)) * taper(x) * (0.86 - i * 0.16)
        )
    add(
        "wish_stars",
        1.82,
        y,
        0.195,
        "Ba đốm sao lần lượt lướt qua mắt.",
        np.linspace(-0.46, 0.46, len(y)),
    )
    passby("cake_pull", 3.7, 0.238, -0.58, 250, 1570, 0.34, "Lùi ra toàn cảnh bánh.")
    t = time(0.413)
    y = (band(t, rng, 361, 1007) + 0.49 * band(t, rng, 2210, 5210)) * np.exp(
        -(((t - 0.338) / 0.095) ** 2)
    )
    add(
        "vacuum", 6, y, 0.49, "Hút mất lớp không khí quanh nến.", lead=0.338, width=0.32
    )
    t = time(1.25)
    add(
        "flame_starved", 7.3, wick(t, rng) * (1 - t / 1.25) ** 1.6, 0.24, "Lửa yếu dần."
    )
    t = time(0.427)
    hiss = band(t, rng, 1870, 5780) * np.exp(-10 * t) * 0.34
    add(
        "cold_smoke",
        8.6,
        hiss + oscillator(154 + 179 * np.exp(-51 * t)) * np.exp(-31 * t),
        0.55,
        "Lửa tắt, chỉ còn khói bấc. Không có tiếng thổi.",
        priority=1,
    )
    add(
        "shock_snap",
        10.1,
        rubber(time(0.248), rng),
        0.59,
        "Giật nảy, cạp quần bật.",
        -0.12,
        1,
    )
    add(
        "heel_landing",
        10.65,
        contact(0.189, 124, rng, 0.32),
        0.43,
        "Chạm đất sau cú nhảy.",
    )

    # Mechanical material and instrument dials. Reserve space after 79%.
    add(
        "cylinder_drop",
        12,
        contact(0.24, 106, rng, 0.42),
        0.53,
        "Hạ máy vào buồng đốt.",
    )
    add(
        "motor",
        12,
        motor(time(2.984), rng),
        0.48,
        "Hai vòng mỗi giây rồi trôi theo quán tính.",
        0.08,
        1,
    )
    x = time(0.28)
    add(
        "misfire",
        13.3,
        (band(x, rng, 182, 477) + 0.31 * band(x, rng, 1200, 3030)) * np.exp(-14 * x),
        0.41,
        "Mất nhịp nổ trong xi-lanh.",
        priority=1,
    )
    passby("fuel_whip", 15, 0.215, 0.88, 316, 3200, 0.53, "Lia phải sang kim xăng.")
    add(
        "dial_match",
        18,
        contact(0.142, 675, rng, 0.32),
        0.31,
        "Hai mặt đồng hồ nối nhau.",
    )
    t = time(0.937)
    y = 0.14 * band(t, rng, 350, 787) * taper(t, 0.037, 0.13)
    for a in (0, 0.209, 0.327, 0.431, 0.532, 0.636, 0.766, 0.895):
        layer(y, a, 0.68 * contact(0.037, 846 - 279 * a, rng))
    add(
        "needle",
        19.1,
        y,
        0.355,
        "Kim trượt qua các vạch chia.",
        np.linspace(0.23, -0.16, len(t)),
    )
    add(
        "stop_79",
        602 / 30,
        contact(0.176, 473, rng, 0.17),
        0.43,
        "Kim chạm mốc 79%.",
        priority=1,
    )
    t = time(0.819)
    pressure = 0.32 * oscillator(contour(t, 887, 824, 822, 821)) * taper(t, 0.063, 0.54)
    pressure += oscillator(89 + 140 * np.exp(-46 * t)) * np.exp(-17 * t)
    add(
        "ear_pressure",
        22.4,
        pressure,
        0.345,
        "Đưa tay lên tai, một thoáng ù.",
        -0.21,
        1,
    )
    passby(
        "open_lungs",
        25,
        0.247,
        -0.71,
        312,
        1610,
        0.355,
        "Mở khung hình theo luồng khí.",
    )
    add(
        "inhale",
        26.1,
        breath(time(1.848), rng, True),
        0.46,
        "Hít vào, lồng ngực nâng lên.",
        priority=1,
    )
    add(
        "exhale",
        29.3,
        breath(time(1.182), rng, False),
        0.33,
        "Đổi chiều không khí khi thở ra.",
    )

    # Inside the vessel, then the wide field and water.
    passby("dive", 32, 0.245, 0.34, 139, 869, 0.473, "Lặn vào dòng máu.")
    add("blood", 33, vessel(rng), 0.558, "Nhịp kép trong lòng mạch.", priority=1)
    x = time(0.385)
    y = rustle(x, rng) + 0.73 * band(x, rng, 170, 561) * np.sin(np.pi * x / x[-1]) ** 2
    add(
        "book_down",
        35.8,
        y,
        0.32,
        "Hạ sách, dõi theo một hồng cầu.",
        np.linspace(-0.5, 0.39, len(x)),
    )
    passby("sky_open", 39, 0.247, -0.54, 436, 4110, 0.53, "Từ mạch máu ra bầu trời.")
    if brisk:
        t = time(0.216)
        add(
            "sun_ray",
            40,
            oscillator(contour(t, 794, 1259, 1700)) * taper(t, 0.047, 0.158),
            0.168,
            "Tia sáng đầu tiên.",
        )
    t = time(0.736)
    y = np.zeros_like(t)
    for i in range(7):
        x = time(0.153)
        layer(y, 0.083 * i, modal(x, 961 + 263 * i, 28) * taper(x))
    add(
        "scatter",
        41.2,
        y,
        0.214,
        "Tia sáng tách ra theo nhiều hướng.",
        np.sin(15 * t) * 0.58,
    )
    add(
        "splash",
        45,
        liquid(time(0.625), rng),
        0.48,
        "Lia xuống mặt nước trong ly.",
        0.11,
        1,
        width=0.34,
    )
    x = time(0.804)
    glass = modal(x, 1235, 6.52, (1, 2.37, 3.66, 5.3))
    add(
        "lens",
        46.1,
        glass + 0.38 * liquid(x, rng),
        0.31,
        "Đưa kính đến sát mặt ly.",
        0.21,
    )
    for i, hz in enumerate((512, 734)):
        t = time(0.094)
        add(
            "bond_" + str(i + 1),
            48.3 + i * 0.124,
            oscillator(hz * (1 + 3 * t)) * np.exp(-34 * t),
            0.287,
            "Nhấn hai liên kết trong phân tử nước.",
            (-1) ** i * 0.28,
        )
    passby(
        "globe_roll",
        51,
        0.243,
        0.65,
        279,
        1960,
        0.41,
        "Nối khối cầu phân tử sang địa cầu.",
    )
    x = time(0.92)
    add(
        "atmosphere",
        52.1,
        breath(x, rng, False) + 0.28 * band(x, rng, 1570, 4320) * taper(x, 0.06, 0.69),
        0.37,
        "Không khí tràn trở lại.",
        priority=1,
        width=0.38,
    )

    # Bulb gag, hard stop and deliberate pause on the cold wick.
    passby(
        "idea_turn",
        54.7,
        0.167,
        -0.38,
        423,
        2241,
        0.34,
        "Quay sang người dẫn đang nhớ ra điều gì.",
    )
    t = time(0.379)
    add("lamp_on", 55.16, modal(t, 1046, 10.1), 0.234, "Bóng đèn vừa lóe sáng.", 0.24)
    if brisk:
        x = time(0.105)
        add(
            "lamp_flicker",
            55.73,
            band(x, rng, 1150, 7600) * (0.54 + 0.46 * np.sin(219 * x)) ** 4,
            0.3,
            "Bóng đèn chập chờn rồi tối.",
            0.24,
        )
    t = time(0.693)
    relight = modal(t, 1318, 6.42) * taper(t, 0.032, 0.31)
    layer(relight, 0, contact(0.071, 830, rng, 0.68) * 1.38)
    add("tap_bulb", 56.37, relight, 0.47, "Gõ vào bóng đèn, đèn sáng lại.", 0.23, 1)
    add(
        "black_wick",
        58,
        contact(0.119, 151, rng, 0.09),
        0.33,
        "Ngắt gọn ở bấc nến đen.",
    )
    if brisk:
        add(
            "deadpan",
            60.4,
            contact(0.099, 603, rng, 0.29),
            0.199,
            "Giọt mồ hôi khi nhìn bấc nguội.",
            -0.32,
        )
    t = time(0.317)
    add(
        "match_stick",
        63,
        rustle(t, rng) + 0.38 * wick(t, rng),
        0.32,
        "Đưa que diêm lại gần.",
        0.29,
    )
    x = time(0.665)
    y = band(x, rng, 330, 1280) * taper(x, 0.056, 0.51) + 0.94 * wick(x, rng)
    add("ignite", 64.2, y, 0.51, "Lửa bén từ diêm sang bấc.", priority=1)
    add("lit_again", 65.1, wick(time(0.721), rng), 0.283, "Ngọn lửa đứng trở lại.")
    t = time(0.498)
    air = band(t, rng, 257, 974) + 0.7 * band(t, rng, 1400, 3220)
    add(
        "birthday_blow",
        67.4,
        air * taper(t, 0.036, 0.395),
        0.644,
        "Lần này có tiếng thổi nến thật.",
        np.linspace(-0.46, 0.36, len(t)),
        1,
    )
    for k, hz in enumerate((634, 417)):
        x = time(0.137)
        add(
            "count_" + str(2 - k),
            2038 / 30 + k * 0.73,
            oscillator(hz * (1 + 0.62 * np.exp(-31 * x))) * np.exp(-25 * x),
            0.385,
            "Đếm hai rồi gập ngón tay còn một.",
            0.16,
        )
    add(
        "catch_waistband",
        69.37,
        rubber(time(0.298), rng),
        0.565,
        "Chụp lại cạp quần đúng lúc liếc mắt.",
        -0.09,
        1,
    )

    # Preserve transient shape. Cue gains refer to peaks before common bus trim.

    out *= 0.70 / np.max(np.abs(out))
    cues.sort(key=lambda c: c["timestamp"])
    return out, cues
