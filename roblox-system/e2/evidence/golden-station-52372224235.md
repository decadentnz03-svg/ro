# Tập 2 — Ga Đèo Mây: kiểm thử môi trường, không có nhân vật

**Phạm vi:** Đoạn sân ga bỏ hoang của *Cánh cửa nhớ đường*, không phải phim thành phẩm. Không dùng lại thị trấn cũ hay ảnh/video mẫu làm đối tượng, bảng quảng cáo, texture hoặc âm thanh. Bản này đã được reviewer môi trường kiểm độc lập; người dùng ủy quyền tự chốt đúng một vòng sửa. Không có tuyên bố “giống 100%” hoặc rằng người dùng đã tự xem mọi khung.

**Dấu vết thật:** branch `roblox/episode-02-door`, [run GitHub Actions 52372224235](https://github.com/decadentnz03-svg/ro/actions/runs/52372224235), commit `1d3f7d45a6ecaf809d4fb9ca962ca4a485bf2b8c`, artifact ảnh `18083041086`. Blender EEVEE 4.3.2, log xác nhận 14 test hệ thống PASS. PNG 540×960; timeline gốc 24fps, 67 frame. Không lấy kết quả render local.

| Kiểm | Bằng chứng tại khung thử |
|---|---|
| FR-001 góc/tỷ lệ | PASS ảnh. Tầm máy đo từ mặt sàn 1,54 m, tiêu cự 26mm, ngẩng 1,36°, DOF tắt. Đường kính mặt clock 0,854m, mặt ghế cao 0,46m, mái/cột khoảng 3,51m. |
| FR-002 chiều sâu | PASS ảnh. Reviewer độc lập thấy ba lớp cả khi thu nhỏ grayscale 135×240: ghế/rãnh → đồng hồ/biển/mái → nhà ven đường/cây. Máy không nhìn từ trên cao. |
| FR-003 công dụng | PASS ảnh. Đồng hồ dừng đúng 4:20, biển cao độ, mái ke ga, vệt ghế chờ xác định địa điểm mà không cần lời hay người. Nhà xa không cạnh tranh bằng mảng cam nữa. |
| FR-004 tường/cửa/biển | PASS ảnh. Chữ `GA ĐÈO MÂY / ĐỘ CAO 840 MÉT` in phẳng, có khung/2 chân thật, xoay theo dòng người đi. Cửa gỗ sơn và ô thoáng nằm trong hốc mặt ga đã đo; không có emission kính ban ngày. |
| FR-005 đường asphalt | N/A: khung nhìn đi trên ke ga lát đá, không có nhựa đường. Không bắt mặt lát mang RGB của asphalt. |
| FR-006 thớ gỗ | PASS ảnh. Dải gỗ chụp thật xoay theo chiều dài slat, UV vật lý. Đo trên mặt gỗ, co hai pixel bỏ viền ở ảnh 270×480: HP90 .0436. Bàn gỗ trong nhà ở frame tham chiếu khác về công năng và độ bóng nên không ép bằng số. |
| FR-007 tiếp giáp | PASS ảnh. Chân ghế neo bản mã + vít, chân cột và miệng cống bám bề mặt. Khoảng lệch hình học so mặt sàn thật lần lượt 0, 0, −0,0005m. |
| FR-008 trời/nắng | PASS ảnh. HDRI thật Kloofendal, bầu trời trong ROI không lẫn mái có ΔY .0677; ROI mây tham chiếu BAO-092 ΔY .0754. Không đổi saturation/global grade để chữa nhựa. |
| FR-009 tương quan màu | PASS ảnh. Focal đồng hồ/biển có màu men, mảng nghỉ lát đá trung tính, điểm ấm là gỗ/gạch; thay riêng tường nhà xa bằng vữa thay vì bão hòa cả ảnh. |
| FR-010 nguồn/cỡ vật liệu | PASS phạm vi scout 540p đã kiểm ở 100% và cỡ điện thoại. Ga + cây + nhà thật CC BY; gỗ, cỏ, nền, trời CC0. Hàng chữ/ghế/đồng hồ/mái và phục dựng cửa được tạo mới bằng hình học; không nhận những phần này là scan. Không suy chất lượng pixel 1080p cuối từ preview. |
| FR-011 phản xạ/bóng | PASS ở đúng shot thử này; đã kiểm cả 67 frame chuyển động. Giữ mặt trời, camera và trời. Sửa riêng hốc cửa, bao gồm một fill mô phỏng bounce; nguồn sáng của A/B tổng không hoàn toàn giống nhau. Cùng hình học B: clay, albedo gỗ, rồi thêm roughness/normal. V2 clay thực sự khác ảnh màu: MAE tuyến tính .1454, các kênh RGB đầu ra MAE 36–39/255. Ngưỡng chặn nếu clay không đổi. |
| FR-012 nghiệm thu | PASS kỹ thuật cho golden, tự chốt theo ủy quyền. A/B cùng máy, ba khung thực 1/34/67 và kiểm SHA. Mốc 840m nhìn rõ ở 135×240 theo reviewer độc lập. Motion artifact 18083772101 đã được tải, giải mã đủ và nghiệm thu; không coi một CI xanh hoặc một ảnh là căn cứ duy nhất. |

**Hash SHA-256 của ba ảnh B**

- Frame 1: `1f84fe546484756fe0c0873b77d3f3e8159ed8150720ea2b0e9da5e6b1b85d98`
- Frame 34: `66082cf4a6149e73d0358fca72218dd785bbd0fc764244ec762b77cfb8ac2e8f`
- Frame 67: `e0b8183f1e0757be780ac0a438606db32202faf5d57670da9f302524627a87e6`

**Tích hợp 4 nguồn đầu vào:** In This Town cho nhịp kịch bản, quy tắc mở cảnh/địa điểm và cách chờ duyệt; Kreelux cho pipeline Blender dựng bằng Python, asset có quyền + PBR/HDRI, EEVEE dọc, từng địa điểm/3 still + movement và kiểm. Starter Rigs và HD Faces: *N/A trong phép thử không người* (không import lén rig hay PNG mặt). Hạ tầng tách lời-thời gian thật qua `e2/clock.py → align_words.align + resolve_plan.resolve` (59 câu, 747 tiếng). Cụ thể hai câu L012–013 từ 36.93125 đến 39.73202 giây, không lấy giọng/video gốc.

**Entry point:** `python e2/unpack.py` khôi phục public cache theo SHA → 14 test chung → `python e2/clock.py e2/cue` → Blender chạy `e2/golden_station.py`. Scene gọi `human_scale.scaled_station → station.station` (dùng `common.gltf/bbox/move_to/ground/camera`, `reference_world.pbr/surface`, `world.tree_scatter`), rồi `build_full.render_settings`, `lighting.look`, `animation.camera_path/mark_shots`. Không chạy renderer thay thế hay chụp lại ảnh tham khảo. Từ `golden_gate.py` + `request_gate.py`, có cả đường kiểm owner và đường ủy quyền reviewer; không ghi rằng owner đã tự xem nếu không có. Sau chỉ đạo mới, production_receipt.py kiểm cả dữ liệu PNG thật rồi mở batch riêng; kiểm 3 mốc mỗi shot từ frame native, không có vòng dựng look thứ ba.

**Quyền sử dụng:** [Train Station Nieborowice](https://sketchfab.com/3d-models/a8c64b5719564007838493cf12960f31) — Balaclava3DStudio; [Pine Tree](https://sketchfab.com/3d-models/dc3fbd9205cf4027a4455d1f415e0478) — Wenedi; [Low Poly House](https://sketchfab.com/3d-models/b28c8bb308974218900b9749afaf032f) — imsharky: [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/), scale/reset lại vật liệu và phối cảnh, gắn phụ kiện riêng. [Wood Floor](https://polyhaven.com/a/wood_floor) — Dimitrios Savva, crop một tấm gỗ, xoay cả tangent normal; [Concrete Pavement 02](https://polyhaven.com/a/concrete_pavement_02), [Leafy Grass](https://polyhaven.com/a/leafy_grass) — Charlotte Baglioni; [Kloofendal 48d](https://polyhaven.com/a/kloofendal_48d_partly_cloudy_puresky) — Greg Zaal, Jarod Guest: [CC0](https://polyhaven.com/license). Xem EP02.md/manifest cho phần còn lại.

**Giới hạn nghệ thuật:** đây là ga vắng chứ không sao chép trạm xe buýt trong phim mẫu; sàn bên phải và màu nền vẫn yên/lạnh hơn khung mẫu. Reviewer độc lập chấp nhận khác biệt này trong cảnh ga bỏ hoang theo ủy quyền mới. Không công bố video/ảnh tham chiếu riêng tư.

**Sản xuất thực:** [run 52374600953](https://github.com/decadentnz03-svg/ro/actions/runs/52374600953), commit `088c4f28c9b35c22da3d997c389a231980d0aa53`, 59 shot, 3.879 frame native 1080×1920 @24fps chia 85 lô. Đây là lịch chạy, không phải báo đã có phim. 177 ảnh kiểm tra được tách từ chính frame native; khi kết thúc cần xem và kiểm file MP4 thực. Cấu hình 4 EEVEE samples, nắng + HDRI + PBR thật, tắt raytracing/motion blur; [native benchmark](https://github.com/decadentnz03-svg/ro/actions/runs/52374051340) một frame ga 32,734s trên máy GitHub.

**Khép kiểm chuyển động**: artifact `18083772101`, MP4 `ga-deo-may-khong-nguoi.mp4`, SHA-256 `6933f0d0105262d07d66dfeaf7fea24c25a3c02a3a2bf5434f8bbbcbab56d5c1`. 67 frame H.264 riêng biệt, 270×480/24fps/2,791667 giây; đã giải mã và xem bảng cả 67 khung. Ba mốc khớp still độc lập (tương quan luma ≥.991), bước độ sáng trung bình toàn khung cực đại .00083. Theo dõi 312 mẫu biển, 91 gỗ, 208 cửa, 200 lát qua đường camera thật; không thấy flash/cắt hay clipping nghiêm trọng. Âm AAC mono, waveform so với đúng cửa sổ lời kể Piper tương quan .999, độ trễ 0 mẫu ở 8 kHz. Không dùng âm thanh hoặc frame gốc của người dùng trong asset public. **11 mục áp dụng đạt (FR-005 là N/A)** cho shot review này; không nói tất cả pixel và âm của 59 shot đã qua kiểm.
