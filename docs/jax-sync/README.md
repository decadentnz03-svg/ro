# JAX Storytime — đồng bộ tài liệu sản xuất

**Nhánh chuyên tài liệu:** `jax/docs-sync` trong `decadentnz03-svg/ro`. Sau mỗi mốc có tiến triển thật, cập nhật checkpoint của tập; các checkpoint cũ không bị xóa. Repo JAX nguồn giữ nguyên, map T1 giữ nguyên. Không nhầm đây là branch phim hoặc bản native hoàn thành.

| Tập | Docs mới nhất | Checkpoint nguồn ban đầu |
|---|---|---|
| PRINCIPAL | [LATEST](episodes/PRINCIPAL/LATEST.md) | 10 scene / 37 góc; đầu 130 frame |
| SUPERHERO | [LATEST](episodes/SUPERHERO/LATEST.md) | 9 scene / 73 góc; đầu 102 frame |
| FIRSTWORD | [LATEST](episodes/FIRSTWORD/LATEST.md) | 9 scene / 44 góc; đầu 252 frame |
| WHOLEHOUSE | [LATEST](episodes/WHOLEHOUSE/LATEST.md) | 8 scene / 45 góc; đầu 369 frame |

Mỗi LATEST dẫn đến checkpoint content-addressed, chứa **toàn bộ** tài liệu gửi ở mốc đó: phân cảnh/PTS/action phase, cast/rig/Misc, vật liệu/asset provenance, lịch sử QA/native recovery, script tái dựng đã làm sạch và producer manifest. CHECKPOINT.json liệt kê file, byte, SHA-256; các mốc cũ vẫn duyệt trong `checkpoints/`.

- [Project nguồn & danh mục tài liệu pinned](SOURCE-PROJECT.md)
- [QA recovery: lịch sử khác phê duyệt hiện tại](QA-RECOVERY.md)
- [Quy trình checkpoint tự đồng bộ](SYNC-WORKFLOW.md)
- [Gói tăng tốc sản xuất tùy chọn](episodes/SYSTEM/LATEST.md) — chunk/resume, preflight, private backup và remote-native attestation Scene1 tách biệt (không thay đổi gate local), đặc tả V2 sáng tạo mới (chỉ plan, không sửa V1), và FIFO tùy chọn (chưa áp dụng thực tế), matrix nhiều runner tương lai (thử nghiệm thiết kế chưa dispatch).
- [14 tiêu chí + hệ thống scene gate](../production-qa/README.md)
- [Map T1 nguyên bản](https://github.com/decadentnz03-svg/ro/tree/ece786593e9c23d2058b876886e3035637c97817/maps/T1-original)

Owner hiện nhận video; ảnh source/native dùng nội bộ QA. Chỉ tài liệu text công khai được duyệt; **không** nguồn/thước phim, ảnh cắt, file Blender native, rig/texture/model hạn chế giấy phép, nguồn riêng tư hay credentials. Bản sao native và actual visual witnesses tiếp tục lưu riêng theo quyền chủ dự án. Công cụ kiểm checksum không chứng minh scene đã PASS.
