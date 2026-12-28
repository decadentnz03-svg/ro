# Các bước làm một tập

1. **Luật thế giới → cú đảo.** Viết một câu “Ở thị trấn này, …”. Chốt nhân vật, một vật chứng, một hành động phá luật, kết quả. Tập mẫu: đồng hồ nhà ga dừng ở 07:17, hôm nay nó nhích lần đầu tiên.
2. **Storyboard → thời gian.** `configs/shotlist.csv` lưu cảnh, frame vào/ra, mốc, nét mặt và lời tiếng Việt. 24 fps, frame đầu là 1. Ghi âm bằng giọng được phép nếu muốn, sau đó chỉnh mốc theo từ nhấn. Giai đoạn dựng này không tạo tiếng, không chứa nhạc.
3. **Tài sản riêng tư.** `studio.py import` kiểm và băm SHA-256 từng file của 4 gói. Hai bộ hướng dẫn nằm ở `local/import/series` và `local/import/shorts`; dùng phần đạo diễn, mốc quay, shotlist và checklist khi soạn cảnh. Chúng không phải bản đồ. Không chạy script trong gói.
4. **Dựng và kiểm tỷ lệ.** Tọa độ cảnh dùng mét, Blender Z lên; xuất Studio quy đổi 1 m ≈ 3,5714 studs và đổi trục. Bề mặt nước có thể trang trí; đây là trường quay, không phải game hoàn chỉnh. Tên mốc thay tọa độ khi đặt máy/diễn viên. Sân thử chuẩn cao nhân vật xấp xỉ 2 m.
5. **Dàn nhân vật.** `--cast` nạp collection Starter Blocky Rig và mặt PNG alpha. Chỉnh áo, vị trí, góc, file mặt ở `cast`. Nhân vật xoay đầu trên timeline 72 frame để kiểm rig. Biến đổi theo frame tuyệt đối; có thể tua tới frame bất kỳ.
6. **Duyệt ảnh.** Kiểm tra ảnh toàn cảnh và góc đứng 9:16 ở kích thước điện thoại: cắt mất đầu/tay? cửa sổ đè mặt? phụ đề che vật chứng? Có tiền/trung/hậu cảnh? Lưu bản duyệt trước khi làm nhiều frame.
7. **Quay tập.** Lưu phiên bản .blend riêng trong output; mở Blender, đặt đầu/cuối shot đúng CSV, Render → Render Animation xuất PNG sequence. Bật âm thanh sau khi được duyệt; giữ bản sạch không nhạc. Cắt theo lời và kiểm tra frame đầu/giữa/cuối.

## Quyền tài sản
- Starter Rigs: Softy & Paribes, cho phép sử dụng cá nhân/thương mại nhưng cấm phân phối lại rig đã sửa hoặc bán rig. Không chia sẻ .blend chứa rig sửa. Tạo chỗ dựng của riêng bạn bằng nhập gói gốc.
- HD Faces và bộ workflow Kreelux: không có cơ sở để tái phân phối kho mặt/gói nguồn. Không đưa bản gốc lên Git.
- Bộ tài liệu roblox-in-this-town: MIT, kèm LICENSE-in-this-town.txt. Không liên kết với Roblox Corporation. Các hình khối, bố cục và mã dựng cảnh của xưởng là mới.

## Xuất cả đoạn không cần bấm từng frame
Chạy `python studio.py render --camera test --cast --sequence --draft` cho sân thử. Mốc cắt đọc trực tiếp từ CSV; trong cấu hình cảnh, `edit` có thể ánh xạ SH01/SH02 tới tên camera khác nhau. Mặc định xuất 72 ảnh 9:16 ở 24 fps, preview 270×480, trong output/stage-sequence/. Để thử đoạn cực ngắn trước, thêm `--frame 35 --until 38`; thay tùy ý hai cận frame. Dựng phim từ dãy PNG trong Blender Video Sequencer hoặc trình dựng của bạn. Muốn chọn mặt/nhịp diễn mới cho tập mới, điều chỉnh cast và keyframe trong scripts/render.py, không coi lời trong CSV là lệnh tự sinh chuyển động.
