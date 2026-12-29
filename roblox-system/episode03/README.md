# Tập 3 · Cây phấn vẽ lối thoát

## Phát hành · Bản chính đã hoàn thành

**Trạng thái: đã render và nghiệm thu bản chính trên GitHub Actions.** MP4 1080 × 1920 dọc, H.264/AAC, 24 fps, 3.405 khung hình Blender EEVEE thực, 46 cú máy, dài 141,875 giây (~2:22). Tệp 83.821.415 byte; lời kể tiếng Việt nguyên tác, 701 cue phụ đề đồng bộ theo clock Piper, không nhạc. Đây không còn là preview 270 × 480.

- [Tải MP4 bản chính công khai (không cần đăng nhập)](https://raw.githubusercontent.com/decadentnz03-svg/ro/roblox/episode-03-chalk/roblox-system/episode03/preview/production/52374681800/phim/tap-03-cay-phan-ve-loi-thoat.mp4)
- [Video, bảng 138 khung và hồ sơ phát hành](preview/production/52374681800/phim/)
- [Biên nhận kiểm định JSON (SHA256, 109 dải render, 4 cú máy sửa kỹ thuật)](preview/production/52374681800/phim/kiem-tra.json)
- [Phụ đề ASS riêng (701 cue; bản MP4 đã ghép phụ đề)](preview/production/52374681800/phim/phu-de.ass)
- [Bảng 138 khung gốc, đầu/giữa/cuối từng cú máy](preview/production/52374681800/phim/138-khung-tren-phim.jpg)
- [CREDITS · Nguồn mô hình, texture và giấy phép](CREDITS.md)
- [GitHub Actions · Run chính 52374681800](https://github.com/decadentnz03-svg/ro/actions/runs/52374681800); [sửa tay/đạo cụ 52377671202](https://github.com/decadentnz03-svg/ro/actions/runs/52377671202); [sửa kết nối vai/cổ ở đầu cú 52382158463](https://github.com/decadentnz03-svg/ro/actions/runs/52382158463).

SHA256 MP4: `f40244039af60d390a6a5cf23e43da5dc84f245b4e435ee5bfd10595581122bb`.

Nghiệm thu bản phát hành: 109 dải liên tiếp, đủ 46 cú máy và 138 khung kiểm; biên nhận sửa kỹ thuật v2 gồm 9 dải đúng S01/S11/S14/S32. Đã kiểm SHA, giải mã toàn bộ video/audio, đối chiếu 701 cue với clock gốc và xem bảng khung toàn tập. Bản G4 có nghiệm thu môi trường theo vòng duyệt được ủy quyền; không tuyên bố tái sử dụng nguyên rig/mặt riêng tư hoặc diễn xuất nhân vật phức tạp. Các mục phía dưới giữ nguyên lịch sử xây dựng và các điều kiện QA tại thời điểm preview, không phải trạng thái phát hành hiện tại.

## Lịch sử xây dựng và preview

Kịch bản đã duyệt ở `02_script/episodes/03-cay-phan-xam.md`. 701 từ, 46 cú máy, video kế hoạch 3.405 frame / 24 fps. Không dùng thị trấn cũ. Nguồn giọng 142,006 giây; đoạn hình kết thúc 141,875 giây sau từ cuối, chỉ lược bỏ phần lặng.
- `voice_clock.py`: giọng Việt nguyên tác, phát âm và lấy alignment ngay tại lần tổng hợp, không dùng clock mô phỏng. Hai kiểm tra bắt buộc: số nhóm bằng số từ và số mẫu đúng audio. Tệp giọng đã sinh có SHA256 cố định, không cần API.
- `shotmap.py` gọi **02_script/resolve_plan.py** của hệ thống chung; `render_episode.py` gọi **common, rigs.pose / FK, animation.camera_path / mark_shots, reference_world.pbr, build_full.render_settings**. Không chạy project khác rồi chép ảnh.
- `prepare.py`: khôi phục 10 asset có phép từ cache đã lọc, kiểm SHA256 từng tệp và giọng. `CREDITS.md` liệt kê nguồn; không đăng các ZIP gốc.
- `scene_parts.py, actors.py`: mười trạm hình chia thành cụm phố/chợ, sân trường và quảng trường mới, avatar hình khối có đủ 13 FK / mắt mặt tự tạo, profile +Y. File rig gốc và bộ mặt riêng tư KHÔNG được xuất bản hoặc dùng ở runner public. Đây là bản triển khai tương thích quy ước, không tuyên bố dùng nguyên rig/mặt.
- Chuẩn guide Shorts: plan → giọng Việt / sample clock → scene theo place → 3 still/cú, hook có chuyển động → duyệt trước bản full. Dùng nguyên tắc của gói series cho luật thế giới, escalation, clue/callback. Video riêng chỉ tham khảo góc máy, màu, texture và chữ in 2D. Không lấy frame/nhạc từ video. Ngoại lệ: timing của model đã đo trực tiếp thay cho ASR suy đoán; audio chỉ giọng kể, không nhạc.
- Nhánh duy nhất `roblox/episode-03-chalk`; GitHub Actions Blender 4.3.2 / EEVEE NEXT. QA động lấy 3 mốc/cú: sai số chân so với mặt raycast, vị trí thân (NDC), ray trước camera; kiểm FK, camera marker, chữ thực sự phẳng. Kiểm số frame, 24fps và có audio qua ffprobe. QA hình vẫn cần người duyệt, không thể suy ra đẹp từ test.
- Bản preview có ghi rõ 270×480, không phải bản 1080×1920. `preview/proof`: ba bối cảnh; `preview/boards`: 138 PNG đã render; `preview/hook`: hai cú máy thật 128 frame (5,33 giây). Các đường này chỉ xuất hiện sau khi runner thành công. Bản chính 1080×1920 không tự nhận hoàn tất khi chưa render.

V3 áp dụng phản hồi: tầm mắt người đi bộ 1,78–1,93m cho toàn/trung cảnh, không DOF/tilt-shift; FOV dọc 55–75° theo khung 9:16. Dãy nhà 11,7–13,5m, nền phố nối tới mặt tiền thay vì thấy màu trời qua khe. Macro phấn được phép đặt thấp.
