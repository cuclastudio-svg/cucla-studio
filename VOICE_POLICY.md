# Cục Lạ Studio · Một lần tạo giọng, nhiều lần sử dụng

## Cập nhật 13/12/2026 theo yêu cầu chủ kênh

Giọng được lấy tự động trong workflow **Cục Lạ · Sản xuất tập** (`produce.yml`, `studio/v8/tools/produce.py`): kịch bản chủ kênh đã duyệt trong chat là căn cứ, không cần bước duyệt giọng hay approval.sha256 làm tay. produce.py tự tạo gói `approved-voice/<slug>` từ lời đọc, tìm WAV trong voice-bank theo khóa nội dung; chỉ khi thiếu mới gọi API một lần với GEMINI_API_KEY. Mọi giới hạn bên dưới vẫn giữ: Elio, model cố định, không bật thanh toán, hạn mức cục bộ, 429 thì HOLD, không gọi lại khi đã có WAV hợp lệ, đổi lời mới đổi khóa. Các bước thủ công phía dưới chỉ áp dụng cho tập cũ (V38).

Mọi phiên tiếp quản phải đọc quy định này trước khi dùng giọng. Tập mới lấy giọng qua produce.yml / produce.py; voice-bank.yml là đường bảo trì kho cũ, không phải bước bắt buộc. Không chạy workflow thu cũ từ commit hoặc nhánh lịch sử. Không bật thanh toán, không đổi model hoặc giọng, không thử nhiều nhà cung cấp. Giữ Elio, gemini-3.8-flash-tts, temperature 1, giọng miền Nam. Cục như cục đá, Lạ như kỳ lạ, kết thúc ở nguyên âm a. Nghe lại tên trong bản phối trước khi xuất bản.

## Chu trình cũ V38 (tham khảo; tập mới không duyệt giọng tay)

1. Duyệt lời đọc trong approved-voice/<video>/transcript.txt và chỉ dẫn riêng trong style.txt. Tạo approval.sha256 bằng identity(read_profile(folder)) từ engine.voice_store sau khi đối chiếu bản đã duyệt. Không đưa ghi chú diễn xuất vào lời đọc.
2. Chạy Elio · Kho giọng với mã video. Mặc định chỉ tìm WAV. Nếu thiếu, chỉ bật free trong một lượt mới sau khi xác nhận dự án và hạn mức miễn phí. Một yêu cầu cho toàn bộ lời. Với sửa cục bộ, tạo gói duyệt riêng cho đúng câu thay đổi, đo khoảng lặng, dùng tools/voice38.py để ghép câu trong bản sao. Không để bản ghép ghi đè bản gốc hay tự duyệt phát âm. Giữ nguyên chỉ dẫn và nghe lại chỗ nối.
3. Nhánh voice-bank lưu takes/<key> gồm WAV gốc, SHA-256, thời lượng, model, lời, chỉ dẫn và yêu cầu. Đặt dữ liệu căn lời đã đo bên cạnh WAV, kèm checksum bản thu. Nhánh này chỉ chứa dữ liệu. Không merge vào main. Thay đổi hình, font, chữ hiển thị, chuyển động, âm nhạc, SFX, phiên bản renderer hay commit không đổi key. Đổi lời thực tế hoặc chỉ dẫn phát âm mới làm đổi khóa. Không thu nếu đã có WAV hợp lệ. WAV hỏng cần khôi phục từ lịch sử trước.
4. Căn lời theo WAV và mốc nhận dạng, kiểm tra thủ công. Không dùng thời lượng dự kiến để tuyên bố đã khớp lời.
5. Dựng hình bằng cache từng cảnh, không truyền khóa API.
6. Phối nhạc và hiệu ứng với WAV đã xác minh. Sửa nhạc chỉ làm lại phần tiếng và các bước phụ thuộc.
7. Kiểm tra hình, thời lượng, âm lượng, checksum, phát âm và đồng bộ. Lỗi kiểm định hoặc xuất tệp không được kích hoạt thu lại.
8. Xuất MP4 đã kiểm định kỹ thuật dưới trạng thái HOLD cho đến khi nghe duyệt. Không tự đăng.

## Hạn mức và ghi nhận

Giới hạn cục bộ 3 RPM, 10.000 TPM ước tính bảo thủ từ số byte, 10 RPD theo ngày Pacific. Giới hạn là mức trần, không bảo đảm còn lượt. STAGWARH dùng GEMINI_API_KEY_GPT hoặc GEMINI_API_KEY, Cục Lạ dùng GEMINI_API_KEY. Chưa biết có chung Google Project. Không coi hai quota độc lập. Kiểm tra AI Studio trước khi xin lượt mới. Không in khóa, payload lỗi hoặc biến môi trường. Nhận 429 thì HOLD, không retry, vẫn cho phép cache HIT.

Nhóm concurrency cucla-gemini-project tuần tự hóa lệnh thu trong kho. Ghi đặt chỗ vào usage.jsonl trước khi gọi và lưu kết quả ngay sau đó. Bản report.json tổng hợp theo ngày, model, video. Mỗi HIT là một lượt yêu cầu đã tránh được ở cổng lấy giọng. Không cộng những lần chạy giả lập, những lượt dựng chỉ đọc tệp hoặc suy đoán mức dùng toàn Google Project. Lượt đặt chỗ bị ngắt vẫn tính vào mức trần. Không chạy lại lệnh thu khi chưa kiểm tra bản ghi. Nếu ghi Git bị lỗi, cứu WAV từ tệp dự phòng của lượt chạy trước.

## V38

Chạy thủ công “V38 · Dựng từ WAV đã lưu” từ main. Workflow lấy mã V38 trên nhánh cucla-v38-cal-orcko-20261212 và bản thu ở voice-bank. Chọn điểm dừng voice, align, picture, sound, mix, qc hoặc export. Hệ thống đối chiếu từng dấu kiểm tra và phục hồi cache. Nếu máy mới thiếu cache sau lỗi, điền prior bằng run ID có V38-stages. Chỉ chạy lại những phần thiếu hoặc thay đổi. Có thể chạy trực tiếp python studio/v8/tools/stages39.py export từ thư mục gốc V38 sau khi cài môi trường. Bộ căn hiện chỉ ghim bản thu V38, đổi lời phải cung cấp mốc mới. Không lấy kết quả ASR thay cho nghe duyệt.

## Khóa nhận diện Shorts — 15/12/2026 (chủ kênh duyệt)
Từ tập mới, dùng một chỉ dẫn Elio Short cố định (config/voice_tones.json::_identity_lock), không cho voice_style hoặc voice_style_note của từng tập đổi persona, âm sắc, vùng giọng, cao độ chủ quan hay vai diễn. Giữ nguyên model, temperature=1 và API. Dùng lời/punctuation để điều chỉnh nhịp tự nhiên, không đọc ghi chú. Các tập đã tồn tại được grandfather theo slug/version để giữ nguyên khóa cache; revision có đúng lời và profile cũ hợp lệ vẫn dùng WAV cũ. Không tự thu lại hoặc sửa master đã có. Preflight và production dùng cùng bộ chọn style. Longform giữ preset cũ. Khóa chỉ dẫn không bảo đảm âm học tuyệt đối; so nghe bản WAV mới với các bản thu cũ được chủ kênh chấp nhận trước khi đăng, nếu giọng khác đáng kể giữ HOLD và ghi phản hồi, không tự retry TTS. Không tự đổi model/temperature, không tăng quota hoặc bật phí. 
