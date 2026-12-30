# T1 nguyên bản · mốc D

Đây là map Blender **môi trường nguyên bản** dùng chung, không phải một tập phim hay góc máy bắt buộc. Map gồm thị trấn và 26 công trình. Bản gốc lưu trong ánh sáng ban ngày. Không có nhân vật, rig, clip mẫu hoặc âm thanh.

- [Tải file Blender nguyên bản](./T1-town-houses.blend?raw=true) · 33.676.308 byte · Blender 4.3.2
- [Xem sơ đồ toàn thị trấn](./T1-top-map.png) · [Ảnh ban ngày từ camera trên cao](./S04-aerial-houses.png) · [Ảnh chạng vạng thực từ Actions](./S06-cyan-dusk.png)
- SHA-256 của `T1-town-houses.blend`: `67e4d38004c58212c52f0a462712dbf6d6ef028e54e1d714bc166599c0d20f19`
- [Mã dựng T1 D](https://github.com/decadentnz03-svg/ro/tree/f9119fa0feef1e6b84ddeed160701deba256e6fc/roblox-system/reference_town/t1) · [Lần dựng nguồn trên Actions](https://github.com/decadentnz03-svg/ro/actions/runs/52635191829) · [Biên nhận bản dựng](./render-finish.json)

## Quy tắc cho cả bốn tập và các agent sau này

1. Dùng liên kết **commit cố định** và đối chiếu SHA-256 trước khi mở. Không ghi đè file này, không gom thay đổi của tập nào vào nhánh nguyên bản. Có thể kiểm ở thư mục này bằng `sha256sum -c SHA256SUMS`.
2. Khi tập cần bối cảnh này, tạo **nhánh riêng của tập** từ commit nguyên bản, sao chép scene sang thư mục của tập, đặt tên file mới rồi mới chỉnh sửa. Không xóa hay sửa các vật thể nguyên bản. Đồ bổ sung, phục trang, nhân vật, camera và ánh sáng dành cho tập đặt vào collection riêng của tập. Không đưa các thay đổi ấy ngược vào mốc chung.
3. Ghi commit, SHA-256 scene gốc, danh sách tài sản thêm và giấy phép vào sổ của tập. Nhân vật/rig của JAX nằm trong dự án JAX, không có trong map chung.
4. Góc máy, chuyển cảnh, nhịp, đạo cụ, trang phục và vị trí nhân vật phải căn từ **video gốc của từng tập**. Không lấy tám góc chứng minh của map làm góc quay mặc định. Không gò cảnh khác địa điểm vào thị trấn; nếu nguồn cần một bối cảnh khác, tự dựng thêm trên nhánh tập.
5. Nhà, thị trấn, bối cảnh lớn do nhóm tự dựng. Có thể tự dựng sofa, bàn, ghế. Với vật đặc thù nhỏ không tái hiện đúng, tìm asset miễn phí đúng mẫu và có giấy phép trên mạng trước; ghi nhận tìm kiếm và chỉ tự dựng nếu không tìm được.

## Nguồn môi trường và phạm vi

Kiến trúc/địa hình thuộc bản dựng của dự án. Theo hồ sơ T0/T1: ghế công viên và đèn đường Quaternius, cây đa giác tự dựng có tham khảo [Quaternius Simple Nature](https://quaternius.com/packs/simplenature.html); nguồn [đèn](https://quaternius.com/packs/modularstreets.html) và [ghế](https://poly.pizza/m/jLxjFxFRpw) ghi CC0. Ảnh bề mặt và bầu trời được đóng gói trong scene: [Asphalt 02](https://polyhaven.com/a/asphalt_02), [Leafy Grass](https://polyhaven.com/a/leafy_grass), [Kloofendal 48d Partly Cloudy Puresky](https://polyhaven.com/a/kloofendal_48d_partly_cloudy_puresky) của Poly Haven ([giấy phép CC0](https://polyhaven.com/license)). Các quyền này áp dụng cho asset được nêu, không phải tuyên bố cấp phép mới cho toàn bộ tác phẩm.

Bản này đã mở lại bằng Blender 4.3.2: 5.600 mesh, 22 camera, 118 đèn, 5 ảnh/HDRI đóng gói; không có armature, thư viện ngoài, văn bản thực thi, audio hoặc video nguồn. Ảnh chứng minh kèm theo được sao nguyên từ cùng bản dựng, không render lại.
