# Hướng dẫn tác nhân làm dự án In This Town (Blender)
Đọc trước khi chỉnh bất kỳ file, asset hoặc render.

## Bắt buộc đọc
1. INTEGRATION.md, COMPLIANCE.md, PROCESS.md, TOOLS.md, CREDITS.md.
2. Dùng nguồn trong local/import: kreelux ... prompts/04-project-rules.txt, 05-rig-facts.txt, 05-dress-the-characters.txt, 06-build-the-world.txt, 08-animate-shots.txt; templates/render-settings.txt và checklists. Chọn thêm tài liệu đúng bước, không làm máy móc.
3. Đọc local/import/series/.../SKILL.md và references/styles.md, world_and_light.md, directing.md, camera_and_shots.md, pipeline.md, characters_and_faces.md, troubleshooting.md. Ưu tiên user chọn Blender, không triển khai Studio/MCP giả.
4. Đọc 01_research/reference-analysis.md: video mẫu user ưu tiên game look sáng, vật liệu gạch/bê tông/sky rõ, nhân vật blocky R6, ánh sáng rõ, staging và camera gần có lý do. Không copy video/nhân vật/âm thanh.

## Quy trình
- Nhập nguyên 4 ZIP do user cung cấp bằng setup_reference.py, giữ cache local. Không bao giờ in token hoặc commit .blend chứa rig sửa, face PNG, catalog texture, video/âm thanh nguồn.
- Scene mới dùng reference_world.py + reference_sample.py. Không quay lại prototype Nhật hoặc khối pastel trừ khi user yêu cầu rõ. Tài liệu không phải excuse để tự chọn look xấu. Mọi asset mới cần xác minh giấy phép (Sketchfab CC BY, Poly Haven CC0), CREDITS đầy đủ.
- Lưu mọi thay đổi vào Python; không sửa asset source trực tiếp. Key pose 13 FK, idle, cue/word-clock, mặt theo cut, chân raycast, camera check, render EEVEE 24fps/9:16.
- Chốt style/hero/story/voice với user trước full render. Khi tool chặn thật, báo rõ, không tự đổi phương pháp hoặc dùng nguồn không rõ quyền.

## Cổng tự kiểm trước bàn giao
Không chỉ xem ảnh đẹp; mở các tài liệu gốc liên quan, đối chiếu từng mục trong COMPLIANCE và INTEGRATION, ghi bằng chứng file/lệnh/test và phần thiếu; sửa lỗi trong phạm vi khả thi. Chạy test Python, chạy Blender thật, kiểm ảnh start/middle/end + camera/ground; thử cùng entrypoint mà người dùng sẽ chạy. Báo PARTIAL/BLOCKED nếu chưa chạy hoặc chưa được user duyệt. Không tự đánh dấu 100% hoặc APPROVED. Ghi user feedback vào PROCESS, giữ bản trước, không overwrite.
