# PRINCIPAL — hồ sơ sản xuất phục hồi (V1)
Phim Everyone thinks I'm the principal's SON. Nguồn chính xác do chủ dự án cung cấp riêng: 1080×1920, 60 fps, 2352 frame, 39.2 giây. Bản nguồn và ảnh frame không đưa lên GitHub public.

## Trạng thái khôi phục hiện tại
- Mất môi trường cloud sau lần thử D của cảnh 01. D thực sự render 5 frame 52/72/78/79/100 trước sự cố, chưa render đủ 130, chưa duyệt cảnh. Không bịa receipt cũ.
- Mở mới từ đúng nguồn và repo gốc, xác minh PTS, 10 cảnh ngữ nghĩa/37 góc máy; scene01 f0–129 với f130–173 context. Exact source context RGB/pixel binding kiểm đủ 174 frame và clip 60/15fps tắt tiếng. Không lấy nhạc/âm thanh nguồn.
- Cast preflight 18 variant (16 nhân vật, hai trạng thái tóc Jax và balo bully), native R6/FacePanel Misc nguyên bản. R1 actual 3 hướng bị lỗi da trắng phần ngoài mặt; R2 actual 3 hướng sửa lỗi, đang chờ review độc lập. Một số tóc nguồn còn được cân nhắc sửa cụ thể trước ký.
- Hai đạo cụ đặc thù có model 3D preflight: tông đơ đen 12 mesh trong đó 8 răng bạc, kẹo cao su hồng 3 phần lồi và curve 5 điểm tách độc lập. Đã tra nguồn miễn phí trước khi tự dựng. Chưa sản xuất lại scene.
- Backup private các checkpoint native đã tạo; không đưa binary hạn chế giấy phép hay link lưu trữ riêng lên public. Các script public chỉ là quy trình/cấu hình tái tạo dựa trên asset chủ dự án có quyền sử dụng, không chứa dữ liệu rig/texture gốc.

Canonical repo pin: https://github.com/18032010thanh-stack/jaxstory/tree/80a4d152e7f34c38513b5b0d8279552b41dc468f
Canonical scene QA system: https://github.com/decadentnz03-svg/ro/tree/66d440884e842543d8e362ef60dd3f961ea8eebc/docs/production-qa
Approved cast reference (appearance only, not packed native assets): https://github.com/18032010thanh-stack/jaxstory/tree/studio/storytime-approved-cast-20261230/approved-cast-20261230

Chỉ duyệt cả cảnh theo ngữ nghĩa, không duyệt riêng từng góc. Cảnh 01 thực hiện sau khi QA5/root ký mới toàn bộ cast, global preflight và scoped scene BUILD. V1 phải đạt đúng ý đồ nguồn, hành động, camera, biểu cảm/vóc dáng ổn định, đủ toàn bộ frame; V2 chỉ polish hình ảnh tự nhiên, không thay acting/camera/Misc.
