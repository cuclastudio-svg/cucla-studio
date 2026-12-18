"""Birthday blackout narrative, with five-second incident shown in slow motion.
Timing is editorial only until real Elio audio alignment is available.
"""
STORY=[
('hook',6,'ĐỪNG VỘI THỔI NẾN','Bạn đang nhắm mắt ước trong tiệc sinh nhật. Nhưng chưa kịp thổi, ngọn nến đã tự tắt.','TRƯỚC BIẾN CỐ','CHƯA KỊP THỔI…'),
('fire',6,'NẾN TỰ TẮT','Không phải do gió. Trong đúng năm giây, hãy tưởng tượng toàn bộ oxy phân tử trong không khí biến mất.','GIÂY 0','PHỤT!'),
('engine',6,'TIẾNG XE LỊM DẦN','Bạn nghe tiếng động cơ ngoài đường lịm dần. Chiếc xe đang chạy mất lực kéo, vì xăng không còn oxy để cháy.','GIÂY 1','ĐỘNG CƠ MẤT LỰC'),
('pressure',7,'TAI BỖNG Ù?','Rồi đến lượt chính bạn. Tai có thể ù hoặc đau nhói. Gần một phần năm lượng khí vừa biến mất; áp suất ban đầu cũng giảm theo.','GIÂY 1–2','ÁP SUẤT GIẢM ≈ 21%'),
('lungs',7,'HÍT THẬT SÂU…','Bạn hoảng hốt hít một hơi thật sâu. Nhưng lần đầu tiên, việc hít thở không đem thêm oxy vào phổi.','GIÂY 2','KHÔNG THÊM OXY'),
('blood',7,'KHOAN, VẪN CÒN!','Khoan đã. Tại sao bạn vẫn tỉnh? Vì oxy sẵn có trong máu chưa biến mất. Cơ thể còn chút thời gian nhờ lượng dự trữ ấy.','GIÂY 3','OXY DỰ TRỮ'),
('sky',6,'BẦU TRỜI VẪN XANH?','Bạn ngước nhìn qua cửa sổ. Trời không tối sầm như tưởng tượng. Nitơ vẫn còn và tiếp tục tán xạ ánh sáng.','GIÂY 3–4','KHÔNG TỐI SẦM'),
('water',6,'LY NƯỚC VẪN ĐÓ','Cả ly nước trên bàn cũng còn nguyên. Vì oxy liên kết trong nước không phải oxy tự do mà ta vừa xóa khỏi khí quyển.','GIÂY 4','NƯỚC VẪN CÒN'),
('return',7,'OXY QUAY LẠI','Rồi, giây thứ năm! Oxy trở lại. Bạn lại có thể hít oxy. Nhưng ngoài đường, những chiếc xe chưa chắc đã tự chạy tiếp.','GIÂY 5','O₂ TRỞ LẠI'),
('limits',5,'KHÔNG TỰ PHỤC HỒI','Bạn nhìn xuống chiếc bánh. Ngọn nến vẫn tắt. Có oxy trở lại không có nghĩa mọi thứ tự phục hồi.','SAU BIẾN CỐ','NẾN VẪN TẮT'),
('ending',7,'CHÂM LẠI NGỌN NẾN','Bạn châm lại ngọn nến. Oxy quay lại, nhưng điều quý nhất lại là cảm giác bình thường của không khí mỗi ngày.','KẾT','THEO DÕI CỤC LẠ')]

def plan(base):
    result=base(); lookup={s['id']:s for s in result['shots']}; shots=[]; t=0
    for k,d,title,line,beat,emphasis in STORY:
        s=lookup[k]; s.update(start=t,end=t+d,title=title,narration=line,story_beat=beat,emphasis=emphasis);shots.append(s);t+=d
    result['shots']=shots;result['audio']['music']=[dict(start=0,end=12,mood='curiosity',kind='music',license='original'),dict(start=12,end=51,mood='tension',kind='music',license='original'),dict(start=51,end=t,mood='resolution',kind='music',license='original')];result['timing']='editorial preview only, five-second incident shown in slow motion; not audio aligned';return result
