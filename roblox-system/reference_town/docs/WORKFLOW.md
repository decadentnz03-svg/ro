# REFERENCE TOWN — quy trình nhà trước, thị trấn sau

**Trạng thái: chuẩn bị / CHƯA dựng hoặc render.** Đây là nhánh mới độc lập `roblox/reference-town-production`. Không tái sử dụng các thế giới đã bị user bác: prototype cũ, Bến Mai hoặc layout gallery A/C/E/Kenney. Không copy video, location chi tiết hay mô hình/reference pixels. Dùng Blender native và GitHub Actions, khối kiến trúc do dự án tự xây theo evidence. Không claim approved trước khi kiểm thật.

## Bắt buộc đọc và áp dụng trước thiết kế
- AGENTS.md, INTEGRATION.md, COMPLIANCE.md, PROCESS.md, TOOLS.md, CREDITS.md và 01_research/reference-analysis.md của hệ thống chung; `06_qa/cinematic/README.vi.md`, world-only gate/collision canonical pin sẽ ghi lại khi chốt.
- Đối chiếu riêng 4 ZIP gốc user đã cung cấp ở private source: Kreelux `04-project-rules.txt`, `06-build-the-world.txt`, `templates/render-settings.txt`, `checklists/qa-checklist.txt`; In This Town `references/styles.md`, `world_and_light.md`, `camera_and_shots.md`, `pipeline.md`. Character/face/voice/episode-specific requirements không áp dụng phase môi trường này, không tự báo PASS.
- Reference mới nhất do user gửi và earlier refs: style researcher cung cấp frame ID/time, số đo tương đối ngôi nhà/đèn/cây/đường, palette và bố trí. Không sao chép raw pixels vào repo hay texture. Evidence frames giữ riêng trong Library, repo chỉ text đã diễn giải.

## Phase 1 — ngôi nhà hoàn chỉnh và sử dụng được
1. Chốt bảng evidence: từng ảnh/timestamp, quan sát form/roof/façade/door/window/interior/material/lighting, tỷ lệ tham chiếu người 1.85m, camera, các lựa chọn sáng tạo gốc. Phân biệt đồ vật nhìn thấy và giả định. Đọc precedent thiết kế ngoài đời phù hợp evidence; không thiết kế visual khi research pending.
2. Vẽ sơ đồ layout logic 3D: đường/entry/yard, cửa mở đúng bề rộng và không chặn lối, phòng có vách và internal walkthrough, floor/roof/ceiling thật, cửa sổ có opening, façade, bevel vừa phải, vật liệu local có texture hoặc màu đúng style chứ không phủ saturation toàn cảnh. Kiến trúc tự dựng được user cho phép; đồ décor/đồ gia dụng nhỏ source online CC BY/CC0 tải thật, không dùng primitive giả đồ. Nếu user cho phép toy prop thủ công cụ thể thì ghi exception scope; không mở rộng thành tùy ý.
3. Đèn vàng thật: vật liệu cửa kính/ô cửa phát sáng có kiểm tra white/yellow brightness, thực light nguồn trong phòng chiếu ra mặt sàn/viền/cửa, exterior wall/yard lights có nguồn sáng phù hợp; không chỉ tô màu vàng phẳng, không quá cháy/sáng toàn khung.
4. Tạo Blender source bằng Python tái dựng một lần, một house world/persistent geometry, actual IDs & local material variants. No character/rig/audio. Tạo source manifest & credit/sha cho online assets, authored geometry IDs riêng, không làm giả licensing. Chạy actual Blender structural bounds/door/ground/collision & world-only gate scope tương đương; hình front, side, interior với eye-level/third-person environment proof, FOV theo evidence, actual room/door views. 270×480 GitHub test; xem ảnh đủ, đối chiếu checklist, sửa **tối đa một vòng** nếu lỗi; 1080×1920 ảnh ưu tiên khi visual/gate đạt và user yêu cầu. Gửi ảnh thật, run ID/SHA, không dùng ảnh từ mạng làm thành phẩm. Ghi exact PASS/PARTIAL/FAIL, không phê duyệt thay user nếu chưa có ủy quyền.

## Phase 2 — thị trấn lớn, world liên tục
Chỉ bắt đầu bố trí town sau Phase 1 proof được xem và ghi outcome, theo hướng user giao. Giữ mô-đun nhà đã kiểm, tạo loại nhà/kiến trúc khác có variation phối màu/chiều cao/hình mái thực chất, không xếp bản sao thẳng đều. Layout district, liên kết đường/hẻm/path, sân vườn, landmark, nếu evidence hợp sông/cầu/đồi, lớp forest/cây polygonal faceted theo ref (không crown ball). Không blank horizon, đường không floating, không sa bàn. Không clutter/prop ngẫu nhiên: đối tượng nhỏ có công năng và asset provenance. Có top-down master plan và ground multi-view, camera collision/door access/ground/route continuity; ≥4 hướng outdoor và connected zones gate thật. Town là world một scene, các nhà có interior sử dụng được; không dựng lại scene cho mỗi góc.
Evidence & design decisions / assets manifest / code + actual CI receipts / independent visual review nằm tại `docs/`; private reference frame IDs riêng của user, không commit pixels. Mỗi phase ghi milestone gửi user qua root. Không launch full animation hoặc native episode gate khi đây chỉ là environment module.

## Phase evidence ledger
| Mốc | Yêu cầu xác minh | Trạng thái |
|---|---|---|
| H0 | User hướng nhà trước, town sau; new branch; system + source docs | SETUP; awaiting latest reference handoff |
| H1 | Reference nhà thực (timestamps, shape/color/lights/rooms/camera) + precedent | PENDING |
| H2 | Asset/author exceptions, layout plan + structural checklist before code | PENDING |
| H3 | Code nhà độc lập, geometry tests, actual GH test stills | PENDING |
| H4 | Actual visual/gate review, one correction if needed; best high-res only after proof | PENDING |
| T1 | Town geography/connected streets/district plan & licensed objects | PENDING (after H3/H4) |
| T2 | Native world build, top-down and street views, QA actual | PENDING |

## Rules of custody
Private source ZIP, rig/face/catalog/reference video and API credentials never committed. Public authored text/code, credits and license-allowed models/actual render output only; no raw source video or frames. Use direct source official HTTPS and hashes, do not obtain credentials not needed. No licensed model, actual render or gate claim based on source thumbnails.
