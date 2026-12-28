# MA TRẬN TUÂN THỦ • đối chiếu chính các tài liệu gốc
PASS = có bằng chứng đã chạy; IMPLEMENTED = có công cụ nhưng test hạn chế; PENDING = cần user duyệt; BLOCKED = không kiểm được; N/A = backend khác do user chốt hoặc chưa đến giai đoạn. Không gộp thành “100%”.

| Nguồn / yêu cầu | Trạng thái | File, bằng chứng hoặc điểm thiếu |
|---|---|---|
| Starter Rigs README: không phân phối rig sửa/bán | PASS | 7 blend gốc local/import, gitignore + test source policy. Không giao blend chứa rig sửa. |
| HD Faces: 377 PNG gốc, không tái phát hành | PASS | Import manifest và render mặt alpha từ nguồn, không chia sẻ kho PNG. |
| Kreelux 04-project-rules: Python tái dựng, PROCESS, CREDITS | PASS | build_full.py/world.py/rigs.py, PROCESS.md, CREDITS.md; EEVEE render asset thật. |
| Kreelux 04: tool lỗi phải dừng hỏi khi đổi phương pháp | PASS nhánh sửa | EEVEE cảnh báo EGL nhưng tự render thành công; báo root, không đổi Cycles. Sửa bug code/parser/CPU contention nhưng không vượt chặn. |
| Kreelux 06-build-the-world: free CC-BY/CC0, token riêng, cây Geometry Nodes | PASS | 3 Sketchfab CC BY + Poly Haven CC0 API xác minh; SOURCE hash và credit; GN instance cây thật. Không token trong Git. |
| Kreelux 06: 3 stills / user xem place trước | PASS mẫu / PENDING | 3 look EEVEE cùng góc A/B/C gửi chọn; chưa làm cả tập, chưa coi phố Nhật là cuối. |
| Kreelux 05-dress: official catalog, asset cache, UV 585×559 và lớp vật liệu | PASS tải/rebuild | 6 classic clothes + 3 tóc rigid free; UV 0.6px inset, da→quần→áo; cache local. |
| Kreelux 05: bảng thumbnail lựa chọn item | PARTIAL | 3 hero từ item thật; chưa có bảng thumbnail item catalog riêng. Chờ user chọn. |
| Kreelux rig facts: Blocky +Y, 13 FK, switch 0, key auto-clamp | PASS | rigs.py; 13x3=39 curve/actor, build report; log mới không còn warning cũ. Chỉ Blocky đã test, chưa đủ 7 rig. |
| Kreelux hair: HandleAttachment⁻¹, axis transform, parent head | PASS triển khai, PENDING visual | fetch_hair.py XML+mesh v1/v2; hair.py offset/scale/rotation, gắn Head; tóc thật render, còn cần xem portrait. |
| Kreelux 08: camera riêng, marker, word cut, 13 keys, idle | PASS fixture | animation.py + resolve_plan.py; 16/16 từ, 98f, SH02 bắt đầu 56, key cuối SH01 54; idle, Euler tương thích. |
| Kreelux 08: ground thật, camera không xuyên, mặt nhìn máy | PASS fixture checks / PARTIAL visual | Raycast mesh, report 6 frame line of sight/bbox hero đều không cảnh báo. Cần nhìn ảnh và clip. |
| Kreelux 08: prop parent/rider sync/off-shot | IMPLEMENTED | attach_prop, sync_rider, constant visibility theo visible_actors; chưa test rider chuyển động thật, chưa có plot xe/thuyền. |
| Kreelux 08: biểu cảm khớp lời | IMPLEMENTED+fixture | Mặt PNG alpha constant tại cut, demo Cheerful→Concerned, chưa có voice thật. |
| Kreelux render: EEVEE 24fps, 9:16, preview 25%, final PNG 16 samples, raytrace | PASS preview / IMPLEMENTED final | EEVEE 2 samples thật; final preset lock UI, raytrace, shutter start, no overwrite/placeholder nếu hỗ trợ; chưa final render. |
| Kreelux HDRI pure sky, sun .35°, warm 4.5–6, practical, AgX | PARTIAL | HDRI CC0 thật, sun 5.1 .35°, warm color/exposure .35, AgX; chưa đo chính xác hướng sun HDRI, key/fill/rim có cấu hình light link nhưng EEVEE support cần kiểm. |
| Kreelux compositor bloom/lift gamma gain, volumes | PARTIAL | Volume settings theo version; chưa đầy đủ bloom/grading, không fog in test. |
| Kreelux 01/02: 10 transcript, 410 từ/10 beat, Eleven v3 | PENDING/N/A stage | Mẫu 10 beat + 2 câu test. Chưa có transcript, story/voice user chốt. Không lấy lời/video kênh khác. |
| Kreelux 03: ffmpeg PCM16k, faster-whisper + difflib, JSON | IMPLEMENTED, BLOCKED giọng thật | align_words.py production; fixture match 16/16, chặn mismatch. Chưa có audio thật, chưa chạy ASR model. |
| Kreelux QA/final: 3 still/shot, sheet, preview motion, MP4, review | PARTIAL | Đã render và xem 6 sample frame (3/frame shot) qua EEVEE, có sheet. Cần duyệt clip/motion/audio. Không post. |
| In This Town: StudioMCP/Luau/Creator Store/Joints | N/A có lý do | User đã chốt Blender. Áp dụng craft/scene/camera thay vì giả đã kiểm Studio. Không ép workflow Studio. |
| In This Town: first place, 3 looks, 2–3 hero options | PASS mẫu/PENDING | 3 EEVEE look cùng góc, 3 hero options; nơi thật và cảm xúc chưa duyệt. |
| In This Town: world realism, cast/life, anchors, không dùng hình/video/nhân vật kênh khác | PASS sample / PARTIAL | 3 asset mở, cast từ rig user + official clothes, 5 người, props, anchor; custom face set/chân dung recurring hero chưa chốt. |
| In This Town: voice clock, pure frame, stills, camera route, QA report | PASS fixture/PARTIAL production | Resolver, anim tuyệt đối theo frame, camera path/raycast, QA JSON; chưa full narration/clip.
| In This Town: hook 0–3s mỗi .25s, phone size, đo saturation | PARTIAL | 9:16 và 6 frame start/mid/end; Có chế độ hook 12 frame chưa chạy; đo HSV toàn frame A=.4031, B=.2522, C=.3161: A/B dưới range gốc. User chê chất lượng, chưa duyệt look. |
| In This Town captions/voice/sound/assembly | IMPLEMENTED/PENDING | Export one-word SRT + ffmpeg PNG/voice; chưa có giọng/mix thật; không nhạc ngoài. |
| Repo starter kit online: 30fps, Studio features | N/A | Chỉ tham chiếu user hỏi; 24fps theo Kreelux, không lấy SFX/nhạc nguồn. |

