# Checkpoint tự đồng bộ — không mất tài liệu khi máy cloud mất

## Khi nào lưu

Mỗi producer ghi một checkpoint **ngay khi có tiến triển có nghĩa**: đổi source partition/spec, chốt cast/hair/Misc, thêm asset có provenance, native/QA proof mới, issue đã sửa, scene authorization/attempt/approval, scene hoặc V1/V2 lock. Trước khi render dài, dừng phiên hoặc đổi máy: lưu docs trước, và lưu bản native + actual witnesses riêng theo quyền chủ dự án. QA5/root giữ receipt/hashes riêng; không chuyển historical receipt sang current PASS.

1. Tạo folder staging mới chứa đầy đủ bản text hiện tại của tập; giữ file gốc. Đưa manifest của producer (`manifest.json` hoặc `inventory.json` có files/path, sha256, bytes; hoặc `MANIFEST.sha256`) liệt kê đúng tất cả file, trừ chính manifest.
2. Chạy [checkpoint_sync.py](tools/checkpoint_sync.py) ở chế độ dry-run. Nếu bất kỳ file nào ngoài loại được phép, có symlink, hostname chưa duyệt, private identifier/path, token, media/base64 bí mật hoặc SHA sai thì **BLOCKED cả snapshot**, sửa bản public-safe rồi thử lại; không bỏ im lặng file lỗi. Scanner là lớp phòng thủ, vẫn cần người duyệt audience và license.
3. Chuẩn bị snapshot bất biến, mỗi file logical path giữ nguyên; content hash định danh checkpoint và manifest. Coordinator duy nhất kiểm/gửi GitHub. Không ghi lên main, repo JAX nguồn, map T1 branch hoặc branch QA lịch sử. Không force push. Mỗi meaningful update gửi staging manifest/actual trạng thái cho coordinator, commit lên nhánh docs ngay khi kiểm xong. Không đợi kết thúc toàn phim.
4. Chỉ sửa `LATEST.json/LATEST.md` của tập sau khi snapshot mới đã được xác minh. Checkpoint cũ không xóa. Dùng canonical commit/manifest SHA để lấy lại bản đúng khi máy mất; một native backup private không thay thế bản docs, và một docs checkpoint không phải native scene.
5. Kiểm remote tree/commit/blob SHA sau upload, đối chiếu manifest, theo dõi workflow audit chỉ đọc. Nếu mạng/lỗi quyền, giữ staged package gốc và báo pending; không tuyên bố đã đồng bộ, không thử token ngoài quyền.

## Entry point

Dùng Python 3.11+ (stdlib) và staging folder text mới. Điền đường dẫn cục bộ **riêng** tại lúc chạy, không commit chúng:

```sh
python -B docs/jax-sync/tools/checkpoint_sync.py dry-run --episode PRINCIPAL --stage SAFE_DOCS
python -B docs/jax-sync/tools/checkpoint_sync.py prepare --episode PRINCIPAL --stage SAFE_DOCS --out NEW_PACKAGE
python -B docs/jax-sync/tools/checkpoint_sync.py audit --root docs/jax-sync
python -B -m unittest discover -s docs/jax-sync/tools -p 'test_*.py'
```

Nếu đã có checkout riêng clean, chính xác `decadentnz03-svg/ro`, nhánh `jax/docs-sync`, git đã xác thực qua phương thức **chính thức đã được phép**, có thể chạy một lệnh checkpoint at each meaningful update:

```sh
python -B docs/jax-sync/tools/checkpoint_sync.py publish --episode PRINCIPAL --stage SAFE_DOCS --checkout DOCS_CHECKOUT
```

Lệnh này kiểm origin/branch, fetch đối chiếu HEAD chính xác, compose fresh snapshot, audit, commit đúng scope episode, push fast-forward và kiểm remote HEAD. Không lấy/ghi token, không tự login, không force/reset. Nếu chỉ có GitHub connector được phép ghi, coordinator sử dụng output prepare + official GitHub connector để tạo blobs/tree/commit atomic, rồi verify remote. Producer không đẩy đồng thời. Repo JAX nguồn hiện read-only, không workaround.

Bản native/editable, nguồn MP4 và rendered actual witnesses có thể chứa material/rig hạn chế giấy phép; chỉ backup riêng ở vị trí đã được owner cho phép, không đưa trong package public. Script public chỉ tái tạo khi người dùng tự cung cấp input hợp pháp, không chứa dữ liệu gốc hoặc credential. Checkpoint docs và workflow audit là kiểm integrity, **không** thay QA5/root kiểm hình/motion.
