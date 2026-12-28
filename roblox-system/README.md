# IN THIS TOWN — hệ thống Blender (nhánh khắc phục)
**Trạng thái: checkpoint kỹ thuật; user chưa chấp nhận look mẫu, cần làm lại bám video reference.** Theo yêu cầu mới của user, Blender là backend chính. Nhánh prototype thiet-ke/thi-tran-ben-gio được giữ nguyên; nhánh này không dùng model khối của prototype làm cảnh duyệt.

## Đọc trước khi chạy
- [AGENTS.md](AGENTS.md) — quy tắc tác nhân, trước khi làm phải đọc 4 nguồn local và tự audit.
- [INTEGRATION.md](INTEGRATION.md) — ma trận file gốc → module → test và đường chạy thực.
- [PROCESS.md](PROCESS.md) — nhật ký, feedback, quyết định.
- [COMPLIANCE.md](COMPLIANCE.md) — đối chiếu yêu cầu gốc, file/test, phần chưa đạt.
- [CREDITS.md](CREDITS.md) — tài sản 3D CC BY/CC0, tên tác giả và nguồn.
- [TOOLS.md](TOOLS.md) — các lệnh, mốc cảnh, kiểm thử.
- [Checklist kỹ thuật](06_qa/checklist.md).

## Cấu trúc theo Kreelux
- 01_research: nguồn/brief.
- 02_script: 10-beat, hai câu test, shotlist, resolver.
- 03_audio: word timestamps (ffmpeg + faster-whisper).
- 04_blender/scripts: build_full, world, rigs, clothing, hair, lighting, animation, lựa chọn, render_plan.
- 04_blender/assets: private cache, không commit.
- 05_output: PNG / playblast / final / ghép voice.
- 06_qa: contact sheets, checklist.

## Thứ tự duyệt
1. Chọn A (Bright Game), B (Natural), C (Film Mood) cùng một scene. Chọn hero 1 / 2 / 3. Mẫu kiến trúc Nhật chưa được user duyệt địa danh cuối.
2. User duyệt luật thế giới, 10 beat, kịch bản; đưa file hoặc chốt giọng nói tiếng Việt. Không tự chọn thay.
3. Alignment thật dùng script và audio thật → mốc mỗi từ → cut frame. Fixture chỉ kiểm thử resolver.
4. Dựng/kiểm place 1, 3 still mỗi shot, kiểm camera/foot/props, xem clip đầu có giọng sau khi được duyệt. Chỉnh code nguồn.
5. Render 1080×1920, 24fps EEVEE, theo checklist rồi ghép MP4.

Tải assets đúng nguồn theo TOOLS, nhập 4 ZIP riêng của bạn. Không upload Roblox, không chạy script gốc từ asset, không phân phối rig sửa/face/catalog texture hoặc API key. Mẫu .blend môi trường riêng chỉ chứa asset CC-BY/CC0 có credit. Chưa tuyên bố production-ready khi chưa chốt style/hero/voice và chưa kiểm full clip.

## Bản mới theo video user gửi
Nhánh fix/reference-style có phân tích [reference](01_research/reference-analysis.md) và scene mới reference_world.py/reference_sample.py. Chỉ là proof frame về style, chưa có phê duyệt. Không đưa video/frame/audio user lên repo.

[Xem bản preview reference mới](reference-previews/ben-gio-reference-preview.png) · [6 stills test](06_qa/evidence/reference-six-stills.png) · [Kết quả QA](06_qa/evidence/reference-qa.json).
