# Cục Lạ — production rules V1
Luồng làm tập: xem [START_HERE.md](START_HERE.md).
Vietnamese science entertainment, macro What If topics. Research and verify claims; distinguish hypotheses from facts. No finance brand crossover.
## Character
Every scene in Shorts AND long videos MUST contain the approved Cục Lạ mascot, visible and expressive, not merely intro/outro. Black shaggy round head, one amber eye, brass goggles on head, liquid silver lower body, red curved tail. Use the current V8.1/V41 full-body rig: silver arms/body, yellow trousers, articulated feet/shoes, red ribbon tail. Preserve approved proportions; hands normally hold the waistband except approved free-hand poses. No astronaut suit or replacement mascot. Use approved layered 2D assets; no generated scene images or 3D. Preserve identity. Use reusable layered 2D assets. Missing assets block release.
Every scene declares emotion, action, position and scale. Emotions: curious, surprised, focused, thinking, worried, happy, excited, satisfied. Actions: tilt, recoil, point (only if approved rig supports it), look_up, tremble, bounce, float, nod. Keep mascot visible without obscuring evidence or captions.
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
