# Bộ đặc tả & QA sản xuất chung — 14 cổng chính thức

Áp dụng cho cả bốn tập JAX và các tập Roblox sau. Dùng cùng hệ thống sản xuất của dự án, không thay thế native validator, rig, Face V2 hoặc luồng đặc tả đã có. Đây là 14 mục đã chốt, các chi tiết và bằng chứng được gộp vào đúng mục, không phải các vòng duyệt trùng nhau. **Chỉ báo kết quả khi có render thật**; ảnh concept, chẩn đoán rig, log hay CI kỹ thuật không phải bản dựng tập đã đạt. Root đối chiếu, tự sửa đến đạt, không giới hạn vòng.

## Điều kiện sản xuất chung (không phải cổng bổ sung)

- **Nhánh và map:** mỗi tập làm trên nhánh/workspace riêng của `18032010thanh-stack/jaxstory`, nhánh dự án `studio/jax-storytime`, ghi commit gốc thực; chỉ push khi có quyền và được chủ repo cho phép. [T1 nguyên bản](https://github.com/decadentnz03-svg/ro/tree/ece786593e9c23d2058b876886e3035637c97817/maps/T1-original) là mốc Blender 4.3.2, commit `ece786593e9c23d2058b876886e3035637c97817`, SHA-256 scene `67e4d38004c58212c52f0a462712dbf6d6ef028e54e1d714bc166599c0d20f19`. Nếu nguồn cần map này, sao chép ở nhánh tập và thêm collection/vật mới; giữ nguyên vật/map gốc, không xóa hoặc ghi đè. T1 không phải mặc định cho mọi cảnh và camera chứng minh map không phải góc quay tập.
- **Asset:** tự build thị trấn, nhà, cảnh quan, bối cảnh lớn; sofa, bàn, ghế có thể tự build. Với vật nhỏ đặc thù (ví dụ quả cam bản tự dựng không đúng mẫu), bắt buộc tìm asset free online đúng mẫu trước; chỉ khi không tìm được mới tự build, ghi ứng viên/lý do loại. Kiểm file tải thật, nguồn/tác giả/license cho đúng mục đích, credit URL và SHA-256 model; "free" không đồng nghĩa có quyền dùng. Không tải map/nhà thay công việc tự dựng, không dùng Kenney Suburban, không giấu vật chưa đạt bằng asset placeholder. Chỉnh màu vật phù hợp nguồn, ghi thay đổi và điều kiện giấy phép.
- **Nguồn/quyền riêng tư:** giữ exact MP4 do user gửi, không dùng video thay thế hoặc đoán shot nếu không mở được: BLOCKED. Nguồn, frame gốc, so sánh, âm thanh, raw rig bị giới hạn, dữ liệu cá nhân và bí mật/API key không đưa lên repo công khai. Chỉ chia sẻ đầu ra được phép. Không tải lại hay tái dựng nhạc bản quyền từ nguồn.
- **Build thực:** dùng môi trường Blender đã kiểm; tác vụ nặng có thể chạy CI/cloud được phép (đích GitHub Actions nếu user yêu cầu và có quyền); ghi nơi thực render, run/commit, file hash. Phân biệt local/native Actions và tuyệt đối không lấy ảnh mô phỏng thay render. Gate của repo chạy nguyên trạng tại entry point hiện có. Ledger/ảnh chứng minh nằm ở một thư mục private cho mỗi tập.

## 1. Soi nguồn từng frame, hiểu câu chuyện và ý đồ hài.

Mở đúng video, SHA-256, kích thước và runtime thực (`duration_seconds` hữu tỷ); xem toàn bộ, giải thích bằng lời mình ai muốn gì, khán giả biết gì khi nào, hành động nào gây ra kết quả, vì sao shot và cut cần có. Cắt và soi từng frame, đánh dấu đạo cụ, diễn viên, bố cục, pose, ánh mắt, chuyển động, biểu cảm, điểm tiếp xúc và nhịp. Không suy diễn từ lời kể khi bị che khuất.

Lấy decoded PTS thật. Ví dụ `ffprobe -v error -select_streams v:0 -show_streams -show_frames -show_entries stream=time_base,start_time,avg_frame_rate,r_frame_rate,duration:frame=best_effort_timestamp,best_effort_timestamp_time,duration_time -of json INPUT.mp4`. Manifest ghi ordinal 0-based, PTS nguyên, time base hữu tỷ, elapsed = (PTS − PTS đầu) × time base. Không ép 12 fps, offset 10 giây hoặc 93 frame của dinner demo; không rớt/lặp/nội suy frame nguồn. VFR lấy mẫu Blender ở thời gian/subframe và encode theo PTS thật. Chia shot bao phủ mọi ordinal, ID ổn định theo tập, ghi ý đồ + spec camera/action/cast/prop/ánh sáng.

Với JAX dùng source/action index riêng trong schema acting thông thường `face/gaze/cue`. Không thêm top-level `face_v2` dành riêng HM010–HM029; Misc timed data ở data tập. Khi tích hợp gộp source/action ID, regenerate coverage rồi chạy validator gốc, không sửa rule để né FAIL.

## 2. Bảng gốc | render cùng thời điểm cho từng shot, chấm riêng từng yếu tố.

Render Blender thật từng shot; ghép **Original | Render** đúng từng ordinal và source elapsed = render elapsed. Lưu frame nguyên, không crop/chỉnh mỹ thuật để che sai; ảnh của hai bên nguyên tỷ lệ khung, không lấy frame gần giống thay. Pair manifest mỗi frame; có bảng witness first/last và trước/trúng/sau mỗi critical beat, đúng timestamps. Các yếu tố được chấm riêng: camera; cast/ngoại hình; Misc/rig; pose/timing/action/cause/contact; prop/trạng thái; môi trường/ánh sáng; continuity; motion; render integrity; ý đồ & nhịp hài. Một yếu tố FAIL/chưa kiểm/chưa thấy nguồn => chưa PASS. Chi tiết các yếu tố ở mục dưới, không phải checklist khác lặp lại. So ở kích thước xem thực, không đánh giá từ log.

## 3. Bảng chuẩn nhân vật: trước/nghiêng/sau, tóc, phục trang.

Mỗi cast và từng biến thể tóc/quần áo/đồ đeo trong tập có **front / side / back** ở pose chuẩn, cùng scale, tiêu cự và điều kiện ánh sáng nhận diện, render thật từ asset tập. Kèm frame nguồn có thể quan sát và so đúng silhouette, màu, vật liệu, kiểu tóc/trang phục/phụ kiện. Mặt sau/biên không xuất hiện ở nguồn đánh dấu occluded/unknown; ảnh turnaround vẫn render từ model thực nhưng không tuyên bố khớp chi tiết chưa thấy, không bịa source. Root duyệt từng variant trước shot.

## 4. Audit dữ liệu rig, khớp, tỷ lệ, mã Misc; bố dùng model gốc.

Bố trong mẫu thay bằng **model bố hiện có của Jax** đúng version; các role khác dùng đúng asset. Diff dữ liệu native trước/sau thay appearance: bone/control name, parent/hierarchy, rest transform, scale; tóc/quần áo/material là phần appearance riêng. Không đổi cấu trúc rig, đổi tên/tạo bone, IK/feet/hands control hoặc tự di chuyển khớp ngoài control native. Dad R6 native 9 bone: Root/Torso/Head, hai Arm/Hand/Leg; cast R6 joint empties theo rig thực, nếu không có foot độc lập thì chân theo leg. Giữ kích thước/tỷ lệ người–nhà–vật hợp nguồn.

Chỉ dùng **Face V2/Misc** có sẵn: `handoff/face/channels.json` → `misc_fx` / object `Misc` / `MT_Misc`, `lab/v2/face.py` stepped binder, texture `textures/Misc/texture.NNNN.png`. Head orientation hỗ trợ gaze. Log actor/shot/frame → đúng texture ID, kiểm render actual cùng nhiều cast nếu nhiều người. Cấm layer mặt phụ, sửa pixel pupil/lid DadEyes EN04, geometry pupil/brow/mouth từ `pilot/motion.py`, vẽ mắt/mồm mới; không có texture khớp thì ghi discrepancy; dùng lựa chọn gần nhất trong catalog có sẵn sau khi root duyệt, không tự sáng tác biểu cảm. Audit bằng actual render và fingerprint dữ liệu native.

## 5. Đo camera và quỹ đạo qua điểm mốc, phối cảnh, cả cú whip/push; không co giãn nhà hay người để chữa camera.

Theo PTS nguồn, track landmark nguồn và render trong không gian ảnh chuẩn hóa x/W, y/H: mắt/đỉnh đầu, tay/chân, cạnh vật, đường tụ/phối cảnh và horizon khi nhìn thấy. So pose 2D track, độ cao camera, cỡ cảnh, góc/tiêu cự/FOV, quan hệ foreground/background, full trajectory (whip, push, zoom, pan, cut). Landmark bị che ghi occluded, không đoán điểm. Không chỉ match frame cuối; theo đường đi/tốc độ qua các frame. Không co giãn tùy ý rig, nhà, người hoặc prop để che sai góc. Tiêu chí/cỡ sai lệch căn trên shot gốc, không áp ngưỡng số tùy ý.

## 6. Kiểm vật lý: chân bám sàn, tay cầm, vật chạm/thả, trạng thái đạo cụ.

Lập contact timeline theo source PTS: actor, tay/chân cụ thể, vật, điểm bám/chạm/nhả; khi chân đặt sàn, nhấc/rời, nắm/thả, contact-release. So trước–trúng–sau. Ví dụ dép–tay đúng lúc và đúng vị trí, búa–bàn trúng mặt bàn đúng beat, điện thoại–mặt đất chạm rồi nảy/dừng đúng nguồn. Không lơ lửng, xuyên vật, chân trượt khi đặt sàn, vật tự teleport/rơi bất ngờ. Nếu nguồn có overlap có chủ ý giữ đúng ý đồ chứ không sửa cho “đẹp”; trạng thái vật và chủ/tay cầm chuyển tiếp đúng.

## 7. Bảng nhịp hài và nhân quả: chuẩn bị, tác nhân, phản ứng, hold, Misc đúng thời điểm.

Comedy beat sheet từng shot: ý định nhân vật, khán giả thấy/biết gì lúc nào, setup → reaction → hold → payoff, cue, cause/effect, ordinal/elapsed đầu-cuối. Cảnh không hài ghi tác dụng thật trong câu chuyện, không chèn trò đùa mới. Chứng minh timing của pause/reaction/Misc, không rút hoặc kéo nhịp tự ý.

Sổ causal/state toàn tập ghi ai giữ vật và tay nào, vị trí/trạng thái vật trước/sau, pose/actor có liên quan, cause/event frame → effect/response frame, Misc ID trước/sau và trạng thái đèn/công tắc (ví dụ mic bật đúng frame). Người nhận không phản ứng trước tác nhân. Liên kết state qua các shot; giữ cả mạch nhân quả và biểu cảm như nguồn.

## 8. Kiểm nội suy và tốc độ; không làm mượt xuyên cut.

Kiểm kiểu hold/snap/ease, tốc độ và tăng tốc của pose/camera/prop, source PTS keyframe và các frame xen giữa. Không oversmooth, không bỏ khoảng giữ cần cho nhịp, không thêm interpolation giữa hai camera/shot qua hard cut. Kiểm track, contact và hold để không trượt/snap ngoài ý đồ; nếu nguồn có snap/whip, giữ đúng kiểu và thời điểm đó.

## 9. Bản đồ liên tục và 3–5 frame hai bên mỗi cut.

Ghi continuity in/out: vị trí người, eye line/hướng nhìn, pose, tay/chân, người sở hữu/vị trí/trạng thái prop, ánh sáng/camera; theo dõi causal state ở mục 7. Với **mọi cut**, soi cặp Original | Render **3–5 frame trước và 3–5 frame sau** theo source PTS, riêng gaze, hands/feet, prop, pose, placement, camera, continuity. Nếu shot biên ngắn hơn 3 dùng toàn bộ frame sẵn có, ghi lý do. Cut/jump có chủ ý của nguồn cần ghi rõ; không làm mượt sai ý đồ. Lỗi ảnh hưởng continuity mở lại shot liên quan.

## 10. Xem chuyển động thật ở kích thước điện thoại, cả tắt tiếng.

Phát video so sánh đồng bộ toàn shot, tốc độ nguồn lẫn từng frame/chậm, không chỉ ảnh đẹp. Check transfer trọng lượng, lip/face, pose/rig, clipping, snap/khựng, frame rớt/lặp, timing và hành động/camera. Kiểm ở kích thước điện thoại dọc thật. Trước khi giao full render, reviewer chưa được kể trước câu chuyện xem ở cỡ điện thoại **tắt tiếng (blind)**, ghi người đó hiểu ai muốn gì, hành động/tác nhân/phản ứng và beat/payoff, so lại ý đồ nguồn. Nếu khó hiểu tìm lỗi hình/nhịp/diễn xuất, không viết caption cứu lỗi.

## 11. Thư viện chuyển động đã duyệt và sổ lỗi trước–sau.

Motion library chỉ nhận clip/action đã duyệt. Metadata: ID, source SHA, ordinal/PTS/timebase đầu-cuối, beat trước/contact/sau, actor/asset rig version & fingerprint controls, channel native, timing, contact/camera intent, actual movement witness, sai biệt và root review hash. Tái sử dụng khi rig tương thích và chính xác pose/nhịp mang ý nghĩa cảnh mới; vẫn so nguồn cảnh mới, không dùng sai cast hay arbitrary retargeting.

Error register **append-only**: ID, shot/actor/version, mức độ/loại, mô tả và nguyên nhân, ordinal/PTS; cặp **Original | Render trước sửa** và **Original | Render sau sửa** cùng chính frame gốc, thay đổi cụ thể, state OPEN/FIXED, reviewer UTC và checksum chứng cứ. Regression ghi rollback checkpoint. Không xóa lỗi hoặc coi đã sửa chỉ vì text/log; root xem lại actual before/after rồi mới ký.

## 12. Chỉ chuyển shot khi shot hiện tại đạt; khóa bản đạt, không sửa chồng lỗi.

Trình tự SPEC → CAST/MOTION → DRAFT NATIVE → PAIRED REVIEW → FIX → REVIEW AGAIN → PASS. Root ký review trên hash plan & evidence mới nhất và xác nhận mọi yếu tố của mục 2 PASS, variant/clip đã duyệt, lỗi đóng, cut sheet đủ. Chỉ chuyển sang shot sau khi shot hiện tại đạt; lỗi ở đâu sửa ở đó, không giới hạn vòng, không xuất full film chỉ vì lần đầu render xong. Model chưa hoàn thiện hay chưa hiểu nguồn là chặn, không coi kỹ thuật PASS là mỹ thuật PASS.

Giữ ID phiên bản đã chốt: rig, tóc/áo, camera, pose, timeline, map/prop, Misc, checkpoint/commit/hash. Khi regression rollback đến mốc PASS cuối, áp dụng phần sửa cô lập, mở lại shot/pair bị ảnh hưởng; không chồng vá khiến phần đã tốt hỏng. Hash đổi => review cũ hết hiệu lực. Khóa V1 sau tất cả shot, continuity, motion, errors, native gate và root review full render.

## 13. Mở trong thư mục sạch, kiểm texture/link rồi render lại.

Clean reopen .blend từ bản sao sạch bằng Blender version ghi rõ. Kiểm resource pack/resolve, không thiếu texture/font/model/link, map gốc SHA đúng điều kiện sản xuất; không sửa map gốc. Render lại key frames và so actual output reopen với phiên bản đã chốt; ghi hash, witness và cách kiểm. Không lấy cache cũ làm proof, không bàn giao khi chỉ có video mà scene không dựng lại. Gate native dự án chạy nguyên trạng.

## 14. V2 chỉ nâng đồ họa, tuyệt đối không đổi diễn xuất V1.

Giữ V1 lock (cast/hair/outfit/rig/Misc ID & timing, camera/lens/trajectory, pose/keyframes/action, thời gian/cut, prop/layout, continuity, causal state và interpolation). V2 chỉnh nhẹ chất liệu/roughness/texture, ánh sáng/đổ bóng, sampling/AA/quality để tự nhiên hơn, không đổi sự kiện, biểu cảm, camera, cast hay diễn xuất; không biến style. Bất kỳ lỗi nội dung quay lại V1 gate, lock lại rồi mới V2. Từng shot/frame so **Original | V1 | V2** cùng PTS, xem motion và mute review. Manifest bất biến V2 trích từ scene thực phải trùng V1, không dùng lại file V1 giả vờ trích V2. Ghi polish changes cụ thể và review/hash full render V2.

## Sổ chứng cứ dùng chung (biểu mẫu cho 14 mục trên)

- Sao chép [ledger.template.json](./ledger.template.json) vào workspace private của tập; [ledger.schema.json](./ledger.schema.json) (Draft 2020-12). File mẫu trống, không có video, ảnh, action hay phê duyệt giả. Mọi evidence là path tương đối dưới private episode root kèm SHA-256 byte thật.
- Review có reviewer thật, role root, UTC, verdict, basis SHA-256; không phải chữ ký mật mã và không tự tạo chữ ký root. Basis: SHA-256 UTF-8 của JSON record bỏ `review` bằng `json.dumps(record, sort_keys=True, separators=(",", ":"), ensure_ascii=False)`. Riêng shot là record gồm `plan` (shot trừ v1/v2) + proof phiên bản trừ review, V2 delivery có thêm `polish_changes`. Helper `basis(record)` định nghĩa. Không ký lại khi chưa xem chứng cứ mới.
- §1 `source.pts_manifest`: object keys `source_sha256`, `time_base` (rational), `frames` array mỗi row `ordinal`, `pts`, `elapsed` (rational). Lấy dữ liệu đúng source, không mặc định sample cadence.
- §2 `proof.pairs`: object keys `source_sha256`, `shot_id`, `version` V1/V2, `rows` array mỗi row `ordinal`, `source_pts`, `source_elapsed`, `render_elapsed`, `source` và `render` evidence `{path,sha256}`. V2 row thêm `v1` evidence đúng frame V1 đã lock. Kèm `motion_comparison`, `key_ordinals` và plan `critical_beats` (before/beat/after, cause_and_intent). Chứng minh cùng thời điểm từng cặp, không chỉnh clock giả.
- §3–4 `cast_variants` mỗi variant front/side/back/source_refs/source_visibility, asset_version, rig_fingerprint, hair_outfit, rig_proof, rig_data_diff, misc_binding_proof + review. `proof.misc_switches`: object `shot_id`, `version`, `actors`; mỗi actor row `cast_variant`, `binding: {"channel":"misc_fx","object":"Misc","material":"MT_Misc"}`, `other_expression_layers: false`, `switches` gồm `ordinal`, `texture_id` (thực dùng). Switch đầu ở đầu shot, thứ tự tăng dần, V2 log actor giữ nguyên. `native_rig_proof` là actual proof.
- §5–8 `camera_spec/action_spec/interpolation_spec`, `proof.landmark_pose_track`, `physical_contact_state`, `interpolation_witness`; track/bằng chứng theo source PTS và ghi occluded/cause/contact. `comedy`: intent, audience_sees, setup/reaction/hold/payoff dạng beat first/last/purpose (null nếu không có theo nguồn), not_applicable_reason. `delivery.causal_state_ledger`: JSON source_sha256, events; mỗi event id, cause_ordinal, effect_ordinal, held_by_before/after, hand_before/after, prop_state_before/after, misc_before/after, event_and_response. Ghi giá trị thực hoặc lý do không áp dụng; guard proof rằng effect không trước cause.
- §9 `cuts`: version, left/right shot ID, before/after ordinal arrays 3–5 mỗi phía, short_edge_reason, checks gaze/hands/feet/prop/pose/placement/camera/story_continuity, paired proof và review. §10 `motion_comparison` + `delivery.muted_phone_review` ghi nhận blind reviewer, hiểu gì. §11 `motion_library`, `issues` cùng source timing, before/after evidence và review.
- §12 `proof.status`, `checks` (tách các yếu tố §2), `version_ids` rig/hair_outfit/camera/pose/timeline/map_props/misc, `checkpoint` evidence. §13 `delivery.clean_reopen_rerender` lưu bằng chứng mở sạch, texture/link/map và render lại. §14 `v1_lock/v2_release` (delivery bao gồm scene/full render/native gate/review), invariant manifest canonical trích lại từ dữ liệu native thực: keys `timeline_pts`, `camera`, `cast_appearance`, `native_rigs`, `misc_timing`, `pose_and_actions`, `prop_and_layout`, `continuity`, `cause_state`, `interpolation`. Cùng serialize; compare V1/V2 digest. `assets` ghi provenance theo điều kiện sản xuất.

Tool tùy chọn [check_ledger.py](./check_ledger.py), Python 3.11+ và jsonschema, chỉ kiểm schema, file/hash, timestamp & coverage, thứ tự signed pass, evidence/cut/lock. Chạy:
```sh
python check_ledger.py ledger.json --mode draft
python check_ledger.py ledger.json --mode shot --shot SHOTID --version V1
python check_ledger.py ledger.json --mode v1
python check_ledger.py ledger.json --mode shot --shot SHOTID --version V2
python check_ledger.py ledger.json --mode v2
```
Gate metadata không thấy hình/pose/diễn xuất và không xác thực danh tính reviewer. Không thay thế việc mở nguồn, soi từng frame/video render, root tự duyệt và gate native; root có thể FAIL dù tool PASS.
