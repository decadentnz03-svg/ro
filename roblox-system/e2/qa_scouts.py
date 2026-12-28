"""Fail when Blender timeline bindings override scouting cameras; check pixels, not PNG hashes."""
from pathlib import Path
import json,sys
from PIL import Image,ImageStat,ImageChops
p=Path(sys.argv[1]);a=[Image.open(p/(name+'.png')).convert('RGB').resize((72,128)) for name in ['03-doorway','04-ga-deo-may','05-840m']]
delta=[round(sum(ImageStat.Stat(ImageChops.difference(x,y)).mean)/3,3) for x,y in zip(a,a[1:])]
assert min(delta)>6, f'Scout images too similar in actual rendered pixels: {delta}'
(p/'scout-pixel-qa.json').write_text(json.dumps({'mean_absolute_RGB_difference_scout_pairs':delta,'threshold':6,'note':'Separate views confirmed at pixel level. Artistic approval remains manual.'},indent=2))
