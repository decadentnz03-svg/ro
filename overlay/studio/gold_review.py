"""Owner colour review only. No movie export or subsequent job."""
from pathlib import Path
import os
import stage
from PIL import Image
from episodes.ep11v5_light import shot_id
import render11v4 as movie

keys=(6,30,46,58,78,114,165,190,208,234,270)
if os.environ.get('GITHUB_ACTIONS')!='true':
    raise RuntimeError('GitHub Actions only')
assert len(set(keys))==11 and set(map(shot_id,keys))==set(range(10))
stage.select_cast('jax20_ai1')
movie.setup(1080)
folder=Path('../stills')
folder.mkdir(exist_ok=False)
for n,f in enumerate(keys,1):
    pixels=movie.frame(f)
    assert pixels.shape==(1920,1080,3) and pixels.std()>12
    path=folder/f'{n:02d}_t{f/30:05.2f}s_f{f:03d}.png'
    Image.fromarray(pixels).save(path,compress_level=3)
    print(path)
assert len(list(folder.glob('*.png')))==11
