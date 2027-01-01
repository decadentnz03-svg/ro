# JAX Storytime — tài liệu nguồn và phiên bản hệ thống

**Thứ tự ưu tiên hiện hành của chủ dự án (đọc trước quy tắc gốc/cast):** JAX Creative V2 được phát triển đồ họa, camera/góc/cut, blocking, vị trí/động tác và nhịp diễn trong khi giữ script, ý đồ, vai trò, nguyên nhân–kết quả và chất hài gốc; phải hiểu rõ khi tắt âm thanh, không dựa chữ giải thích. Quy tắc V2 chỉ polish của upstream/cast bên dưới là lịch sử, chỉ dùng khi được chọn riêng cho legacy. [Đặc tả Creative V2 hiện hành đã pin](https://github.com/decadentnz03-svg/ro/blob/ce567caa4b5bff49b9f16ababb87ab229fb33276/docs/jax-sync/episodes/SYSTEM/checkpoints/c505009337f0c4ea15490b774703c70bb97c30ec3c8edd00185aa3618ecbe9a8/V2-CREATIVE-PROTOCOL.md) (SHA-256 `4aea1f41f7aceda5f8d05358d63cb32d4270cb605dd793f49e304b05e265bfc7`). Dad theo yêu cầu người dùng: dùng đúng Rebo áo xám, không áp dụng biến thể áo cam nâu (burnt-orange) riêng tập từ bảng cast nếu mâu thuẫn; giữ rig gốc đã duyệt. Master prompt xuất sau phải đặt các chỉ dẫn ưu tiên này trước link cast/upstream.

Nguồn dự án gốc là `18032010thanh-stack/jaxstory`, nhánh `studio/jax-storytime`, commit cố định **80a4d152e7f34c38513b5b0d8279552b41dc468f** (tree bf04852063461d86078548147b1e9ae519247d1d). [Mở repository gốc đúng phiên bản](https://github.com/18032010thanh-stack/jaxstory/tree/80a4d152e7f34c38513b5b0d8279552b41dc468f). Quyền kết nối hiện tại đọc được nhưng **không có quyền push** vào repo này; không ghi đè main, không tìm cách vượt quyền. Branch tài liệu của chủ dự án là `decadentnz03-svg/ro` — `jax/docs-sync`.

Repository gốc vẫn công khai và có thể truy cập riêng. Liệt kê chính xác 39 tài liệu/spec/validator liên quan với commit và Git blob đã xác minh; không sao chép nguyên thư viện rig, model, texture, scene, media hoặc code/tài liệu của bên khác khi chưa xác minh quyền phân phối. Những ghi chú và script sản xuất mới do các producer lập nằm trong thư mục episodes; đây là mục lục có thể dùng để lấy **đúng phiên bản gốc** khi tái dựng.

## Quy tắc đã xác minh từ repo gốc

- Face V2 biểu cảm: `handoff/face/channels.json`, channel `misc_fx`, object `Misc`, material `MT_Misc`; binder `lab/v2/face.py`, texture step từ bộ 140 ảnh native. Không tự vẽ mặt/layer mới. Không lấy eye helper EN04 làm thay Misc-only.
- Dad dùng đúng armature 9 bone, tay/chân theo native hierarchy; Jax/R6 supporting cast dùng native joint empties. Không tạo foot/IK/hand control thay asset gốc. Giữ correct cast, hair/outfit/accessory, IDs và variant sau duyệt; không tái body theo từng góc.
- Acting index dùng source/action ID riêng, `face/gaze/cue` thông thường, không dùng trường dinner-only `face_v2` cho tập mới. Giữ validator gốc. Thời điểm lấy PTS đúng source, không copy clock 12fps hay 93 frame demo.
- [QA 14 tiêu chí + scene gate](https://github.com/decadentnz03-svg/ro/tree/66d440884e842543d8e362ef60dd3f961ea8eebc/docs/production-qa): QA5 độc lập, root release **toàn scene**; V1 lock diễn xuất/timing, V2 chỉ polish. Legacy v1.2 receipt lịch sử giữ nguyên.
- [T1 nguyên bản](https://github.com/decadentnz03-svg/ro/tree/ece786593e9c23d2058b876886e3035637c97817/maps/T1-original) đã khóa mốc ece78659, scene SHA-256 `67e4d38004c58212c52f0a462712dbf6d6ef028e54e1d714bc166599c0d20f19`; chỉ bản sao theo yêu cầu nguồn, không thay đổi nguyên bản.

## Inventory gốc (links pinned)

| Đường dẫn | Git blob SHA | Byte |
|---|---|---:|
| [`.agents/skills/jax-acting/SKILL.md`](https://github.com/18032010thanh-stack/jaxstory/blob/80a4d152e7f34c38513b5b0d8279552b41dc468f/.agents/skills/jax-acting/SKILL.md) | `2d86917a95e1aa2a34f94f36bfa6b2fd54a812ff` | 418 |
| [`ACTING_SYSTEM/ACTION_INDEX.json`](https://github.com/18032010thanh-stack/jaxstory/blob/80a4d152e7f34c38513b5b0d8279552b41dc468f/ACTING_SYSTEM/ACTION_INDEX.json) | `d8456af2fd04cedab1fe5cd8eac7220169f0f3a7` | 272128 |
| [`ACTING_SYSTEM/COVERAGE.json`](https://github.com/18032010thanh-stack/jaxstory/blob/80a4d152e7f34c38513b5b0d8279552b41dc468f/ACTING_SYSTEM/COVERAGE.json) | `de5e51fd140e1cd056acc723f2ec0c8ce0bb5a97` | 7498 |
| [`ACTING_SYSTEM/DAILY.md`](https://github.com/18032010thanh-stack/jaxstory/blob/80a4d152e7f34c38513b5b0d8279552b41dc468f/ACTING_SYSTEM/DAILY.md) | `4f5ece0d97b5957c29eee6677f7e5873b9bc6037` | 1452 |
| [`ACTING_SYSTEM/LESSONS_LEARNED.md`](https://github.com/18032010thanh-stack/jaxstory/blob/80a4d152e7f34c38513b5b0d8279552b41dc468f/ACTING_SYSTEM/LESSONS_LEARNED.md) | `ac7879970ca860ca8829e72b80f831bf7178d87e` | 3281 |
| [`ACTING_SYSTEM/PILOT.json`](https://github.com/18032010thanh-stack/jaxstory/blob/80a4d152e7f34c38513b5b0d8279552b41dc468f/ACTING_SYSTEM/PILOT.json) | `a16754150b4a806a1db3448e14e509b6c67a224b` | 4485 |
| [`ACTING_SYSTEM/SKILL.md`](https://github.com/18032010thanh-stack/jaxstory/blob/80a4d152e7f34c38513b5b0d8279552b41dc468f/ACTING_SYSTEM/SKILL.md) | `21c40ec8993c20c44d5a73cc4e3ed750981a96f0` | 4924 |
| [`ACTING_SYSTEM/sources.json`](https://github.com/18032010thanh-stack/jaxstory/blob/80a4d152e7f34c38513b5b0d8279552b41dc468f/ACTING_SYSTEM/sources.json) | `93aed287b052089f0bc0805d49d36783f5e498c8` | 74 |
| [`ACTING_SYSTEM/study.py`](https://github.com/18032010thanh-stack/jaxstory/blob/80a4d152e7f34c38513b5b0d8279552b41dc468f/ACTING_SYSTEM/study.py) | `9abc25a399ee9f243073e02461409f88c1a14f0a` | 1086 |
| [`ACTING_SYSTEM/test_gate.py`](https://github.com/18032010thanh-stack/jaxstory/blob/80a4d152e7f34c38513b5b0d8279552b41dc468f/ACTING_SYSTEM/test_gate.py) | `b1752421a3ed47ad40e1c125a7285f755de049fe` | 902 |
| [`ACTING_SYSTEM/validate_acting.py`](https://github.com/18032010thanh-stack/jaxstory/blob/80a4d152e7f34c38513b5b0d8279552b41dc468f/ACTING_SYSTEM/validate_acting.py) | `1007c755139e1c7861bf96fc47a84153f65a80bd` | 6005 |
| [`AGENTS.md`](https://github.com/18032010thanh-stack/jaxstory/blob/80a4d152e7f34c38513b5b0d8279552b41dc468f/AGENTS.md) | `c111547e3831b57eec17bfe092d7e24be580f064` | 4353 |
| [`README.md`](https://github.com/18032010thanh-stack/jaxstory/blob/80a4d152e7f34c38513b5b0d8279552b41dc468f/README.md) | `0d140237cda76a44b779ef29eff13e3f4ec5acae` | 4652 |
| [`VISUAL_REVIEW/KNOWN_FAILURES.json`](https://github.com/18032010thanh-stack/jaxstory/blob/80a4d152e7f34c38513b5b0d8279552b41dc468f/VISUAL_REVIEW/KNOWN_FAILURES.json) | `36ce5e1228a61c8b94edd2540c6d61f0c6292fa0` | 3424 |
| [`VISUAL_REVIEW/REVIEW_HISTORY.json`](https://github.com/18032010thanh-stack/jaxstory/blob/80a4d152e7f34c38513b5b0d8279552b41dc468f/VISUAL_REVIEW/REVIEW_HISTORY.json) | `60ea3a4f2525fc668dc78ea0fd25e820aa03ae5e` | 11659 |
| [`VISUAL_REVIEW/SKILL.md`](https://github.com/18032010thanh-stack/jaxstory/blob/80a4d152e7f34c38513b5b0d8279552b41dc468f/VISUAL_REVIEW/SKILL.md) | `47d4136eb99e94d81ce0ba399bd23f69033971d0` | 2966 |
| [`VISUAL_REVIEW/plans/chair-show.json`](https://github.com/18032010thanh-stack/jaxstory/blob/80a4d152e7f34c38513b5b0d8279552b41dc468f/VISUAL_REVIEW/plans/chair-show.json) | `349a385c85506e18fe8b8e43c85f43539c6e1466` | 1028 |
| [`VISUAL_REVIEW/plans/dinner-v1.json`](https://github.com/18032010thanh-stack/jaxstory/blob/80a4d152e7f34c38513b5b0d8279552b41dc468f/VISUAL_REVIEW/plans/dinner-v1.json) | `62b55fe8972e7c15133737c9b4c8e75c289ccbef` | 1389 |
| [`VISUAL_REVIEW/plans/dinner-v2.json`](https://github.com/18032010thanh-stack/jaxstory/blob/80a4d152e7f34c38513b5b0d8279552b41dc468f/VISUAL_REVIEW/plans/dinner-v2.json) | `670636830b4eef5f672829a54edfcfab83e8453d` | 1680 |
| [`VISUAL_REVIEW/plans/en04.json`](https://github.com/18032010thanh-stack/jaxstory/blob/80a4d152e7f34c38513b5b0d8279552b41dc468f/VISUAL_REVIEW/plans/en04.json) | `e7020d3a2097565a85f267b99c219a0cc3132d8f` | 2633 |
| [`VISUAL_REVIEW/plans/house.json`](https://github.com/18032010thanh-stack/jaxstory/blob/80a4d152e7f34c38513b5b0d8279552b41dc468f/VISUAL_REVIEW/plans/house.json) | `f315496867dbbadf7d3ce217b27e9b5d48803533` | 1042 |
| [`VISUAL_REVIEW/plans/pilot.json`](https://github.com/18032010thanh-stack/jaxstory/blob/80a4d152e7f34c38513b5b0d8279552b41dc468f/VISUAL_REVIEW/plans/pilot.json) | `202dc526b8a1c37ecd6486ecbaebb06a67693ac3` | 1303 |
| [`VISUAL_REVIEW/test_visual.py`](https://github.com/18032010thanh-stack/jaxstory/blob/80a4d152e7f34c38513b5b0d8279552b41dc468f/VISUAL_REVIEW/test_visual.py) | `9766b46b8af9e02e7bd530cd4e748dbcd7797040` | 3080 |
| [`VISUAL_REVIEW/validate_visual.py`](https://github.com/18032010thanh-stack/jaxstory/blob/80a4d152e7f34c38513b5b0d8279552b41dc468f/VISUAL_REVIEW/validate_visual.py) | `d45a332f53c32172bc69fcf428c21548d0bf3d74` | 5969 |
| [`docs/environment.md`](https://github.com/18032010thanh-stack/jaxstory/blob/80a4d152e7f34c38513b5b0d8279552b41dc468f/docs/environment.md) | `ae256102ff55f42512862329eba39d14f6362c3b` | 11749 |
| [`docs/plan.md`](https://github.com/18032010thanh-stack/jaxstory/blob/80a4d152e7f34c38513b5b0d8279552b41dc468f/docs/plan.md) | `a13512d4e24090a30d1d730336022748e12cea31` | 15209 |
| [`docs/storytelling.md`](https://github.com/18032010thanh-stack/jaxstory/blob/80a4d152e7f34c38513b5b0d8279552b41dc468f/docs/storytelling.md) | `6da03b9ff8d1029eb98880f0bae90524b4dbfbf6` | 7214 |
| [`en04/README.md`](https://github.com/18032010thanh-stack/jaxstory/blob/80a4d152e7f34c38513b5b0d8279552b41dc468f/en04/README.md) | `6ae4b412ddaf6799cb9b587913df84e454b29917` | 3238 |
| [`en04/test/README.md`](https://github.com/18032010thanh-stack/jaxstory/blob/80a4d152e7f34c38513b5b0d8279552b41dc468f/en04/test/README.md) | `6cadc8c352b4c34f82170c77e6ec23a2c5a386ea` | 2958 |
| [`handoff/STUDY.md`](https://github.com/18032010thanh-stack/jaxstory/blob/80a4d152e7f34c38513b5b0d8279552b41dc468f/handoff/STUDY.md) | `12ca470b27d70ecbed1282fc8cc872b2235a58e0` | 1122 |
| [`handoff/bubble/Bubble-01-ink.py`](https://github.com/18032010thanh-stack/jaxstory/blob/80a4d152e7f34c38513b5b0d8279552b41dc468f/handoff/bubble/Bubble-01-ink.py) | `f905d7f0563728aff754dc328d88635e3517278d` | 2468 |
| [`handoff/face/README.md`](https://github.com/18032010thanh-stack/jaxstory/blob/80a4d152e7f34c38513b5b0d8279552b41dc468f/handoff/face/README.md) | `32dd091a09c23cfb0d62b52381459a034a97a564` | 1836 |
| [`handoff/face/channels.json`](https://github.com/18032010thanh-stack/jaxstory/blob/80a4d152e7f34c38513b5b0d8279552b41dc468f/handoff/face/channels.json) | `0da2f1ed9a2446a3575dfdbd755061d7cbeec374` | 2165 |
| [`handoff/face/inspect_channels.py`](https://github.com/18032010thanh-stack/jaxstory/blob/80a4d152e7f34c38513b5b0d8279552b41dc468f/handoff/face/inspect_channels.py) | `9cc7bbcbcbf750f37cd306289ac399ce6b4bed8c` | 842 |
| [`handoff/source/older-notes.json`](https://github.com/18032010thanh-stack/jaxstory/blob/80a4d152e7f34c38513b5b0d8279552b41dc468f/handoff/source/older-notes.json) | `b92e75018b8bc13254a3be3daac23e758afd1a89` | 6545 |
| [`lab/README.md`](https://github.com/18032010thanh-stack/jaxstory/blob/80a4d152e7f34c38513b5b0d8279552b41dc468f/lab/README.md) | `348c33480987fb1c29cd5b19149e0d7b2c44c5d0` | 1478 |
| [`lab/chair-show/README.md`](https://github.com/18032010thanh-stack/jaxstory/blob/80a4d152e7f34c38513b5b0d8279552b41dc468f/lab/chair-show/README.md) | `e859d365ecd5e10113a226b28d69884ffadd0c50` | 1623 |
| [`lab/v2/README.md`](https://github.com/18032010thanh-stack/jaxstory/blob/80a4d152e7f34c38513b5b0d8279552b41dc468f/lab/v2/README.md) | `806f9338fc4e842e750e6b6886b6b4bff5b2ffc8` | 1522 |
| [`pilot/README.md`](https://github.com/18032010thanh-stack/jaxstory/blob/80a4d152e7f34c38513b5b0d8279552b41dc468f/pilot/README.md) | `3398aef0232c1c5473304bc31d63ae2817a8887b` | 2731 |

