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
