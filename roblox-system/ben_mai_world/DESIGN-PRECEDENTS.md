# Thiết kế dựa trên địa điểm ngoài đời — precedent, không tái tạo địa danh

Đọc và xem bản đồ gốc 29/12/2026. Bến Mai là địa hình và thị trấn tưởng tượng, tọa độ nguyên tác; không sao chép bố cục nguyên xi hay dùng ảnh làm phông. Phong cách hình vẫn game Roblox sáng, quy mô người đi bộ/camera player, không photoreal.

## Harpers Ferry, West Virginia
- [National Park Service — bản đồ topo Visitor Center → Lower Town](https://home.nps.gov/hafe/planyourvisit/upload/Visitor-Center-to-Lower-Town-trail-map.pdf), [The Point và đường tiếp cận cầu](https://www.nps.gov/places/000/the-point-harpers-ferry-lower-town.htm).
- Bản đồ thể hiện sông là trục địa lý, các đường men thềm và sườn cao, lối chuyển cao độ có tính chức năng. **Áp dụng:** bờ sông phải cắt vào terrain, cầu đặt thật vào thềm đường hai đầu; đường tới rừng theo địa hình, không xây một dãy mô hình trước phông. Đối chiếu P02/P03/P04/P06 và đồ thị zone/bridge.

## Bend, Oregon — Deschutes Riverwalk, Old Mill Reach
- [Bend Park & Recreation District — bản đồ đường dạo hai bờ, công viên và cầu](https://www.bendparksandrec.org/wp-content/uploads/2021/12/Old_Mill_Reach.pdf), [giới thiệu cụm mixed-use](https://www.bendparksandrec.org/trail/deschutes-river-trail-old-mill-reach/).
- Map cho thấy tuyến chân người sát bờ xanh liên tục, nối đường lớn qua nút cầu, có pocket của công viên và các loại mặt đường khác nhau. **Áp dụng:** vỉa hè và lối dạo riêng, bậc/dốc tiếp cận nước, cụm nghỉ, cây theo quần thể chứ không hàng đều; giữ logic đường kết nối qua cầu. Đối chiếu P01/P03/P04/P05.

## Brattleboro, Vermont — phố thương mại trên thềm sông
- [National Register of Historic Places — hồ sơ và bản đồ district, trang 7/mặt bằng cuối tài liệu](https://npgallery.nps.gov/NRHP/GetAsset/NRHP/83003225_text).
- Hồ sơ và mặt bằng cho thấy bề rộng các lô nhà khác nhau, trục phố gạch thương mại, đường nhánh, bậc địa hình xuống bờ, núi vượt phía sau. **Áp dụng:** cụm nhà với nhịp mặt tiền/chiều cao/lùi mép đường khác nhau, đường nhánh và khoảng mở; chuyển từ phố dày sang xóm nhà mái dốc trên đồi. Gạch, đá và gỗ có texture thật và recolor cục bộ; không tạo phố đơn sắc. Đối chiếu P01/P04/P05.

**Kiểm trước khi chốt:** nhìn sáu pano và route thực; ghi sự liên kết địa hình/cầu/lối dạo bằng ground-ray, vật thể và zone IDs từ Blender. Mục này là quyết định thiết kế; bằng chứng final phải lấy từ world đã render, không đánh dấu PASS chỉ bằng tài liệu này.
