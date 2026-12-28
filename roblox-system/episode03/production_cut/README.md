# Render tập 3 bản production G4
1. Giải cache bằng episode03/prepare.py và episode03/golden/fetch_materials.py ở roblox-system.
2. Chạy 14 test của hệ thống; kiểm GATE.json (asset, voice, 24 frame parallax + đo 5 lớp GitHub). Các tệp riêng và bí mật không nằm trên repo.
3. Matrix chia 46 shot theo dải (tối đa 40 khung/job); mỗi dải có camera, animation và seed full scene riêng ở Blender 4.3.2 EEVEE. Bật persistent render; xuất tất cả 3.405 khung native.
4. Đóng H264 từng dải, kiểm đúng SHA từng PNG, nhịp 24 và kích thước 1080×1920; giữ lại ảnh đầu/giữa/cuối từng shot. So với mốc private theo STYLE-SPEC (không đăng ảnh so private).
5. Ghép, lồng narration tiếng Việt theo word clock/caption, kiểm âm thanh và đủ mọi khung một lần. Phim không có nhạc. Actions gửi đoạn mở đầu trước rồi mới đóng phim đủ 46 cảnh. Xem từng run tại preview/production/<run>/.
