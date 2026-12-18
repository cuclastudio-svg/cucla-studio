"""Rebuild the draft plan without voice, render or publication."""
import json
from pathlib import Path
from longform.plan import PROFILE, validate, timestamps
from .physics import rows

chapters = [
    (60,"Còn 48 giờ","Hai tiếng bíp và chiếc xe của chú Tư.","Vì sao tín hiệu về sớm lại đáng sợ?","Hai thế giới tiến lại gần nhau.","Núm đài chuyển sang đồng hồ. Ba nhóm khách mời. Nối vòng phép với bánh xe."),
    (85,"Trước đó 34 giờ","Bác thợ điện kể về căn nhà bên kia.","Tại sao cả hai cùng thấy mình đứng yên?","Hai bên rơi về khối tâm.","Mép chảo thu nối với đường viền Trái Đất."),
    (95,"Còn 48 giờ đến 36 giờ","Các đài đối chiếu phép đo và tin địa phương.","Nước lên bao nhiêu?","Tác động gây triều khác độ cao nước.","Dạng sóng chuyển thành cột đo nước."),
    (90,"Còn 24 giờ đến 14 giờ 45 phút","Gia đình hỏi về SpaceX, đồng hồ chạy nhanh hơn dự tính.","Nửa đường sau mất bao lâu?","Khoảng 14 giờ 45 phút.","Bánh xe chuyển sang đĩa hành tinh."),
    (80,"Còn 12 giờ đến 6 giờ","Trẻ em ở trường hỏi về Mặt Trăng.","Vì sao Mặt Trăng còn trên quỹ đạo?","Vận tốc ngang thay đổi đường đi.","Quả bóng nối sang quỹ đạo, nét phấn thành dạng sóng."),
    (100,"Còn 4 giờ 32 phút đến 10 phút","Tách mô hình toán khỏi môi trường thực.","Chạm nhau rồi sẽ ra sao?","Không xác định được kết cục chỉ từ hai khối cầu.","Đá vụn chuyển thành đĩa vật chất. Dùng tiếng rè vào trước cảnh."),
    (60,"Bản ghi lúc còn 6 giờ","Trở lại buổi liên lạc ở lớp học.","Câu cuối là gì?","Cục Lạ chỉ muốn bác giữ máy.","Gắn nhãn bản ghi hồi tưởng. Khép bằng tiếng phòng thu.")
]

def build():
    plan = dict(format="longform", slug="incursion", canvas=PROFILE["canvas"],
                legacy_story_contract=True,
                title="Còn 48 giờ trước khi hai Trái Đất va chạm",
                voice="Elio", approval="draft", publish_targets=["yt"], tiktok_upload=False,
                facebook=dict(mode="text_post_then_first_comment", upload_video=False,
                              approval="draft", body="Cả hai bên đều nhìn lên trời và thấy một Trái Đất khác. Bên nào đang lao về phía bên nào?"),
                duration_seconds=sum(c[0] for c in chapters), chapters=[])
    for i,(s,title,goal,q,payoff,art) in enumerate(chapters,1):
        plan["chapters"].append(dict(id=f"c{i:02d}",seconds=s,title=title,story_goal=goal,
                                     question=q,payoff=payoff,visual_direction=art))
    validate(plan)
    return plan

if __name__ == "__main__":
    p = build()
    out = Path(__file__).parent
    (out/"plan.json").write_text(json.dumps(p, ensure_ascii=False, indent=2)+"\n")
    print(timestamps(p["chapters"]))
    print(list(rows()))
