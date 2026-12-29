# Pine Forest native source proof — PARTIAL / NO RENDER

## Final status
Authorized scope: new landscape-only source proof, four low-resolution 270×480 camera views A, one B correction, no characters/audio/animation, and high-resolution images only if actual environment gate and visual review pass. **Stop after B; no C, no 1080p heroes.**

- Actual official source was downloaded and verified: CC0 collection by Rob Tuytel / Poly Haven and contributors. See [CREDITS.md](CREDITS.md), [source-pin.json](source-pin.json). No source ZIP or private reference files committed.
- [Direct-open test](https://github.com/decadentnz03-svg/ro/actions/runs/52468556405): downloaded original 2.746GB archive, runner shutdown during full scene open, no render.
- [Native datablock inventory](https://github.com/decadentnz03-svg/ro/actions/runs/52469043345) and [source graph/route inventory](https://github.com/decadentnz03-svg/ro/actions/runs/52469532652): **PASS source inspection**, Blender 4.3.2 safely opened original authored scene datablocks with scripts disabled. Actual `main_scene` has native terrain, path and river geometry nodes, source conifer assets, and four Montaigle ruin meshes.
- [A](https://github.com/decadentnz03-svg/ro/actions/runs/52470386740) ([receipts](proof/52470386740/)): source scene activated, native render node settings and texture repair successful; 10,284MiB resident peak. Source terrain raycast missed input-only path station due to unevaluated curve transform; stopped before PNG. No world gate or visual PASS.
- [B](https://github.com/decadentnz03-svg/ro/actions/runs/52471260674) ([receipts](proof/52471260674/)): exact source corrected path transform (matrix_basis translation [110.935417, -18.831057, 0.0], inactive input object's matrix_world translation [0,0,0]), source evaluated terrain BVH 263,169 vertices, 262,144 faces, bounds [-102.940979,-100.000015,-11.088908] to [100.000015,100.000015,6.694275] m. True source path spline 2 supports four camera stations with surface normal Z 0.952–0.980 and each eye 1.78m above measured physical ground. Fixed all 13 source camera distance GN object references to one invisible static LOD anchor; 34 artist density settings, 48 actual render branch pins, 14 native pine twig mesh bindings, 61 source twig/tree geometry LOD edits, 126 image filepath repairs backed by 98 source/derived file receipts. Source terrain/paths/river/ruins and native scene light/materials were not replaced by primitive geometry.
- B started actual P01 render in native Cycles on GitHub (`ACTUAL_NATIVE_RENDER_BEGIN`) but memory governor stopped Blender at **11,982MiB resident** during Cycles native pine geometry synchronization before any PNG completed. Runner `available 2700MiB`, process exit -15; this is an intentional guard stop, not a claimed OOM or a completed render. No PNG, no full actual `world-actual.json`, no world gate PASS, no visual style evaluation. [B memory receipt](proof/52471260674/native-run-receipt.json), [actual path/ground evidence](proof/52471260674/source-path-anchors.json), [actual log](proof/52471260674/blender.log).

## Compliance verdict
| Requirement | Result |
|---|---|
| Actual online source with exact rights, archive/scene SHA and file audit | PASS (source scope) |
| Native full scene and source geometry, no substitute town/terrain primitives | PASS (source inventory and B actual mesh) |
| Real-world precedent and connected source spline zones | Plan + measured source terrain support complete; no visual panorama verification |
| Ground-level physical camera stations | B BVH support PASS for 4 planned camera locations; no rendered view or collision-gate pass |
| Fixed world geometry / same native scene | 13 artist camera-distance links were fixed; evaluated vegetation instance invariance signature not measured because first render did not finish |
| Immutable shared world gate + collision proof pin 5017641d… | Code invoked strict gate workflow, rejected missing actual evidence; FAIL/NOT AUTHORIZED |
| Natural visual environment, style, reference match | NOT ASSESSED; there are zero completed PNGs |
| Real GitHub render | actual native render initiated; **not completed** |
| One correction after A; no C/full episode | PASS (stopped at B) |

## What is actually learned
The source-based method can load an author's full forest, preserve the scene geography, locate genuine connected stations and recover physical eye heights. It did not prove an image because the detailed artist native forest exceeds the chosen standard runner memory budget when Cycles synchronizes full pine geometry, even after genuine authored LOD and texture sampling adjustments. Official Pine Tree 01 advertises 17M triangles ([asset](https://polyhaven.com/a/pine_tree_01)); do not infer this exact count for every in-scene instance. More source-specific geometry optimization or materially larger RAM would be required for that particular package. Prefer a licensed complete game-ready native scene with authentic terrain/architecture and baked textured low-poly tree meshes over proxy tree block shapes or additional primitive world-building. No further render is authorized in this proof.
