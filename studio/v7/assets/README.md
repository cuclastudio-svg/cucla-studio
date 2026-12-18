# Nguồn chữ

- CucLaDisplay-V2.ttf từ gói CucLa-V2-output.zip của chủ dự án. Giữ nguyên tệp cùng OFL.txt và ORIGIN.txt. Chữ V hoa chỉ được điều chỉnh trên mask theo typography.py. Không dùng tệp PNG 3D làm watermark.
- [Nunito](https://github.com/google/fonts/tree/main/ofl/nunito) và [Baloo 2](https://github.com/google/fonts/tree/main/ofl/baloo2) tải ngày 12/12/2026. Tạo bản tĩnh bằng fontTools 4.61.1, instantiateVariableFont với wght 600 và 700 cho Nunito, 700 cho Baloo 2, recalcTimestamp=False. Tên family cũ của Nunito có chuỗi ExtraLight. Hai instance đã kiểm tra usWeightClass và nét chữ thực.
- [Noto Sans SemiBold](https://github.com/notofonts/noto-fonts/blob/main/hinted/ttf/NotoSans/NotoSans-SemiBold.ttf) cho số liệu và hóa thức. Giấy phép OFL của từng họ trong fonts/.
- SHA-256 gốc lưu ở config/font_manifest.json. Bốn tệp mở khác bản snapshot cũ. Bản dựng ghi SHA thực tế trong manifest.json. Dừng nếu thiếu tệp, sai family, weight hoặc glyph. Font thương hiệu phải khớp tuyệt đối.
