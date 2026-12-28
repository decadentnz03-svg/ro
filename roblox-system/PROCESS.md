# PROCESS · nhật ký và phê duyệt
| Phiên (UTC) | Việc / quyết định | Bằng chứng |
|---|---|---|
| 2026-12-28 16:13–16:24 | Prototype trước tạo map hình khối tự viết, hệ thống tối thiểu. Không đáp ứng đủ hướng dẫn. Không ghi đè phiên này. | nhánh `thiet-ke/thi-tran-ben-gio` |
| 2026-12-28 | User yêu cầu tuân thủ từng gói, khắc phục sai khác; sau đó chốt dùng Blender. Không chuyển Studio/MCP thành yêu cầu của production nữa. | phản hồi user; nhánh `fix/blender-guide` |
| 16:51–16:54 | Dùng API chính thức tải 3 mẫu CC BY và 1 HDRI CC0. Token không in/commit. Không sử dụng map hình khối phiên trước. | CREDITS.md, assets-manifest |
| 16:56–16:58 | Eevee headless báo EGL_BAD_MATCH, chờ tiến trình; tiến trình tự render thành công (71.22 s). Không đổi sang Cycles. Quan sát scout phát hiện prop phóng to, chỉnh parent matrix. | log scout, common.py/rigs.py |
| 17:00–17:04 | Tìm official Roblox free clothes/hair. API trả một số file gzip; xử lý Content-Encoding dữ liệu. 6 template đúng tỷ lệ; mẫu jeans HD chuẩn hóa 585×559. Đọc mesh tóc version 1.00/2.00, gắn theo attachment. | fetch_roblox.py, fetch_hair.py, clothing.py, hair.py |
| 17:05–17:08 | Sửa lỗi iterator khi ẩn một collection; render 3 look A/B/C bằng EEVEE, kiểm trực quan. Ảnh hero wide bị marker override, tạo script hero riêng xóa marker cho portrait. | selections.py, hero_sheet.py, output QA |
| 17:07–17:09 | Fixture 16 từ → 2 shot, 98 frame; 6 mốc kiểm composition/ray đều không cảnh báo. Fixture chỉ là test, KHÔNG phải timestamp từ giọng thật. | fixture-plan, qa.json |
| Chờ user | Chốt A/B/C, hero 1/2/3, có muốn kiến trúc Nhật/VN, script/giọng tiếng Việt cụ thể. | Chưa có lựa chọn được ghi nhận; không tick hoàn thành. |

Không mở/ghi giá trị API vào báo cáo. Không tải model không rõ license. Mọi render sản phẩm thật phải pass QA trực quan và được người dùng duyệt.

- 17:15 UTC: user không chấp nhận mẫu phố Nhật/visual, yêu cầu xem video reference cụ thể. Không chốt bất kỳ look/hero nào; giữ phiên này làm checkpoint kỹ thuật, mở nhánh mới bám video. Đo HSV toàn ảnh A=.4031, B=.2522, C=.3161; A/B chưa nằm trong range tài liệu. Cần kiểm chất liệu, ánh sáng và sự phù hợp reference, không chỉ tăng saturation.
- 17:16–17:24 UTC: user upload video reference 1080×1920/30fps/154.87s; xem 28 keyframes visual, không dùng audio/copy cảnh. Phân tích ở 01_research/reference-analysis.md. Tải 3 nhà phố gạch CC BY, 4 asset Poly Haven CC0; xem thumbnail trước chọn; 3 áo thêm official Roblox. Nhánh fix/reference-style tạo bố cục trạm xe + tiệm đồng hồ gốc. Render v1: tay bị crop/trang phục chưa phù hợp, cửa sổ vàng lắp lệch; loại. V2 sửa ánh sáng kính theo mask UV, pose/hero Green Jersey/biển và camera. Tất cả EEVEE.

- 17:36–17:41 UTC: user hỏi việc tích hợp 4 ZIP. Tạo INTEGRATION.md/AGENTS.md, rig inventory + smoke 7/7, catalog 377 PNG. Nối render_plan vào build_reference_scene, sửa ground raycast đúng collection, sửa camera close cho tới khi QA frame 1/28/55/56/77/98 sạch. Không giả đã chạy giọng thật.

- 17:41–17:42 UTC: v3 góc phố sâu but sign che NPC; v4 thử grade game Standard (theo visual user) nhưng crop; v5 sửa góc, sign, actor, mask. Render EEVEE 16 samples 723×1286, 117.8 s. Nhìn lại hình: full hero/sign, material brick/pavement, yellow glass, rõ sky/depth; seam texture nhỏ còn trên cột cửa. User chưa duyệt nên chỉ là preview. Giữ AgX preset nếu cần, không đổi workflow.

- 17:42–17:46 UTC: render 6 stills voice-clock scene reference, kiểm từng ảnh. Cập nhật actor/pose_json/mốc/visibility/face/camera/light key dùng được theo shotlist, test lại 55/56 và QA sạch. Tạo world-only .blend có asset CC-BY/CC0 pack; không có armature sửa. 14 unit test PASS. Không có phê duyệt look/hero/story/voice, không claim full production.
