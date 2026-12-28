# Bến Giờ · 07:17

Một thị trấn ven sông ở Việt Nam dành cho series “Ở thị trấn này…”. Mốc nhận diện là đồng hồ đứng ở **07:17** trên tháp nhà ga. Bên kia phố là bưu điện, quán Cà Phê Mai, Rạp Ánh Sao, tiệm sách; phía trước là bến đò và xe tuyến 07. Dải sông tạo lớp tiền cảnh để đặt máy, còn mái nhà và đồi xanh tạo chiều sâu. Tất cả hình học ở đây do công cụ dựng, không dùng model bên ngoài, khóa API hay nhạc.

## Mở nhanh
- **Roblox Studio** → File → Open from File → `BẮT-ĐẦU/Bến Giờ.rbxlx` trong gói bàn giao. Dùng Explorer → Workspace → Bến Giờ để chọn từng nhóm công trình. Place không có script chạy, âm thanh hay remote. Bản Studio dùng vật liệu và primitives chuẩn; ảnh mẫu được render bằng Blender nên ánh sáng/phông có thể khác Studio.
- **Blender** → Open → `BẮT-ĐẦU/Bến Giờ.blend`; chọn camera trong collection **Máy quay**. File bàn giao chỉ chứa thị trấn, không chứa nguồn rig/mặt. Dùng lệnh dưới đây để đặt người thật từ kho riêng.

## Tái dựng từ cùng một dữ liệu
```sh
python town/build_town.py
python studio.py check --scene town/ben-gio.json
python studio.py place --scene town/ben-gio.json
python studio.py render --scene town/ben-gio.json --camera toan-canh --save-scene
python studio.py render --scene town/ben-gio.json --camera goc-doc --cast
python studio.py render --scene town/ben-gio.json --camera can-nhan-vat --cast --frame 36
python -m unittest discover -s tests -v
```
Các lệnh có `--cast` cần nhập 4 ZIP trước; các lệnh khác chạy độc lập. Render tạo `output/`. Thêm `--draft` để duyệt ở 60% kích thước.

| Góc máy | Khung hình | Dùng khi |
|---|---:|---|
| toan-canh | 1440 × 900 | Duyệt bố cục cả phố, ga, sông và đò |
| goc-doc | 810 × 1440 (9:16) | Khung mở đầu shorts nhìn về tháp đồng hồ |
| can-nhan-vat | 675 × 1000 | Kiểm thử biểu cảm trên mặt nạ alpha |

Các mốc quay: `ga_truoc`, `cafe_truoc`, `ben_do`, `tram_xe`, `duong_pho`, `hero`. Không gian Blender tính mét: đường chạy theo trục X, mặt tiền nhìn về −Y, sông nằm phía −Y. Tọa độ mốc chân đã bao gồm cao độ vỉa hè. Muốn đổi bố cục bền vững, sửa `build_town.py` rồi chạy lại. Sửa trực tiếp JSON chỉ phù hợp thử nghiệm vì nó được tạo lại từ script.

**Kiểm điểm cắt.** Chạy `python studio.py render --scene town/ben-gio.json --camera goc-doc --cast --sequence --draft --frame 36 --until 37` để xem đúng hai phía của điểm cắt: từ ga ở SH01 sang nhân vật ở SH02. Bỏ hai cận để xuất cả 72 frame; đây là clip test kỹ thuật, chưa phải tập phim hoàn chỉnh.
