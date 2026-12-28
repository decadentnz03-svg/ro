# G4 → production, tập 3 / Cây phấn vẽ lối thoát

Người dùng ủy quyền tự duyệt sau một vòng đối chiếu và sửa, không yêu cầu họ duyệt lại từng khung. Đây là biên bản duyệt bối cảnh/motion 1s G4, không tuyên bố 46 shot đã qua kiểm trước khi chúng render. Không có pixel/âm thanh video mẫu trong bộ công khai.

| Mục | Trạng thái cho G4 | Bằng chứng |
|---|---|---|
| FR001 Tỷ lệ camera | Đạt | 1,60 m, 29 mm, V-FOV 63,655°, DOF tắt; quầy cao 0,9 m, bạt 2,2 m. |
| FR002 Ba lớp | Đạt | Bàn gần 1,75 m; khay 2,84 m; cụm cây 12,84 m/hàng nhà xa. Đối chiếu chuyển động 24 khung. |
| FR003 Điểm bán | Đạt | Nhìn ra quầy, bánh, xe ở 135×240. Dời bảng giá dưới mặt bàn. |
| FR004 Mặt tiền/cửa | Đạt theo phạm vi | Biển hiệu phẳng, không phát sáng. Mặt tiền ngoài hậu cảnh; không suy ra chất lượng cửa nhà cận. |
| FR005 Asphalt | Không áp dụng cho quầy | Không đánh giá mặt đường bị che bằng tiêu chí crop asphalt. Đường xuất hiện ở các cảnh riêng. |
| FR006 Gỗ | Đạt theo phạm vi | Map Wood Table 1K, thớ có hướng ở góc bàn. Không mạo nhận đạt crop sàn nhà trong tư liệu khác. |
| FR007 Tiếp xúc | Đạt | Bốn vị trí tiếp đất sai số <0,001 mm, bóng chân rõ bằng mắt. |
| FR008 Bầu trời | Đạt | Có độ chuyển sắc ở trời quang; không chèn mây vì clue thoại. Không tự phát sáng kính. |
| FR009 Điều tiết chi tiết | Đạt | Đá giảm normal .32→.145, HP90 vùng đá .0254→.0132. Yếm đỏ rất êm; thớ gỗ/tán khác nhau. |
| FR010 Tài sản/màu | Đạt có giới hạn | Breadcrumbs của cart/nhà/cây CC BY, vật liệu Poly Haven CC0/SHA trong manifest, thay đổi cục bộ. G4 không cần trùng màu/địa điểm nguyên video. G4 bánh do tác giả model chứ không tải ngoài. |
| FR011 Năm lớp | Đạt | Chỉnh trực tiếp BSDF, cùng camera/geometry; RGB MAE clay/base/light/material/grade = 48.592, 5.178, 1.648, 6.643; run 52373639056. |
| FR012 Render + kiểm | Đạt theo quyền tự duyệt | Full 24 khung EEVEE native, clip 1 giây; SHA b04d490728eb104ce022b431e53094f41b0ae86d2692cb3215b51a8655d2dfcf. Triple được kiểm riêng. Không gọi là “người dùng đã xem”. |

Ảnh G4 do Blender GitHub Actions 52373264397 tạo, chuyển động 52373264436; BLENDER 4.3.2/EEVEE, PNG và MP4 thử ở 270×480. Toàn tập dùng 1080×1920 gốc, không upscale, 24fps. Chỉ đóng dấu thành phẩm sau kiểm số frame/codec/voice/caption/46 shot/138 still trong bước giao cuối.

## Nối vào hệ thống
- Tài liệu Kreelux: scene bằng code, đặt chân, tên cam, 3 khung + parallax, 24fps. Series: sắp đội hình, chuyển cảnh qua đồng hồ đọc, phong cách thị trấn Roblox. Rig/face nguồn riêng **không** dùng/trộn vào golden không người. Khi trở lại câu chuyện: armature công khai tự tạo ứng dụng bộ 13 FK; không nhận là cùng asset rig kín. Không chép ZIP, ảnh mặt, âm thanh hoặc video tham chiếu.
- Thư mục nguồn chung: 02_script/resolve_plan; 04_blender/scripts/common, reference_world, rigs, animation, build_full. Entrypoint production_cut/picture.py dùng render_episode.buildshot + chính golden/market.build_market/world. Phố, trường và vườn giữ thiết kế riêng nhưng phần world/cây/gỗ và grade thống nhất. Lều/bảng/nhà chọn thông số sắc cục bộ, không phủ LUT toàn cảnh.
- 701 từ qua timing thực của Piper VITS; có kiểm ASR phụ (không tự tuyên bố 701/701 khớp ASR). Không nhạc, không giọng/âm thanh lấy ở video. CC BY: xem episode03/CREDITS và golden/README, tài sản thật commit có bằng chứng SHA. Phiên bản vật liệu/màu phụ: giữ nguyên texture/normal/roughness/alpha; chỉ multiply một phần base color, từng nhóm asset.
