# WHOLEHOUSE — tài liệu phục hồi và đồng bộ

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

**Mục tiêu:** dựng chính xác cảnh 1 của mẫu người dùng đã cung cấp, từ frame 0 tới 368 (369 frame, 60 fps), bảy góc máy thuộc cùng một cảnh nguyên nhân-hệ quả. Không duyệt tách shot.

- `source-semantic-partition.json`: chia nguồn 45 góc máy / 8 cảnh và mốc PTS.
- `scene01-source-action-spec.json`: 18 phase hành động thật, tay/đạo cụ, chân/trụ đất, camera và tính liên tục nhà được mang đi.
- `stable-cast-registry.json`: nhân vật, donor rig gốc, Misc, trạng thái revalidate.
- `source-asset-provenance.json`: T1 ghim commit/hash, nguồn asset nhỏ miễn phí có giấy phép, nhà/nội thất tự dựng.
- `qa-recovery-and-approval-status.json`: trạng thái thực tế, lịch sử receipt mất dữ liệu không được coi là approval mới.
- `scripts/`: mã tham khảo tái dựng từ đầu vào được phép giữ riêng. Cần đặt vào cây thư mục riêng có repo JAX ghim, mô hình và nguồn video do chủ sở hữu cấp; khai báo `AUTHORIZED_SOURCE_SHA256` và `NATIVE_CAST_INPUT_SHA256` trong môi trường riêng. Không có file nguồn hoặc binary rig/native trong GitHub này. Các script chưa được tuyên bố đã phục hồi bản native phim.

## Quy tắc chất lượng chuyển động

1. Xem toàn cảnh nguyên bản và context kế tiếp, phân tích phase trước dựng. Tách dịch chuyển camera từ world root bằng landmarks nền đất thực. Chỉ giữ nguyên identity native actor và pivot/bone, không thêm IK/điều khiển limb thay thế.
2. Chân trụ phải giữ cùng điểm tham chiếu world XY trong cả stance; đo mesh evaluated sole và raycast mặt đỡ thật, không dùng AABB minZ thay tiếp xúc, không ép pelvis/body trượt để khớp cả hai chân. Chân vung sử dụng joint gốc, root di chuyển thực tế mượt.
3. Mô hình căn nhà là **một rigid root**, bàn tay native thực sự đỡ nền, nội thất và người bên trong theo tọa độ local đúng cùng nhà; không tách façade giả. Khoảng cách ba thùng lơ lửng ban đầu là gag cố ý của nguồn; thùng dưới có tay thật đỡ.
4. Giữ màu/vật liệu tự nhiên, bóng thật, cửa sổ vàng; hình/âm thanh nguồn không được đưa vào render. V1 là khớp nhịp/action/camera. Quy tắc V2 chỉ polish là lịch sử art-only; WHOLEHOUSE thuộc JAX Creative V2, chọn đặc tả creative và selector ở đầu tài liệu, không khóa camera/pose/timing theo V1.
5. Phục hồi mới cần chứng cứ source/native/rig/assets thật và QA5 rồi root đồng ký scope; ghi START thật, lưu private backup trước render nặng. Duyệt clip cả cảnh normal/slow và toàn bộ frame/phase cùng PTS, không dựa vào vài still. Không gán lại receipt/approval của lần mất dữ liệu cho lần mới.

## Đồng bộ

Cập nhật GitHub phần tài liệu text/code sau mỗi mốc, lưu native checkpoint và nguồn/ảnh/clip riêng cho chủ sở hữu. Không đồng bộ thư mục làm việc riêng, file gốc, token, link chia sẻ, model/rig binary. Khóa T1 gốc.

**Mốc mới:** bản nháp xem diễn xuất F4b đủ 369 frame được render thực và lưu riêng, **chưa PASS**. F7 có actual scope QA5/root độc lập và START canonical 04:20:00 UTC; gait và grip side clamp cùng hộp gốc được chấp nhận ở mức hình học read-only với thay đổi staging rõ ràng. Native F7 đã lưu riêng và mở sạch thực, all66 vật lý và all369 world không đổi được kiểm; 8 anchor nguồn đã render thật và QA5/root độc lập chấp nhận hướng hình/motion (chưa phải final); đang render 58 frame bị ảnh hưởng còn thiếu và chuẩn bị proof giữ 303 frame lịch sử riêng, chưa PASS. `scene01-source-ground-camera-contact-plan.json` lưu source static landmark fit và world target của chân trước; các script scene native chỉ là mã của producer, chưa tạo thành render được duyệt. Chạy trong cây riêng có source/controller/input được chủ sở hữu cấp. `NATIVE_ASSET_INPUT_SHA256` cũng cần cấu hình.