**Chưa production-ready.** Không tự gắn approved. Điều chưa chạy/được duyệt phải ghi rõ; sửa theo actual feedback của user.

**Feedback 17:15 UTC:** User không chấp nhận mẫu phố Nhật. Dù fixture/asset/EEVEE đã chạy, kết quả thiết kế chưa đạt. Không dùng bảng look này như thiết kế đã duyệt. Nhánh kỹ thuật được giữ lại để sửa trên reference mới.

## Nhánh fix/reference-style
User feedback yêu cầu bám video. Đã đọc 28 stills đến 153s, phân tích style, không dùng âm thanh. 7 asset CC-BY/CC0 bổ sung có author/hash/CC license, 3 bộ áo official; reference_world.py/reference_sample.py/make_window_mask.py; proof frame nguyên tác bố cục. Texture brick/concrete/PBR thật, không dùng world low-poly prototype. Chưa chọn style cuối hoặc hero/cốt truyện thật; không gọi whole production đã qua QA.

- Rig inventory+FK smoke test 7/7: 39 rotation curves mỗi rig ở 1/24/48, có warning driver nguồn, không claim visual clothes/face cho 6 loại.
- Voice fixture nối scene reference, QA 6 mốc không cảnh báo. Verify real speech chưa.

- Reference preview v5 EEVEE 16 samples 723×1286; cùng 24fps config, grade Standard cho bright-game theo visual user thay cho warm AgX. AgX vẫn là preset chọn được, không thay renderer. Một seam asset nhỏ còn, user chưa duyệt.

- Reference-specific pipeline thật: render 6 EEVEE still 270×480 ở 1/28/55/56/77/98, sheet trong evidence; actor schema mở rộng pose_json, actor_anchor, visible_actors, face và light key; chạy lại frame55/56, QA 6 mốc không cảnh báo. Đã mở lại world-only .blend riêng; không giao rig sửa. Giọng thật và clip full vẫn pending.
