# WHOLEHOUSE — tài liệu phục hồi và đồng bộ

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
4. Giữ màu/vật liệu tự nhiên, bóng thật, cửa sổ vàng; hình/âm thanh nguồn không được đưa vào render. V1 là khớp nhịp/action/camera; V2 chỉ polish nhẹ sau khóa V1.
5. Phục hồi mới cần chứng cứ source/native/rig/assets thật và QA5 rồi root đồng ký scope; ghi START thật, lưu private backup trước render nặng. Duyệt clip cả cảnh normal/slow và toàn bộ frame/phase cùng PTS, không dựa vào vài still. Không gán lại receipt/approval của lần mất dữ liệu cho lần mới.

## Đồng bộ

Cập nhật GitHub phần tài liệu text/code sau mỗi mốc, lưu native checkpoint và nguồn/ảnh/clip riêng cho chủ sở hữu. Không đồng bộ thư mục làm việc riêng, file gốc, token, link chia sẻ, model/rig binary. Khóa T1 gốc.

**Mốc mới:** official scene START thực 12:03:08 UTC, scene1 369 frame đang dựng mới. `scene01-source-ground-camera-contact-plan.json` lưu source static landmark fit và world target của chân trước; các script scene native chỉ là mã của producer, chưa tạo thành render được duyệt. Chạy trong cây riêng có source/controller/input được chủ sở hữu cấp. `NATIVE_ASSET_INPUT_SHA256` cũng cần cấu hình.
