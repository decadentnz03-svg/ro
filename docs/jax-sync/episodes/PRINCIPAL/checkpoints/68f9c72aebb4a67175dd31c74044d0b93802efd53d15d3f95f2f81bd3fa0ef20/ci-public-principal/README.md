# PRINCIPAL / SCENE01 public-only GitHub Actions compatibility recipe

This is a **fresh CI reconstruction test**, not the signed private production candidate and not a substitute for private source review. Actual current cloud R4b reference SHA256 `23106cb17b838d091e49f837f1cfcf48fd83d3622a5ab2300384923ae40fff42`; exact public-compatible numeric pose/camera/scene transform export SHA256 `f5e651653c7f62769373f2aca5ddf91d24361a3648ef2a8e83bc671b4b7c2932`. The runner's newly serialized native file and actual frame hashes may be different. Do NOT combine its frames with the established private R4b render track or treat actual runner render as automatic source fidelity PASS.

## Inputs and limits

- Existing public original native JAX donor JSON/scene and FacePanel handoff archive at `18032010thanh-stack/jaxstory@80a4d152e7f34c38513b5b0d8279552b41dc468f`, exact URLs/sizes/SHA256 in `public-inputs.json`. The user's existing public native donor is used only in temporary runner storage. FacePanel texture license not independently verified; no raw donor/Misc/native binaries redistributed as artifacts. Extract only the native existing 140 `texture.NNNN.png` files from existing upstream public archive; no custom face pixels or new body rig.
- Original Kenney Food Kit CC0 actual apple/lemon/colormap, pin `shorepine/kenney@3694c6879e487c108f55677be7dd2ca75b07cc3b`, exact SHA256/URLs in manifest, creator license source https://kenney-assets.itch.io/food-kit . Not the rejected city kit. Authored original source kitchen, clipper, tapered gum, clock and generic props via text code.
- No private source MP4/frame/audio, original uploaded media URL, credentials, API keys, private file IDs, raw modified mesh/rig/native files, or source image pixels in this recipe. Numeric source-reference SHA is metadata only. All source pose/camera/scene transform data current R4b exported with root-approved bounded CPU-only read. Synthetic Mom wardrobe original procedural base and exact literal signed integer row scalar luminance delta (equal RGB-channel numeric perturbation of our own generated garment, not any input source/FacePanel pixel) must reproduce exact own authored garment RGB hashes; otherwise the runner fails explicitly, not silently approximates or changes cast.
- Existing original source private production guard and authentic receipts remain unchanged. The compatibility runner copies only public text authoring scripts into a temporary work directory, substitutes an explicit marker `PUBLIC_CI_RECONSTRUCTION_NOT_APPROVAL` only in those ephemeral copies, never invents production approval/START/ledger and refuses any production ledger in that temporary route. The runner validates exact original body mesh/parent/pivot and all130 numeric transforms/native Misc IDs, but original source footage is absent; private QA5/root must compare actual runner frames against authorized original and complete source gate before claiming a valid production scene. A public runner render receipt is not a QA sign-off.

## Run on standard GitHub hosted Ubuntu runner

Install Blender **4.3.2**, `ffmpeg`, `fonts-dejavu-core`, Python `numpy` and `Pillow` (exact local recipe generated with Python 3.12, numpy 2.3.5, Pillow 13.0.0; wrapper validates actual RGB hashes and fails if runtime base garment differs). Use public doc checkpoint snapshot as `--payload`, and a fresh temporary directory for `--work`. T1 controls public repository dispatch and artifact policy.

```sh
python "${PAYLOAD}/ci-public-principal/prepare_and_render_public_ci.py" \
  --payload "$PAYLOAD" --work "$RUNNER_TEMP/principal-fresh-ci" \
  --output "$RUNNER_TEMP/principal-safe-output" --blender "$BLENDER_BIN" \
  --frames 0,78,100,129
```

Smoke renders four genuine source-time native runner frames for internal source QA only (not user-facing stills). Change `--frames full` only for authorized full scene render: exactly 130 actual native frames at 360x640, 60 fps, source numeric f0–129, no audio. The wrapper emits one render-only complete MP4 plus actual receipt/hash metadata. Artifact upload **only** `--output`; never upload temporary work, source donor, rebuilt cast/native .blend, raw native textures, source frame/media. For smoke, internal rendered output frames only, no user image message. No source audio/music added. After actual successful smoke, verify runner native/frame SHA, clean actual source visual/role/physical checks against private origin before any full-run release. No local cloud rendered frame is ever accepted as a GitHub runner-generated frame.

## Actual reconstruction stages

Original public-donor cast material authoring and all18 native role identities -> original cast build and two hair/wardrobe-only corrective steps -> authored special props -> separate explicit CI source scene build -> numeric camera/set/pose public-compatible R2b/R3 base -> actual final R4b numeric transform/lighting/prop/source camera override and exact full130 native rig/Misc checks -> fresh actual Blender runner render. The public-only wrapper was syntax/data validated locally; actual runner build/render and visual parity not yet observed at this checkpoint. Any dependency denial, missing public file, incorrect base synthetic garment pixel SHA or incompatible Blender runtime is a **concrete blocker**, not permission to substitute a donor or falsely sign the source gate.
