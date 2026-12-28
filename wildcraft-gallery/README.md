# WildCraft3s · Ba cảnh thử WebGL

Ba khung hình 1440 × 900 từ chính bộ tạo cảnh và bộ render của [WildCraft3s](https://github.com/3rj4n/Wildcraft3s/tree/2eaa43c71cfe33105897f6dca8e00e75a55da471), tác giả 3rj4n, [giấy phép MIT](https://github.com/3rj4n/Wildcraft3s/blob/2eaa43c71cfe33105897f6dca8e00e75a55da471/LICENSE). Không dùng hình AI, API key, nội dung tải lên hay nhạc. Chỉ vị trí camera, thời điểm và seed do pipeline chọn.

| Ảnh | Preset |
| --- | --- |
| [Đại lộ](renders/01-town-avenue.png) | city |
| [Quảng trường Obby](renders/02-obby-plaza.png) | roblox_obby |
| [Thung lũng hoàng hôn](renders/03-sunset-valley.png) | voxel_sunset_valley |

CI chạy khi mã trong thư mục này hoặc workflow thay đổi trên nhánh `wildcraft-render-gallery`. GitHub Actions tải mã nguồn upstream đúng commit, render bằng Chrome/SwiftShader và xuất artifact. Mỗi ảnh được kiểm tra kích thước, số màu, số đối tượng/tam giác và SHA-256. Job đăng ảnh chỉ chạy sau khi render thành công. Có thể xem thông số từng ảnh ở [manifest](renders/manifest.json).

### Chạy lại cục bộ

Clone WildCraft3s, checkout commit đã ghim, rồi:

```sh
cd wildcraft-gallery
npm ci --ignore-scripts
CHROME_BIN=/usr/bin/google-chrome node render.mjs /path/to/Wildcraft3s ./renders
```

Cần Node 22+, Chrome/Chromium hỗ trợ WebGL2. Hệ thống không mở cổng ra Internet.
