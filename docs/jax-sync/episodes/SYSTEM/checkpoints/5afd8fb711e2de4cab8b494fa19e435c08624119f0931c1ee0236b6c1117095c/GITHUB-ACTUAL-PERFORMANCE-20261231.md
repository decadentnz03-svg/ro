# Actual GitHub Actions timing, 2026-12-30/31 UTC

Direct authorized connector completed job logs and actual run metadata, not queue estimates or inferred customer source content. Time to first runner log is an approximate assignment/provisioning delay and includes any earlier service overhead; setup is runner-start marker through start of actual build/render step; native+first-render includes source-free reconstruction, clean reopen, first actual image render, and all associated load. First-to-last save includes per-frame work and bounded cold-load/reopen gaps, not pure compute/GPU time. Last-save through uploaded artifact includes packing, local technical verification and upload; **independent original source QA remains separate**, not included in renderer wall time. UTC timestamps trimmed to milliseconds.

| Run | Actual saves | Push→first log s | Setup s | Native+first save s | First→last actual PNG s | Last save→upload s |
|---|---:|---:|---:|---:|---:|---:|
| [52857862850](https://github.com/decadentnz03-svg/ro/actions/runs/52857862850) | 130  | 2821.538  | 45.629  | 51.374  | 1710.812  | 5.004  |
| [52856458657](https://github.com/decadentnz03-svg/ro/actions/runs/52856458657) | 102  | 3395.826  | 80.474  | 62.844  | 1487.953  | 29.745  |
| [52878194283](https://github.com/decadentnz03-svg/ro/actions/runs/52878194283) | 130  | 8.044  | 41.026  | 68.910  | 2224.072  | 6.535  |
| [52882666957](https://github.com/decadentnz03-svg/ro/actions/runs/52882666957) | 102  | 6.723  | 29.217  | 50.062  | 941.086  | 23.724  |

## Actual saved-frame windows
- Run 52857862850: first runner log 2026-12-30T23:46:59.538Z; native/render step 2026-12-30T23:47:45.167Z; first actual PNG 2026-12-30T23:48:36.541Z; ordinal 0 2026-12-30T23:48:36.541Z; last PNG 2026-12-31T00:17:07.353Z; upload complete 2026-12-31T00:17:12.357Z.
- Run 52856458657: first runner log 2026-12-30T23:46:53.826Z; native/render step 2026-12-30T23:48:14.300Z; first actual PNG 2026-12-30T23:49:17.144Z; ordinal 0 2026-12-30T23:50:37.165Z; last PNG 2026-12-31T00:14:05.097Z; upload complete 2026-12-31T00:14:34.842Z.
- Run 52878194283: first runner log 2026-12-31T01:23:36.044Z; native/render step 2026-12-31T01:24:17.070Z; first actual PNG 2026-12-31T01:25:25.980Z; ordinal 0 2026-12-31T01:25:25.980Z; last PNG 2026-12-31T02:02:30.052Z; upload complete 2026-12-31T02:02:36.587Z.
- Run 52882666957: first runner log 2026-12-31T01:58:34.723Z; native/render step 2026-12-31T01:59:03.940Z; first actual PNG 2026-12-31T01:59:54.002Z; ordinal 0 2026-12-31T01:59:54.002Z; last PNG 2026-12-31T02:15:35.088Z; upload complete 2026-12-31T02:15:58.812Z.

## Verified concurrency and interpretation
- Earlier PRINCIPAL and SUPERHERO jobs had truly overlapping saved-frame windows. SUPERHERO ordinal 0 through final save overlapped the older PRINCIPAL frame-save interval for 23m27.932s (24m47.953s if counting the separately rendered initial ordinal 77 and 59–63 witnesses as part of the same current-job window). This is actual concurrent saved-frame evidence, not just simultaneous queued state.
- New PRINCIPAL R5d first-to-last render-save interval 37m04.072s versus older PRINCIPAL 28m30.812s. New SUPERHERO R5d first-to-last 15m41.086s versus earlier SUPERHERO window 24m47.953s including early anchors. New R5d jobs also overlapped around 2m36s. Different source-compatible scene/native revision and hosted allocation/runtime; exact cause of performance changes is not established. Never extrapolate a fixed speedup or infer GPU/CPU cause without separate profiling.
- Initial queue delay was much larger on earlier jobs; subsequent jobs started in about 7–8 seconds. Use separate actual queue/setup/native/render/repack/QA measurements. Keep one coherent native lane per scene, with bounded chunks and fair cloud scheduling, and only use multi-job stitch when full current normalized world, inputs/runtime and overlap pixels all prove exact identity. Historical unsafe matrix remains blocked.
