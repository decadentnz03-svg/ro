# JAX Storytime — đồng bộ tài liệu sản xuất

## Chọn phiên bản trước khi dựng hoặc duyệt (bắt buộc)

| Phạm vi | Quy tắc hiện hành |
|---|---|
| JAX Storytime V1 | Giữ đúng source PTS, camera, diễn xuất, action, nhịp, native rig/Misc, physics và các cổng QA nguồn thực. |
| **JAX Storytime Creative V2** | **Đặc tả mới thay thế V2 chỉ polish.** Được phát triển camera/góc/cut, blocking, vị trí diễn xuất và động tác native, nhịp/hold/thời điểm, vật liệu, môi trường cho rõ câu chuyện và hài hơn, giữ đúng script, ý đồ, vai trò, nguyên nhân, người/chủ đạo cụ, kết quả và punchline. Khoảng +10 giây cho cả tập (không phải mỗi cảnh, không bắt kéo dài). So theo source-event ↔ V2-event, không ép camera/pose/PTS trùng V1. |
| Roblox khác/legacy art-only V2 | Chỉ dùng khóa V1 và polish §14 nếu phạm vi dự án được chọn rõ là chế độ lịch sử này. Không áp dụng mặc định cho JAX Creative V2. |

**Cổng Creative V2:** giữ V1/source đã duyệt bất biến, source-aware QA5 + root độc lập, native rig/Misc gốc và physical contact/continuity thật, actual full silent/no-caption scene theo clock V2; cold viewer thực sự chưa biết nguồn, không đọc kịch bản/đáp án trước, raw Q1–Q7 và actual video hash, chốt câu trả lời trước khi mở expected intent. Thiếu actual full clip hoặc cold evidence → pending, không PASS. Không lấy chữ, audio hoặc nhạc để cứu hình ảnh. Chỉ sau visual đạt mới xử lý audio nguồn do chủ sở hữu cấp và được phép; không đưa nguồn/recording bảo hộ ra công khai.

