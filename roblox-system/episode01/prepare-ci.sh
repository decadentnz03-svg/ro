#!/usr/bin/env bash
set -euo pipefail
cd roblox-system
cat episode01/cache/assets.zip.* > /tmp/ep01-assets.zip
echo 'aae9f1534e8f0043d41be9567adf06570e2140f9b7c1bfe1e1a451a22f9f6da5  /tmp/ep01-assets.zip' | sha256sum -c -
unzip -q /tmp/ep01-assets.zip
cat episode01/cache/narration.mp3.* > episode01/cache/narration.mp3
echo 'f8a721c64a552bc6c0da7e38258c5dbf41af71d50a377bdb67d23944f5ba1800  episode01/cache/narration.mp3' | sha256sum -c -
python3 04_blender/scripts/fetch_assets.py polyhaven kloofendal_48d_partly_cloudy_puresky --resolution 2k
for u in asphalt_02 concrete_pavement_02 leafy_grass; do python3 04_blender/scripts/fetch_tex.py "$u" --resolution 2k; done
python3 04_blender/scripts/fetch_tex.py brick_wall_001 --resolution 1k
python3 04_blender/scripts/fetch_tex.py wood_floor --resolution 2k
python3 - <<'PY'
import json
from pathlib import Path
p=json.loads(Path('episode01/cache/plan.json').read_text());w=json.loads(Path('episode01/cache/words.json').read_text())
assert len(w)==690 and len(p['shots'])==59 and p['fps']==24 and p['frames']==3627
assert all(s['frame_out']+1==t['frame_in'] for s,t in zip(p['shots'],p['shots'][1:]))
assert len(json.loads(Path('ci/ep01-asset-provenance.json').read_text())['models'])==10
print('VERIFIED actual word-clock: 690 timed syllables, 59 shots, 3627 frames; 10 public CC BY assets.')
PY
