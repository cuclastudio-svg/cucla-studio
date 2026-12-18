"""Bảng màu chung Cục Lạ (khóa 14/12/2026 theo chủ kênh: lấy từ clip dài longform/fullframe.py).

Dùng cho MỌI bộ cảnh mới, clip ngắn lẫn dài. Không viết mã màu hex trực tiếp trong set mới:
gọi palette.<TÊN> hoặc palette.haze(màu, độ xa). test_palette.py chặn mã màu ngoài bảng
ở các module trong ADOPTED.

Nguyên tắc tạo cảm giác 3D bằng 2D: vật càng xa càng nhạt và ngả về màu sương (haze);
mỗi khối có 3 sắc (sáng – giữa – tối) với nguồn sáng trên-trái; mặt cắt/đáy tối hơn mặt trên;
chỗ tiếp xúc có bóng mềm (AO).
"""

# Nguồn: clip dài Incursion, nâng tươi (bão hòa ×1,22, sáng hơn) theo chủ kênh 14/12/2026.
# Gốc (longform/incursion/harbor.py, clock.py, sets48.py) — hoàng hôn ấm, bão hòa vừa.
# --- bầu trời
SKY_TOP, SKY_MID, SKY_LOW, SKY_HORIZON = "1B8CC8", "7DCBDB", "FFE6B6", "FFC590"
SUN_CORE, SUN_GLOW = "FFF2C3", "FFE4AC"
CLOUD, CLOUD_SHADE = "FFF3DB", "F3DEA9"
NIGHT_TOP, NIGHT_MID, NIGHT_LOW, STAR, NIGHT_GLOW = "030D20", "102F53", "09132B", "BAE7FC", "397DA8"

# --- địa hình xa → gần (núi xa xanh xám ngọc, lá xanh rêu đậm)
RIDGE_FAR, RIDGE_MID, RIDGE_NEAR = "ABC2C0", "82A9AB", "57939F"
PINE, FERN, TRUNK = "228A93", "3EA791", "557988"
LEAF_LIT, LEAF_MID, LEAF_DARK = "6FAB8A", "3EA791", "127B96"
MEADOW_FAR, MEADOW, MEADOW_NEAR = "D2CDAD", "AFC2AB", "75A6A7"
TEXTURE = "618E8A"
HAZE = "FFE6B6"     # sương ấm của chân trời hoàng hôn

# --- nước
RIVER, RIVER_DEEP, RIVER_LIT, FOAM = "4BAFC2", "1F77A5", "B1E7E5", "CFF3E8"
MURKY, MURKY_DEEP = "3995AE", "146298"          # sông nhiệt đới đục (Amazon)
SILT, SILT_DEEP = "BE7F69", "90413A"            # sông bùn (châu Phi)

# --- đất, đá, gỗ (gỗ hiên nâu cam)
SOIL_TOP, SOIL, SOIL_FACE, SOIL_DARK = "F9D396", "DD855A", "C14A33", "552F2D"
SAND_TOP, SAND, SAND_FACE = "FFE6AC", "FFC37A", "E69643"
STONE_LIT, STONE, STONE_DARK = "D2CDAD", "82A9AB", "498188"
WOOD_LIT, WOOD, WOOD_DARK, WOOD_EDGE = "F7B87A", "DD855A", "BF785F", "714A3D"
CANVAS_LIT, CANVAS, CANVAS_DARK = "41839A", "286385", "2C657A"
PAPER, PAPER_GRID = "FFF1D3", "E2F7F7"
GLASS, GLASS_EDGE = "E2F7F7", "91D3DD"

# --- mực, chữ, nhấn
INK = "10213A"
WHITE, IVORY = "FFFFFF", "FFF1D3"
YELLOW, GOLD, CYAN, RED, BLUE_LABEL = "FFC700", "FFCE48", "80E8FC", "E2553D", "23465A"
CORAL, CORAL_DARK = "FD796D", "D24D59"
SPARK, SPARK_HOT, SPARK_CORE = "FFE58A", "FFF2C1", "FFFFFF"
AMBER, AMBER_DARK = "FDB05A", "E69C24"

# --- sinh vật (màu nhận dạng loài, không đổi theo cảnh)
EEL_BACK, EEL_BELLY, EEL_FIN, EEL_FIN_RAY, EEL_LINE, EEL_DOT = "5C5A3E", "E39A3C", "D8B46A", "9C7A3E", "8D8A62", "E7D9A4"
CAT_BODY, CAT_BELLY, CAT_FIN, CAT_TAIL, CAT_SPOT, CAT_BARBEL = "9A8A70", "D9CFB6", "7A6A54", "6E5E4A", "4A3D2E", "3E3428"
PALEO_SHELL, PALEO_RIM, PALEO_JOINT, PALEO_FLECK = "77765A", "A49A75", "524B3D", "B9AC88"
GUEST_BLUE, PORTAL_PINK = "2699D3", "E98DAA"
EYE_WHITE = "F6F2E0"
MUSCLE, MUSCLE_LINE = "E79A9A", "B86464"
SMALL_FISH, SMALL_FISH_DIM, SMALL_FISH_NIGHT = "9FC3C9", "B6C9CE", "6E8C96"
PHONE, PHONE_OFF, PHONE_ON = "26303A", "1A2430", "BFF4FF"
WIRE_RED, WIRE_BLACK, ROPE = "C8434A", "2A2A2A", "8C6A44"

ADOPTED = ("palette", "kit25", "props25", "volt_sets", "fossil_sets", "thermogenic_sets", "friction_sets", "nitinol_sets", "naica_sets", "hilbert_sets", "automation_sets")


def _rgb(h):
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def mix(a, b, k):
    """Trộn hai màu hex, k=0 → a, k=1 → b."""
    k = max(0.0, min(1.0, k))
    return "".join(f"{round(x + (y - x) * k):02X}" for x, y in zip(_rgb(a), _rgb(b)))


def haze(col, depth, target=HAZE):
    """Phối cảnh không khí: depth 0 (gần) → 1 (rất xa)."""
    return mix(col, target, 0.72 * depth)


def shade(col, k):
    """k>0 sáng lên (về IVORY), k<0 tối đi (về INK)."""
    return mix(col, IVORY if k > 0 else INK, abs(k))


def night(col, k=0.6):
    return mix(col, NIGHT_MID, k)


def all_colors():
    return {v for k, v in globals().items() if k.isupper() and isinstance(v, str) and len(v) == 6}