- [Đặc tả Creative V2 đã chốt — pinned](https://github.com/decadentnz03-svg/ro/blob/ce567caa4b5bff49b9f16ababb87ab229fb33276/docs/jax-sync/episodes/SYSTEM/checkpoints/c505009337f0c4ea15490b774703c70bb97c30ec3c8edd00185aa3618ecbe9a8/V2-CREATIVE-PROTOCOL.md) (SHA-256 4aea1f41f7aceda5f8d05358d63cb32d4270cb605dd793f49e304b05e265bfc7). Đây là đặc tả chính thức, không phải checker visual đã PASS.
- [Checker scene-2.0 V1/legacy art-only V2 — pinned](https://github.com/decadentnz03-svg/ro/blob/79ce44f4b62958f9de93e03b11f5275e958c76b8/docs/production-qa/check_scene_ledger.py) SHA-256 d290256f8af4bba40b9e9636098268fbf86f7367b3e444c4d3703d8264c1930c; đã đối chiếu byte với cả bốn bản private hiện hành. Chế độ V2 của checker này còn khóa invariant/camera/acting/timing và không phải cổng Creative V2.
- [Remote-native V1 companion hiện hành](https://github.com/decadentnz03-svg/ro/tree/06a0c2604248fd8df895a1447ceed49ac58d6545/docs/jax-sync/episodes/SYSTEM/checkpoints/fd535bebceac3ac36f99c54c58db934b682ece3cde6ec35c993bad5f31c5d787) và [bridge prior remote → local PRINCIPAL V1](https://github.com/decadentnz03-svg/ro/tree/ce567caa4b5bff49b9f16ababb87ab229fb33276/docs/jax-sync/episodes/SYSTEM/checkpoints/c505009337f0c4ea15490b774703c70bb97c30ec3c8edd00185aa3618ecbe9a8) là tuyến V1 riêng, không thay thế Creative V2.
- [Checker Creative V2 riêng, native-local — pinned](https://github.com/decadentnz03-svg/ro/blob/803541566abdaa683fddb10a5ef8dd147eceb38e/docs/jax-sync/episodes/SYSTEM/checkpoints/51ecd53e50e4d1799705263d330cf4ddfdbd7969e5239b80b0e9eb729bb07ead/CREATIVE-V2-CHECKER.md), checker SHA-256 85651f38e06e27307d7555a8af9a706d33ef7bdf88dfc0b27051f6676423f7d7. QA5 độc lập đã kiểm cấu trúc, 11/11 synthetic test thực (FFmpeg decode test tạo màu; không phải footage/Blender/QA thật). Tuyến đầu native-local chỉ hỗ trợ Scene1 PRINCIPAL và SUPERHERO đúng phạm vi/receipt creative đã ký; WHOLEHOUSE, FIRSTWORD, các scene sau và hosted Creative V2 cần adapter riêng, không ép legacy V2/giả native. Chưa có actual Creative V2 scene final qua checker này. Thiếu full current silent clip, actual source-aware review hoặc cold viewer chưa biết nguồn thật → pending; không coi hash/metadata, technical GitHub output hay synthetic test là visual PASS.
- [Bổ sung legacy-current PRINCIPAL V2 R3, chính xác 48 frame thực hiện trước logger mới](https://github.com/decadentnz03-svg/ro/blob/a49d5bab56e6e7bd957a4de9007c06319b0cb2b2/docs/jax-sync/episodes/SYSTEM/checkpoints/2343da68662b14225344330fcb7550907851e6116550d9e22bc6caf9bb343fe2/CREATIVE-V2-CURRENT-LEGACY-BOUNDS.md) checker SHA-256 15d33b100dde62d15f5337246a719c36a7e539515486911081db3e64f6a34c21. QA5 đã kiểm kỹ thuật, 16/16 synthetic test, actual 48 raw cũ cùng đúng native/log/PTS/RGB và 12 current mới đã kiểm parser; giữ historical f*256@1/15360, canonical f*1000@1/60000, Fraction elapsed chính xác f/60. Chỉ route PRINCIPAL R3 current-native cụ thể; GPU/backend/driver và giờ process chính xác cũ chưa ghi vẫn null, dùng mốc giới hạn thật; logger mới giữ runtime/giờ exact cho batch sau. Không thay checker chính lịch sử, không mở rộng cho tập/scene/provider khác, không bịa source/cold/final.

**Nhánh chuyên tài liệu:** `jax/docs-sync` trong `decadentnz03-svg/ro`. Sau mỗi mốc có tiến triển thật, cập nhật checkpoint của tập; các checkpoint cũ không bị xóa. Repo JAX nguồn giữ nguyên, map T1 giữ nguyên. Không nhầm đây là branch phim hoặc bản native hoàn thành.

| Tập | Docs mới nhất | Checkpoint nguồn ban đầu |
|---|---|---|
| PRINCIPAL | [LATEST](episodes/PRINCIPAL/LATEST.md) | 10 scene / 37 góc; đầu 130 frame |
| SUPERHERO | [LATEST](episodes/SUPERHERO/LATEST.md) | 9 scene / 73 góc; đầu 102 frame |
| FIRSTWORD | [LATEST](episodes/FIRSTWORD/LATEST.md) | 9 scene / 44 góc; đầu 252 frame |
| WHOLEHOUSE | [LATEST](episodes/WHOLEHOUSE/LATEST.md) | 8 scene / 45 góc; đầu 369 frame |

Mỗi LATEST dẫn đến checkpoint content-addressed, chứa **toàn bộ** tài liệu gửi ở mốc đó: phân cảnh/PTS/action phase, cast/rig/Misc, vật liệu/asset provenance, lịch sử QA/native recovery, script tái dựng đã làm sạch và producer manifest. CHECKPOINT.json liệt kê file, byte, SHA-256; các mốc cũ vẫn duyệt trong `checkpoints/`.

- [Project nguồn & danh mục tài liệu pinned](SOURCE-PROJECT.md)
- [QA recovery: lịch sử khác phê duyệt hiện tại](QA-RECOVERY.md)
- [Quy trình checkpoint tự đồng bộ](SYNC-WORKFLOW.md)
- [Gói công cụ sản xuất & checker bổ sung](episodes/SYSTEM/LATEST.md) — chunk/resume, preflight, private backup, remote-native V1 và bridge provider V1 riêng; Creative V2 đi theo selector trên, không sửa V1. FIFO tùy chọn chưa áp dụng thực tế. Matrix nhiều runner đã thử nghiệm nhưng prior stitch bị chặn khi world/runtime proof khác, chỉ dùng khi checker và QA thực sự đạt.
- [14 tiêu chí + hệ thống scene gate V1/legacy (đọc selector trên trước §14)](../production-qa/README.md)
- [Map T1 nguyên bản](https://github.com/decadentnz03-svg/ro/tree/ece786593e9c23d2058b876886e3035637c97817/maps/T1-original)

Owner hiện nhận video; ảnh source/native dùng nội bộ QA. Chỉ tài liệu text công khai được duyệt; **không** nguồn/thước phim, ảnh cắt, file Blender native, rig/texture/model hạn chế giấy phép, nguồn riêng tư hay credentials. Bản sao native và actual visual witnesses tiếp tục lưu riêng theo quyền chủ dự án. Công cụ kiểm checksum không chứng minh scene đã PASS.

- [Bài học từ sản xuất thực tế: mặt đỡ native có tên, điểm chứng kiến chuyển giao và nhân quả Creative V2 khi tắt tiếng](episodes/SYSTEM/checkpoints/6c8df36ee540eb62cca8693e1f56a96f0570f02523f1e2a1c5ffc8d5be5e0fb7/ACTUAL-NAMED-PHYSICAL-SUPPORT-TRANSFER-AND-SILENT-CAUSALITY-LESSONS-20261231.md) — không suy diễn chân lơ lửng chỉ từ Z/bbox, đo mặt đỡ thật và sự kiện chuyển/release; kiểm chứng toàn cảnh V2 không chữ/âm thanh ở tốc độ thật. Bài học bổ trợ, không thay cổng QA.

- [FIRSTWORD public licensed donor gallery: immutable original recipe, exact credits and source-fit results](episodes/FIRSTWORD/checkpoints/f3731e92c28b869c5097f9cb5e8576ade7cfe05fdb5f76b46fdb262e9191ce78/SCENE02-public-donor-gallery-immutable-recipe-reference.md) — exact original four-file recipe remains accessible at its original GitHub commit, not an unmanifested copy on the ordinary docs branch. Technical donor views do not constitute scene approval.
