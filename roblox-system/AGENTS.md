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

## Cổng cinematic/world mandatory cho sản xuất mới (ưu tiên cao hơn APPROVED.md cũ)
- Đọc **06_qa/cinematic/README.vi.md** và exact tài liệu nguồn camera_and_shots §§1b–7, pipeline §§6,8,9, Kreelux QA. Chỉ dùng setup private hợp lệ, không tải phim tham chiếu/rig hạn chế/token lên public.
- Bối cảnh phải là **world liên tục**, địa lý/terrain/horizon/water khi có trong chuyện/cây/đường/landmark/zone hợp lý; indoor khác outdoor. Cùng world/actor/prop instance giữ state, không rebuild tấm cảnh/camera mỗi câu. Asset nguồn có license, đổi màu **riêng vật liệu/asset** khi có ý nghĩa, không saturation toàn hình.
- 1) Tạo plan + word-clock + routes/stations/events + địa lý, chạy `cli.py plan`. 2) Render **toàn bộ** preview thật 270×480 24fps bằng adapter duy nhất trong `render_animatic.py`; mỗi điểm .5s actual scene projection/camera/state + 3 ảnh mỗi shot, cue, first 3s strip, panorama môi trường-only mỗi nơi. 3) `cli.py inspect` kiểm data/clip, sửa nguyên nhân FAIL; review thật cả video và world (không chỉ golden). Review template toàn pending; không tự đánh dấu nếu chưa xem/không được user ủy quyền. 4) Chỉ sau successful preview run + explicit review hash, workflow `roblox-cinematic-authorize.yml` tạo receipt. Native job phụ thuộc gate PASS, `render_native.py` kiểm nguồn/packet/receipt hiện hành trước dựng scene. Không tạo workflow render full bỏ qua gate. Bản mới dùng source frozen; mọi thay asset/plan/camera/voice invalidates receipt.
- Legacy `render_plan.py --mode final` / `scripts/render.py --sequence` native đã chặn trên nhánh hệ thống này; demo still/draft còn được. Không đánh đồng xanh CI, số lượng model, golden, metadata/fixture với nghiệm thu phim. Các phim đang render ở nhánh riêng giữ nguyên.


## Bổ sung bắt buộc mới nhất: vật nhỏ/nhà/toy/cây/đèn
Dùng **06_qa/cinematic/README.vi.md mục Asset vật lý... v1.1** (cùng checklist chung), không dựng bằng primitive/texture để thay model nhỏ. Nhà/shell kiến trúc tự dựng; toy cụ thể được user cho tự dựng có classification/lý do, không mở rộng thành mọi đồ vật. Sofa/bàn ghế/tủ/đèn/đồ trang trí/xe/biển và mọi đồ vật vật lý khác phải tải **model online thật có license**, hash bytes, exact từng mesh phần/instance source. Cây tải model thật để nghiên cứu, biến thể mới nguyên tác polygonal faceted, không tán tròn/cầu, ghi nguồn inspiration. Cửa sổ vàng phát sáng, đèn đường phát light thật, schedule tắt theo truyện. Forest/terrain/river/layout coherent, kiểm nhiều góc. Blacklist: Kenney City Kit Suburban và đúng mẫu A/C/E (UID/hash trong `prop_policy.py`), không tái dùng. Mọi geometry khai báo `prop_provenance` + `world_look`; actual independent import và scan từng frame/pano bắt buộc trước native, không biến source metadata/ảnh đẹp thành PASS. Không sửa phim/branch cũ.
