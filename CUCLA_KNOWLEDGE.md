# ⚠ VISUAL V2.2 — cập nhật 16/12/2026
**Nguồn mỹ thuật duy nhất:** [visual_v22/README.md](visual_v22/README.md) + `visual_v22/manifest.json`. Clip ngắn dựng bằng `visual_v22/engine.py` qua `"visual_setup": "cucla_v22"`, `"set": "v22_sets"`; quy trình sản xuất (Preflight → giọng → căn lời → dựng → QC → Telegram) giữ nguyên. Cấm dùng rig/cảnh cũ làm fallback; chỉ dẫn hình/atlas/V41/kit25 bên dưới chỉ là lịch sử. Sản xuất chỉ chạy khi `shorts_production_enabled: true` (chủ kênh duyệt); Preflight không cần cổng này. Phim dài 16:9 vẫn HOLD. Mốc phục hồi: file sao lưu lịch sử cũ do chủ kênh giữ (`cucla-studio-lich-su-day-du.bundle`, 18/12/2026; kho đã làm mới lịch sử và chuyển công khai). Không đổi tập đã duyệt.

# Cục Lạ — production rules V1
Luồng làm tập: xem [START_HERE.md](START_HERE.md).
Vietnamese science entertainment, macro What If topics. Research and verify claims; distinguish hypotheses from facts. No finance brand crossover.
## Character
The approved Cục Lạ mascot is the anchor of every episode. Shorts keep Cục Lạ visible and expressive in every scene. Longform follows [characters/CHARACTER_BIBLE.md](characters/CHARACTER_BIBLE.md): direct adventures keep Cục Lạ primary; investigation reconstructions and narrated lives may give complete reconstruction scenes to an episode-specific guest lead while Cục Lạ owns the opening, causal bridges and ending. Do not force the whole recurring cast into every topic. New longform plans require a validated `cast_plan`.

Cục Lạ: black shaggy round head, one amber eye, brass goggles on head, liquid silver lower body, red curved tail. Use the current V8.1/V41 full-body rig: silver arms/body, yellow trousers, articulated feet/shoes, red ribbon tail. Preserve approved proportions; hands normally hold the waistband except approved free-hand poses. No astronaut suit or replacement mascot. Use approved layered 2D assets; no generated scene images or 3D. Preserve identity. Missing assets block release.

Every recurring character has a locked silhouette, palette, desire, strength, blind spot and pressure response in the Character Bible. A selected character must have a dramatic action, conflict or emotional function, not merely read knowledge. Bíp is nonverbal and senses only physical vibration; Bíp cannot predict, read minds or solve the climax.

Every Cục Lạ scene declares emotion, action, position and scale. Emotions: curious, surprised, focused, thinking, worried, happy, excited, satisfied. Actions: tilt, recoil, point (only if approved rig supports it), look_up, tremble, bounce, float, nod. Keep the character visible without obscuring evidence or captions.
## Brand
Palette: #FFC700 #FFF5E5 #0B1220 #2D3A7A #4CC9FF #FF4D4D. Maison Neue Extended Black/Bold for display and Inter Bold/Medium for subtitles; use hash-verified type38.zip via setup_fonts.py. No font substitution. 
## Pipeline
Research -> script -> storyboard -> voice -> alignment -> 2D render -> QC. Cache successful stages; resume failures. No paid services without approval. Shorts 1080x1920, long 1920x1080, proposed 30fps. No invented facts. No publishing before QC.
## Voice
Elio, gemini-3.8-flash-tts, v1beta, temperature 1. Southern Vietnamese, curious playful warm. Check current free quota before synthesis. Do not enable billing. Timestamp alignment separate.

## Quy tắc giọng bắt buộc

Đọc [VOICE_POLICY.md](VOICE_POLICY.md) trước mọi thao tác TTS. Một lần tạo giọng, nhiều lần sử dụng. Dùng kho voice-bank và chỉ dẫn trong approved-voice. Chỉ dùng Elio. produce.py chỉ lấy giọng ở bước voice trước khi dựng; cache HIT không gọi Gemini; không gọi từ module bối cảnh. Không tự bật thanh toán.


## Các tập tiếp theo

Áp dụng [kiểm tra tiếp xúc và địa hình](design/MOTION_CONTACT.md) trước khi duyệt hình. Sau export, xem [quy trình phân phối](distribution/README.md). Lỗi chuyển duyệt và đăng chỉ xử lý ở bước bị lỗi.

