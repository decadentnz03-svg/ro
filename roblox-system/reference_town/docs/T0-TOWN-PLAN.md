# T0 — world infrastructure first (phê duyệt phạm vi mới của chủ dự án)
**Không build nhà/nội thất ở T0; H01 A lưu riêng, không render H01 B.** Gate canonical `65bafae965fd535e98daf0b8eff945e5c0ad9d0b`. Cảnh Blender 4.3.2 thật, no audio/rig, nguyên tác. Đọc WORLD-SPEC v1 (57 shot world, 19 W-ID), kiểm f2799/f2853/f2922 trong kho private; không publish footage/ảnh gốc.

## Layout dự kiến (m; không phải tọa độ video)
+X hướng đông; +Y rừng và núi. Core ~400×300, địa hình quay liền ~640×560, hinterland terrain tới 1.5km. Main road east-west, 2 lane 3.6m, dashed yellow, vỉa 1.8m/curb .15, hai side roads + vòng nối. Vùng lots cỏ thoáng có driveway, không placeholder mảng nhà/box. Park bên nam có walk loops, lawn, cây bóng mát, ghế/lamp nguồn thật hoạt động; channel phía đông nối khu lake cong và đảo, 2 cầu chức năng + vòng footbridge. Greenbelt/woodland tiếp giáp canal → conifers dày chân đồi → rocky/snow ridge kéo ngang, không 3 núi cone. World mesh liên tục, không nền trống hoặc patchwork hill. 
- Nguồn đô thị: [VTA Residential Street](https://www.vta.gov/cdt/street-design-home-page/residential-street): road size, furniture/planting zone và sidewalk pedestrian continuity; áp vào main/side routes, lamps/tree offset, driveway access. Không copy map.
- Nguồn park: [NParks Bishan-Ang Mo Kio Park](https://www.nparks.gov.sg/visit/parks/park-detail/bishan-ang-mo-kio-park), [naturalised river](https://www.nparks.gov.sg/visit/parks/bishan-ang-mo-kio-park/special-features): đường meander với grassy banks, lawn open, cầu và tuyến walk; áp vào channel/lake, bridge deck/path connection, park lawn.
- Nguồn geography: [NPS Yosemite plants](https://www.nps.gov/yose/learn/nature/plants.htm), [NPS Olympic subalpine forest](https://www.nps.gov/olym/learn/nature/subalpine-forests.htm): transition broadleaf/lower woods → montane pine → snow/treeline; áp vào fore/mid/far terrain/ridge/tree clusters, không copy ảnh.

## T0 execution checklist
- [ ] W00 source guide / W01 world original topology + zone/route dimensions + terrain continuity.
- [ ] W02 every physical geometry inventory, exact download/hash/source import & credits; **no Kenney City Kit Suburban / A / C / E**. Props/bench/lamp real model; trees original faceted variants from actual downloaded reference tree. Terrain/path/bridge structure only authored. No source scene copying.
- [ ] W09 roads actual 7.2m width, center stripes, curb and sidewalk connected, lot access; no empty plinth.
- [ ] W10 park lawn and route + functional seating/lighting. Playground detailed physical props reserved; don't mislabel placeholders as assets.
- [ ] W11 broadleaf faceted silhouette/layered pines, forest density with natural spacing; no round-sphere canopy.
- [ ] W12 verified licensed terrain/asphalt maps coherent color/texture. W13 contiguous three depth layers, hills/snow ridges far; W14 connected water & physically crossable bridges/footbridge; W15 day sky gradient + real warm street lamps night.
- [ ] W16 actual panorama cameras low street / reverse / park, canal bridge, island / wooded trail / aerial / topdown, no collision/DOF tiny model. Native GH still proof, actual mesh source and world gate, W-ID audit. Art FAIL is not visual approval. Only one targeted correction B if needed, no animatic or film.
- W03–W08 house/interior deferred by owner. W17 motion/story deferred; W18 report actual scope without claiming full episode authorization.

## Owner review rule (latest)
Read the exact original corresponding frame before design and after render, not only spec/checklist. Private A/B same vertical aspect/crop: f2772 46.20s → park ground; f2799 46.65s → aerial avenue; f2853 47.55s → forest aerial; f2922 48.70s → water/island. Report visual difference; never publish the private frames. Keep contrast bright but soft; do not self-emit surfaces or blow out white, no invented hard furniture count. If owner requests materials/light only preserve geometry/objects/cameras; ASK before substantial ambiguous changes. No expansion into H01/kitchen or unrelated project.

### Actual source assets for T0
- Quaternius CC0 Streetlight_Single.fbx; Tree1.fbx + Tree4.fbx reference originals (prior H01 exact public source bytes and license metadata in assets/source_manifest.json, same verified SHA). Actual independent clean imports; lamp mesh transform/recolor, original angular crown geometry for trees with explicit inspiration binding.
- [Bench by Quaternius](https://poly.pizza/m/jLxjFxFRpw), CC0 model GLB, raw pinned SHA256 `9e923fef29388cca35f8eb473e95bc5ef32fea733682e9e54b6b944e3c055204`, actual original download https://static.poly.pizza/1361c268-20f7-4e73-a931-ce434c6b503e.glb ; geometry unchanged, object transform only. An alternative Bench GLB requiring unsupported meshopt was rejected before use, no procedural replacement.
- [Leafy grass](https://polyhaven.com/a/leafy_grass) Charlotte Baglioni CC0; [Asphalt 02](https://polyhaven.com/a/asphalt_02) Rob Tuytel CC0; [Kloofendal pure sky](https://polyhaven.com/a/kloofendal_48d_partly_cloudy_puresky) Greg Zaal/Jarod Guest CC0. Exact actual hashes in existing texture_manifest.json; T0 local material map and exposure adjustments only.
- No user footage, token, rig/raw private inputs, rejected map, or protected music.
