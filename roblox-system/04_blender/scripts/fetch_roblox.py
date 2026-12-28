"""Official Roblox free classic apparel, fetched by asset id. No purchase/login."""
import urllib.request,urllib.parse,urllib.error,json,re,sys,xml.etree.ElementTree as ET,hashlib,gzip
from pathlib import Path
from PIL import Image
ROOT=Path(__file__).resolve().parents[2];AS=ROOT/'04_blender/assets/roblox'
ITEMS={607785314:('ROBLOX Jacket','ShirtTemplate'),398633584:('Denim Jacket with White Hoodie','ShirtTemplate'),398634295:('Pastel Starburst Top with Gray Jacket','ShirtTemplate'),398633812:('Black Jeans with White Shoes','PantsTemplate'),144076760:('Dark Green Jeans','PantsTemplate'),382537569:('Black Jeans','PantsTemplate'),382538059:('Green Jersey','ShirtTemplate'),382537702:('Teal Shirt','ShirtTemplate'),398635081:('Blue Plaid Shirt','ShirtTemplate')}
def download(url):
 if not url.startswith('https://'):raise ValueError('HTTPS only')
 with urllib.request.urlopen(urllib.request.Request(url,headers={'User-Agent':'InThisTownStudio/1.0'}),timeout=30) as r:
  raw=r.read(12_000_000)
  return gzip.decompress(raw) if raw.startswith(b'\x1f\x8b') else raw
def contents(asset_id):return download('https://assetdelivery.roblox.com/v1/asset/?id='+str(asset_id))
def main():
 AS.mkdir(parents=True,exist_ok=True);manifest=[]
 for ident,(name,tag) in ITEMS.items():
  # IDs previously verified through the public catalog: creator Roblox, free, type Shirt/Pants.
  data=contents(ident)
  doc=ET.fromstring(data)
  url=doc.find('.//Content[@name="'+tag+'"]/url')
  if url is None or not url.text:raise ValueError(name+' thiếu template.')
  match=re.search(r'(?:id=|rbxassetid://)(\d+)',url.text)
  if not match:raise ValueError('Template id không rõ.')
  file=AS/f'{ident}.png'
  if not file.exists():file.write_bytes(contents(int(match.group(1))))
  with Image.open(file) as im:
   original_size=im.size
   if abs(im.width/im.height-585/559)>.008:raise ValueError(f'{ident}: tỷ lệ template sai {im.size}')
   rgba=im.convert('RGBA')
   if im.size!=(585,559):
    raw=AS/f'{ident}-original.png';raw.write_bytes(file.read_bytes());rgba=rgba.resize((585,559),Image.Resampling.LANCZOS)
   rgba.save(file,format='PNG')
  manifest.append({'id':ident,'name':name,'creator':'Roblox','catalog_url':f'https://www.roblox.com/catalog/{ident}','template_id':int(match.group(1)),'original_size':original_size,'sha256':hashlib.sha256(file.read_bytes()).hexdigest(),'rights':'Roblox asset, not CC-BY/CC0; cache locally, do not redistribute.'})
  print(name,ident,'585×559',flush=True)
 (AS/'manifest.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2))
if __name__=='__main__':
 try:main()
 except urllib.error.HTTPError as e:print('DỪNG catalog delivery HTTP',e.code,file=sys.stderr);sys.exit(2)
