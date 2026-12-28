# TOOLS.md · chạy lại
**Backend:** Blender 4.3+ EEVEE (UI hoặc background CLI), Python 3.10+, ffmpeg. Mục tiêu 1080×1920 @24fps theo Kreelux, khác mặc định 30fps một số tài liệu Studio. Không dùng Studio/MCP vì user chốt Blender. Mỗi tập làm riêng, place 1 trước.

| Lệnh (từ thư mục repo) | Công dụng |
|---|---|
| `python studio.py doctor` | Kiểm Python/Blender và nhập nguồn |
| `python studio.py import "<thư mục 4 ZIP>"` | Import riêng 7 rigs, 377 faces, 2 bộ docs; không chạy script bên trong |
| `python -m pip install Pillow numpy faster-whisper` | Công cụ ảnh + alignment. ASR thật cần model, audio user chốt |
| `python 04_blender/scripts/fetch_assets.py sketchfab 200fc33b8a2b4da98e71590feeb255a8 --token-file "<đường dẫn riêng>"` | Phố CC BY |
| Tương tự UID `8013d8e6af4645d1a7c3d5b24054bfc8`, `9d14f5bc63d94f49b23e94128bf797c0` | Props, cây CC BY |
| `python 04_blender/scripts/fetch_assets.py polyhaven kloppenheim_06_puresky` | HDRI Pure Sky CC0 |
| `python 04_blender/scripts/fetch_roblox.py` và `python 04_blender/scripts/fetch_hair.py` | Cache 6 áo/quần, 3 tóc official free (không commit) |
| `blender -b --disable-autoexec -P 04_blender/scripts/selections.py` | 3 màu + 3 nhân vật ở góc phố; preview EEVEE 2 sample |
| `blender -b --disable-autoexec -P 04_blender/scripts/hero_sheet.py` | 3 hero, toàn thân + portrait |
| `python 06_qa/contact_sheet.py` | Bảng lựa chọn look; hero sheet riêng cần script create |
| `python 03_audio/align_words.py 03_audio/narration.mp3` | ASR word timings 16k PCM + exact script |
| `python 02_script/resolve_plan.py` | Voice-clock → timeline JSON, SRT một từ, cắt đúng frame |
| `blender -b --disable-autoexec -P 04_blender/scripts/render_plan.py -- --plan 05_output/plan.json --style natural --hero 0 --mode check --label EP01-QA1` | Check composition 3/frame shot, save .blend local, report |
| Tương tự `--mode stills`, `--mode preview`, `--mode final` với label mới | Render 3 stills / shot, preview / final; final chặn khi chưa có phê duyệt |
| `python 05_output/assemble.py --frames "05_output/EP01-FINAL/f_%04d.png" --voice 03_audio/narration.mp3` | ffmpeg ghép hình + giọng; dùng SRT trong editor |
| `python -m unittest discover -s tests -v` | Kiểm bảo mật, mô hình, timing |
| `blender -b --disable-autoexec -P 04_blender/scripts/world_only.py` | Gói mẫu phố môi trường CC BY/CC0, không có rig/texture riêng |

**Đo được trên cloud:** build thực phố/5 rig khoảng 4 s trước bổ sung clothes/hair; render scout EEVEE 660×440, 2 samples 71.22s ở lần đầu khởi tạo. Batch sau mỗi look/hero 16–39 s. ASR chưa đo vì chưa có giọng thật.

### Mốc place test
Trục X ngang phố, Y dọc phố, Z lên. Model gốc theo tỷ lệ .018; mốc Z đo bằng raycast trên mesh phố, không giả định sàn phẳng. hero, friend, vendor, street_center, street_far, wait. Cây dùng Geometry Nodes theo điểm; prop bench, street light, post box, fire hydrant từ bộ CC BY.
- A Bright Game, B Natural, C Film mood: chưa chốt.
- 1 An/beanie, 2 Mây/tóc đỏ, 3 Minh/tóc nâu: chưa chốt.
- Cam SH01 góc rộng hơi cao nhìn phố, SH02 gần nhân vật. Kiểm line of sight mỗi frame QA. Chưa chọn câu chuyện chính; fixture 2 câu chỉ thử kỹ thuật.

## Nhánh reference-style (mới, chưa chốt)
Đọc 01_research/reference-analysis.md. Tải 3 UID nhà phố mới trong assets-manifest bằng fetch_assets.py; HDRI kloofendal_48d_partly_cloudy_puresky (2k); fetch_tex.py concrete_pavement_02, asphalt_02, leafy_grass; fetch_roblox bổ sung 3 áo đã ghi manifest. Chạy python 04_blender/scripts/make_window_mask.py rồi blender -b --disable-autoexec -P 04_blender/scripts/reference_sample.py -- --quality preview --label PHIEN-MOI --save. Không overwrite phiên trước.

Lệnh gộp: python -m pip install -r requirements.txt, sau đó python setup_reference.py "<thư mục ZIP gốc>" --token-file "<Sketchfab token riêng>". Tiếp đến Blender reference_sample.py theo label mới. world-only ref: reference_world_only.py xuất .blend environment có credit, không rig/face/catalog.

Rig inventory: blender -b --disable-autoexec -P 04_blender/scripts/rig_inventory.py. Smoke all 7: blender -b --disable-autoexec -P 04_blender/scripts/rig_variant.py -- --all. Chọn rig local riêng: thêm --rig Starter_Boy_Rig.blend --label boy-check. Chưa visual QA 6 biến thể ngoài Blocky.

Reference render đã đo: v5 723×1286, EEVEE 16 samples, 117.8 giây. Fixture mới --world reference --style bright: 98 frame, 6 mốc check không cảnh báo. Có --grade game/ agx; bright game theo video là default sample.