## Storytelling — hook tình huống (bắt buộc)
Mọi kịch bản mới: mở lời bằng một tình huống cụ thể đang xảy ra (hành động, biến cố, phát hiện hoặc hậu quả bất ngờ), không mở bằng câu hỏi What If, đọc tiêu đề hay lời giới thiệu chủ đề. Tiêu đề/câu hỏi What If chỉ dùng để đặt tên, thumbnail và định hướng biên tập. Tình huống có thể trông chưa liên quan ở vài giây đầu nhưng phải có cầu nối nhân quả rõ ràng khi hé lộ chủ đề; tạo bất ngờ từ câu chuyện chứ không gài chi tiết vô cớ. Hook ≤5 giây, ưu tiên câu ngắn, tự nhiên, có thể diễn bằng hình. Kiểm từng hành động: nhân vật đang ở đâu, vì sao hành động, hậu quả nào dẫn đến cảnh kế; thống nhất đối tượng và thuật ngữ (ngón chân, bàn chân, cổ chân không dùng thay nhau tùy tiện). Không đánh đổi logic vật lý/sinh lý lấy cú twist. Đọc thành tiếng và so storyboard trước khi gửi duyệt; không sửa các tập cũ đã duyệt.

## Học từ phản hồi — kiểm định hành động trong không gian và thời điểm hé lộ (bắt buộc)
Áp dụng mọi tập mới, không chỉ tình huống đã bị góp ý. Hai tiêu chí độc lập với kiểm thử kỹ thuật và tên asset:
1. **Action–environment grounding (logic không gian–hành động):** trước khi chọn/vẽ set, mô tả điểm xuất phát, đích đến, đường đi, độ cao, bề mặt tiếp xúc và trạng thái trước–trong–sau cho hành động. Giám đốc khung cảnh và giám đốc diễn xuất thống nhất cùng hệ tọa độ và địa hình. Nếu lời kể xuống cầu thang thì phải thấy nhân vật bắt đầu trên bậc cao, di chuyển qua bậc hoặc chuỗi shot nối được, kết thúc ở bậc thấp/chiếu nghỉ. Không diễn ngã trên sàn bên cạnh cầu thang rồi gọi là xuống cầu thang. Tương tự bơi phải có tiếp xúc nước, leo phải có điểm bám và thay đổi độ cao, đi qua cửa phải qua ngưỡng cửa. Không coi việc scene ID đúng, mascot luôn hiện diện, pose hợp lệ hoặc camera chuyển động là bằng chứng hành động đúng. Kiểm đầu/giữa/cuối và mốc tiếp xúc quan trọng; xem đoạn chuyển động liên tục để kiểm đường đi, tiếp đất, vật cản và quan hệ không gian. Nếu chưa có rig/asset phù hợp, bổ sung tài nguyên dùng chung hoặc thiết kế chuỗi shot có logic, không đổi lời đã duyệt để né lỗi.
2. **Reveal timing (bảo toàn bất ngờ):** lập bảng cue tiết lộ cho mỗi cú lật, phát hiện, đáp án, câu hài (từ/cụm tiết lộ, mốc âm thanh thật, các lớp chữ/hình bị ảnh hưởng). Tiêu đề trong video (copy), phụ đề đốt vào hình (caption/subtitles), SRT, đạo cụ chứa chữ, biểu cảm, hiệu ứng âm thanh và hình ảnh tiết lộ phải theo thứ tự lời kể; tuyệt đối không cho người xem biết đáp án/câu chốt trước lúc Elio bắt đầu nói cụm tiết lộ. Dùng chữ dẫn trung tính, tách cụm chốt thành cue riêng, không gộp phụ đề kéo cú chốt về sớm; nếu độ dài cue xung đột với mốc nói thì điều chỉnh cue/tách shot chứ không đưa cú chốt lên trước. Căn theo WAV thực tế, không chỉ thời lượng dự kiến hoặc đầu beat. Kiểm ít nhất frame ngay trước và tại/sau mốc hé lộ, đối chiếu cả hai vùng chữ (headline trên, subtitle dưới) và nghe đoạn hoàn chỉnh. Không nhầm cover ngoài video với headline trong video.
3. **Vòng học có bằng chứng:** phản hồi → khái quát thành nguyên tắc → nêu lỗi mẫu và phản ví dụ ở bối cảnh khác → áp dụng storyboard/asset/animation/cue → kiểm đầu ra thực tế → lưu phiên bản, run, phát hiện và trạng thái. L019/L020 là tiêu chuẩn ngang mọi series, không phải lệnh sửa lại tập cũ. Khi tiếp quản phải dùng cả hai nếu có hành động theo địa hình hoặc tình tiết hé lộ; không giới hạn vào hai bài học tối thiểu khác. Đánh dấu HOLD nếu không đủ bằng chứng kiểm; không báo đã huấn luyện trọng số AI hoặc đã đạt thẩm mỹ chỉ vì commit quy tắc.

