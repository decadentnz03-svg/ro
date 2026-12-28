# FILE GỐC → HỆ THỐNG BLENDER (bản kiểm)
Đây là hệ thống tái sử dụng, không phải chỉ ảnh. Tài sản hạn chế phân phối được nhập từ ZIP user gốc trên máy riêng. ZIP không nằm trong Git.

| File user gửi | Đã nhập / dùng ở đâu | Bằng chứng thực |
|---|---|---|
| Roblox Starter Rigs.zip | studio.py import → local/import/rigs; rig_inventory.py mở 7 .blend an toàn; rigs.py nạp rig Blocky, FK 13 bones, pose/idle, rig hierarchy | 7 armature được mở thật, tất cả có đủ tên 13 FK và 39 F-curves khi pose 3 frame (1/24/48), rig_variant.py --all. Xem 04_blender/rig-catalog-summary.json. Blocky đã render, 6 biến thể còn lại đã smoke test skeleton/pose keys, chưa skin/UV/animation visual QA; có driver nguồn cảnh báo. |
| Roblox HD Faces.zip | local/import/faces; asset-catalog.json liệt kê 377 PNG; rigs.py face alpha/UV/head; animation.py đổi expression theo cut | Render EEVEE thật face smile, Concerned, Cheerful; 377 ảnh riêng, không đưa ZIP/texture gốc lên Git. |
| kreelux-roblox-animated-shorts-claude-blender.zip | local/import/shorts, giữ prompts/templates/checklists; áp dụng ở 01_research/02_script/03_audio/04_blender/05_output/06_qa + PROCESS/CREDITS; folder scripts tái dựng, TIMING, EEVEE. | Clothing UV RbxTemplate, tóc official, world free assets, FK, marker, 6 still fixture đã chạy. COMPLIANCE.md đối chiếu từng nhóm; chưa ASR giọng thật hoặc full clip. |
| roblox-in-this-town-main.zip | local/import/series, giữ README/SKILL/references + MIT LICENSE; áp dụng story rule, giai đoạn preview, mốc quay, crowd, camera, word clock, QA. | 3 look thử đã bị user bác; reference-style cập nhật theo video. User chọn Blender thay Roblox Studio/MCP, ghi N/A cho Luau/Creator Store/Roblox upload. |
| sketchfab_token.txt | setup_reference.py nhận đường dẫn file ngoài repo; fetch_assets.py dùng Token chỉ với API Sketchfab chính thức | Model CC BY tải thật và đối chiếu SHA256, author, nguồn trong CREDITS/assets-manifest. Không copy secret. |
| Video mẫu “Tờ báo ngày mai” | 01_research/reference-analysis.md phân tích 28 stills visual, 9:16, nhịp, look, chất liệu, staging | Video gốc lưu private ngoài repo, không nhập audio, không embed frame trong render. Reference sample là cảnh gốc khác, không tái tạo clip. |

## Chạy từ dự án mới
1. Cài Python ≥3.10, Blender 4.3+ EEVEE, ffmpeg. pip install -r requirements.txt. Chỉ khi tạo voice thực thì cài faster-whisper.
2. Giữ 4 ZIP và token gốc ở thư mục private. Chạy python setup_reference.py "<thư mục ZIP>" --token-file "<đường dẫn token riêng>". Tool nhập nguồn, tải asset đã whitelist/chứng minh license, cache official Roblox clothes/hair và tạo mask/atlas padding. Có thể dùng cached assets nếu không có Internet, nhưng không âm thầm thay nguồn khi download bị chặn.
3. blender -b --disable-autoexec -P 04_blender/scripts/rig_inventory.py để kiểm inventory cục bộ (7/377). File local/asset-catalog.json liệt kê tên rig và face có thể chọn.
4. blender -b --disable-autoexec -P 04_blender/scripts/reference_sample.py -- --quality preview --label review-01 --save. Cùng scene mới, EEVEE, mã có thể sửa/đổi góc/áo; .blend có rig sửa giữ local; ảnh mới được duyệt.
5. Sau user chốt story/giọng: điền 02_script/10-beat.md, sửa script_v1.md và shotlist.csv; ghi âm thành 03_audio/narration.mp3.
6. python 03_audio/align_words.py 03_audio/narration.mp3; python 02_script/resolve_plan.py; kết quả 05_output/plan.json và plan.srt tạo từ lời thật.
7. blender -b --disable-autoexec -P 04_blender/scripts/render_plan.py -- --plan 05_output/plan.json --world reference --style bright --hero 0 --mode check --label EP01-QA1. Đây là world/cast/reference mới, không quay lại phố Nhật. Mở QA JSON/scene. Lặp --mode stills, hook và preview với label mới. Chỉ vào --mode final khi user đã duyệt ghi vào 06_qa/APPROVED.md.
8. Ghép file bằng ffmpeg script 05_output/assemble.py kèm narration thật và caption SRT; xem hết clip, rồi mới giao.

## Các giới hạn
- Các file gốc được nhập và dùng đúng phần chuyên môn. Không cần code copy nguyên tài liệu tiếng Anh vào repo: giữ cả tài liệu nguồn local + bản checklist/tiếng Việt và dẫn chiếu file.
- Không claim tất cả 7 rig sản xuất sẵn: Blocky là rig chính được test; rig khác có đủ FK và đã key test 39 curves, nhưng cần từng test face placement, clothing UV, head và drivers.
- Không claim setup đã có giọng thật khi chỉ dùng transcript fixture. Cần user chốt narration hoặc cung cấp audio để kiểm ASR thực tế.
- Bản môi trường portable chỉ có model CC BY/CC0 và credit, không chứa rig/file token/face/Roblox texture. Không đưa raw files lên Git. Nếu GitHub private quyền chưa có thì bundle Git có đủ lịch sử và nhánh.

Kiểm thật nhánh reference mới: fixture 16/16 từ → 2 shot/98 frame; 6 mốc 1/28/55/56/77/98 không có cảnh báo camera/framing sau sửa góc; Đã render 6 stills thật của scene mới, đã kiểm hình và chạy lại hai frame 55/56 bằng schema actor/pose/caption cập nhật; wide→cận, smile→Concerned. Xem 06_qa/evidence.
