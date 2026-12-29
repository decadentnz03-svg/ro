# Thung lũng Bến Mai — world proof mới

**PARTIAL — đã dừng sau đúng một vòng A→B; chưa duyệt visual, không render clip hoặc hero 1080p.** Một world độc lập, không phải tập phim. Không dùng town đã bỏ hoặc cảnh EP3 cũ. Blender 4.3.2 EEVEE, chỉ môi trường; không rig/nhạc/lời kể. Cùng hệ thống: `common.gltf/move_to/ground/camera`, `reference_world.pbr`, `animation.camera_path/mark_shots` và cổng `06_qa/cinematic/world_gate.py` của hệ thống cinematic. Chỉ dùng model ngoài đời có giấy phép CC BY 4.0, PBR/HDRI CC0 có SHA. [CREDITS](CREDITS.md).

- `benmai_scene.py`: địa hình liên tục, sông uốn, cầu, hai bờ, nhà từ kit modular, cây phân tầng và đường liên kết vật lý. Không phông phẳng để diễn giả.
- `prepare.py`: phục hồi dữ liệu đã lọc, xác minh checksum từng phần; không API token trong repo.
- `render_world.py`: một scene, 6 camera panorama ở 6 zone, actual raycast projection/collision, camera route 336 frames native 24fps gồm 1 đoạn glide và 1 cut reveal có lý do.
- Test A: [GitHub Actions 52463686669](https://github.com/decadentnz03-svg/ro/actions/runs/52463686669), EEVEE kỹ thuật đạt nhưng visual không đạt. Đã thực hiện một lần sửa B, [52465575483](https://github.com/decadentnz03-svg/ro/actions/runs/52465575483): gate mới PASS nhưng visual PARTIAL. [6 ảnh và bằng chứng từ B](proof/52465575483/test/). Xem [REVIEW.md](REVIEW.md). Dừng không C và không render clip/1080 hero.
- Tham khảo layout ngoài đời: [DESIGN-PRECEDENTS](DESIGN-PRECEDENTS.md). Các map/ảnh tham khảo chỉ để nghiên cứu; không đưa pixel/map vào asset hoặc hình render.
