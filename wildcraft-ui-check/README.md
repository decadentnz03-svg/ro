# Kiểm chứng dùng ứng dụng WildCraft3s gốc
       
## Đối chiếu tài liệu upstream
       
- [README.md](https://github.com/3rj4n/Wildcraft3s/blob/2eaa43c71cfe33105897f6dca8e00e75a55da471/README.md) / giấy phép MIT; ghim đúng commit có README, các asset procedural và preset.
- Lần đầu `wildcraft-gallery` không dùng giao diện React; nó chạy bộ dựng gốc `SceneEngine` trực tiếp, gọi `createSceneFromPreset`. Ba PNG là render thật, nhưng không phải ảnh chụp giao diện app.
- GitHub Actions đã thử cài dependencies của upstream bằng npm đúng README nhưng gặp ERESOLVE: Vite 8.4.6 muốn esbuild ^0.27/0.28, package.json yêu cầu ^0.25.0. [Log lỗi gốc](https://github.com/decadentnz03-svg/ro/actions/runs/52342702072). Lần thành công dùng `bun install --frozen-lockfile` với chính `bun.lock` upstream, không sửa file source/dependency. Sau đó chạy lệnh `npm run dev` đúng hướng dẫn, mở localhost:3000, vào tab Worlds trong giao diện React gốc và bấm ba preset. MCP `initialize`, `tools/list`, `export_scene_spec`, `set_camera_keyframe` dùng endpoint gốc /mcp và SSE. Script không import bộ dựng, không sửa source, không dùng hình bên ngoài (chặn request của trình duyệt ra ngoài localhost).
- Cinema Mode được bật từ nút của app. App gốc hỗ trợ xuất WebM, không có nút xuất PNG riêng; yêu cầu chỉ là ảnh tĩnh nên lấy PNG thẳng từ canvas mà ứng dụng thực đang render. Không tự vẽ thêm.
- Với mỗi preset có PNG gốc từ canvas, PNG ảnh giao diện chỉnh sửa, và JSON scene xuất MCP. Kiểm kích thước 1440×900, số đối tượng, màu, hash. Manifest và log Actions là bằng chứng.
- `npm run lint` và `npm run build` được kiểm riêng, kết quả trong log và `upstream-checks.txt`. Run thành công [#3](https://github.com/decadentnz03-svg/ro/actions/runs/52343026809): cả lint và build exit 0; app dev hoạt động, MCP v1.1.0 có 11 tool, mỗi preset có một viewport kết nối SSE. Kiểm tra lại 6 PNG khớp hash, 3 JSON đúng preset và object count. Các chức năng không cần cho ảnh tĩnh (GLB/WebM, keyframe chuyển động, Claude Desktop) không có tuyên bố đã test; không cần API key/Claude.
       
[Thư mục kết quả](results/) · [Workflow](../.github/workflows/wildcraft-ui-proof.yml).
