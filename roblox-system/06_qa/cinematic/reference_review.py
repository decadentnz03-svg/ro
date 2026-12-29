"""Private, exact-frame comparison evidence. Never upload the source frames or pair sheet.

CI can bind actual rendered pixels and validate the receipt; it cannot attest that a
human opened private imagery it cannot access. Keep those bytes in the private workspace.
"""
import argparse,hashlib,json,pathlib,re,subprocess
from gate import sha,text,write
HEX=re.compile(r'[0-9a-f]{64}')
REFERENCE_FIELDS=('camera','composition','exposure','material_and_palette','readability')
REVIEW_VERSION='cinematic-review/2'

def valid_hash(v):
 return isinstance(v,str) and bool(HEX.fullmatch(v)) and v!='0'*64

def scope_template():
 return {'decision':'pending','approved_changes':'','unchanged_items':'','authority_basis':''}

def pair_template():
 return {'reference_id':'','source_video_sha256':'','source_frame':None,'source_time_ms':None,'source_size':[],
         'before_source_rgb_sha256':'','after_source_rgb_sha256':'','render_frame':None,'render_size':[],
         'render_frame_rgb_sha256':'','render_media_sha256':'','private_comparison_sha256':'',
         'before_observation':'','observations':{k:'' for k in REFERENCE_FIELDS},'decision':'pending'}

def verify_scope(review,r):
 s=review.get('change_scope',{})
 if not isinstance(s,dict) or s.get('decision') not in ('explicitly_authorized','clarified_before_edit','unchanged') or any(not text(s.get(k)) for k in ('approved_changes','unchanged_items','authority_basis')):
  r.bad('REVIEW_SCOPE','review','record exact authorized change and unchanged baseline; clarify ambiguity before materially changing approved designs')

def verify_pairs(place,pairs,render_hashes,allowed,render_media_sha,render_size,r):
 """A receipt identifies real private source and actual matching render bytes per view.
 A named PASS, filename, or shot reference alone is not a comparison."""
 if not isinstance(pairs,list) or not pairs:
  r.bad('REFERENCE_COMPARISON',place,'at least one actual matching private source frame and reviewed render per place; include all user-named timecodes');return
 seen=set()
 for p in pairs:
  if not isinstance(p,dict):
   r.bad('REFERENCE_COMPARISON',place,'invalid matched view receipt');continue
  f=p.get('render_frame');ref=p.get('source_frame');ts=p.get('source_time_ms');sz=p.get('source_size');after=p.get('after_source_rgb_sha256')
  label=(p.get('reference_id'),ref,f)
  valid_size=isinstance(sz,list) and len(sz)==2 and all(type(q)==int and q>0 for q in sz)
  aspect_ok=valid_size and sz[0]*render_size[1]==sz[1]*render_size[0] and p.get('render_size')==list(render_size)
  actual=(type(f)==int and f in allowed and valid_hash(render_hashes.get(str(f))) and p.get('render_frame_rgb_sha256')==render_hashes.get(str(f)) and p.get('render_media_sha256')==render_media_sha and valid_hash(render_media_sha))
  original=(text(p.get('reference_id')) and type(ref)==int and ref>0 and type(ts)==int and ts>=0 and valid_hash(p.get('source_video_sha256')) and valid_hash(after) and after==p.get('before_source_rgb_sha256'))
  observations=p.get('observations')
  observed=(meaningful_note(p.get('before_observation')) and isinstance(observations,dict) and all(meaningful_note(observations.get(k)) for k in REFERENCE_FIELDS))
  if not (aspect_ok and actual and original and observed and valid_hash(p.get('private_comparison_sha256')) and p.get('decision')=='pass'):
   r.bad('REFERENCE_COMPARISON',place,'matched original time/frame/video+RGB hashes before/after, actual same-aspect render frame/media hash, private A/B image hash and specific visual observations required')
  if label in seen:r.bad('REFERENCE_COMPARISON',place,'duplicate comparison does not establish another view')
  seen.add(label)

def get_frame(path,number):
 """Decode the exact (one-based) frame of an original. Actual timestamp, not f/fps guess."""
 from PIL import Image
 if type(number)!=int or number<1:raise ValueError('source/render frame must be one-based')
 q=json.loads(subprocess.check_output(['ffprobe','-v','error','-select_streams','v:0','-show_streams','-show_frames','-show_entries','stream=width,height:frame=best_effort_timestamp_time','-of','json',str(path)]))
 s=q['streams'][0];size=(int(s['width']),int(s['height']));rows=q['frames']
 if number>len(rows):raise ValueError('requested frame outside actual video')
 ts=round(float(rows[number-1]['best_effort_timestamp_time'])*1000)
 raw=subprocess.check_output(['ffmpeg','-nostdin','-v','error','-i',str(path),'-an','-vf',f"select=eq(n\\,{number-1}),scale={size[0]}:{size[1]}:flags=area",'-frames:v','1','-pix_fmt','rgb24','-f','rawvideo','-'])
 if len(raw)!=size[0]*size[1]*3:raise ValueError('failed to decode exact RGB frame')
 return Image.frombytes('RGB',size,raw),ts,hashlib.sha256(raw).hexdigest()

def private_out(out):
 out=pathlib.Path(out).resolve()
 if any((p/'.git').exists() for p in (out,*out.parents)):raise ValueError('private reference comparison output must be outside every Git checkout')
 return out

def meaningful_note(s):
 return text(s) and s.strip().lower() not in ('pass','pending','yes','ok','approved')

def before(reference,ref_id,number,out):
 out=private_out(out);out.mkdir(parents=True,exist_ok=True);im,ts,h=get_frame(reference,number)
 im.save(out/'source-before.png');q=pair_template();q.update(reference_id=ref_id,source_video_sha256=sha(reference),source_frame=number,source_time_ms=ts,source_size=list(im.size),before_source_rgb_sha256=h)
 write(out/'reference-before.json',q);return q

def after(reference,render,number,out):
 from PIL import Image
 out=private_out(out);q=json.loads((out/'reference-before.json').read_text())
 if not meaningful_note(q.get('before_observation')):raise ValueError('open exact original first; record a specific pre-render observation')
 a,ts,h=get_frame(reference,q['source_frame'])
 if sha(reference)!=q['source_video_sha256'] or ts!=q['source_time_ms'] or h!=q['before_source_rgb_sha256'] or list(a.size)!=q['source_size']:raise ValueError('reopened original does not match recorded source frame')
 render=pathlib.Path(render)
 if render.suffix.lower()=='.png':
  if type(number)!=int or number<1:raise ValueError('stable render view/frame number required')
  b=Image.open(render).convert('RGB');bh=hashlib.sha256(b.tobytes()).hexdigest()
 else:b,_,bh=get_frame(render,number)
 if a.width*b.height!=a.height*b.width:raise ValueError('compare the exact same aspect without stretching/cropping')
 a.save(out/'source-after.png');b.save(out/'render-after.png');sheet=Image.new('RGB',(2*b.width,b.height));sheet.paste(a.resize(b.size,Image.Resampling.LANCZOS),(0,0));sheet.paste(b,(b.width,0));p=out/'private-original-left-render-right.png';sheet.save(p)
 q.update(after_source_rgb_sha256=h,render_frame=number,render_size=list(b.size),render_frame_rgb_sha256=bh,render_media_sha256=sha(render),private_comparison_sha256=sha(p))
 # No automatic visual approval: reopen and actually inspect private sheet, then fill observations.
 write(out/'reference-comparison.json',q);return q

def main():
 p=argparse.ArgumentParser(description='Private A/B helper: keep output outside publish/sync paths.');s=p.add_subparsers(dest='mode',required=True)
 b=s.add_parser('before');b.add_argument('--reference',required=True);b.add_argument('--reference-id',required=True);b.add_argument('--source-frame',type=int,required=True);b.add_argument('--out',required=True)
 a=s.add_parser('after');a.add_argument('--reference',required=True);a.add_argument('--render',required=True);a.add_argument('--render-frame',type=int,required=True);a.add_argument('--out',required=True)
 q=p.parse_args()
 if q.mode=='before':before(q.reference,q.reference_id,q.source_frame,q.out)
 else:after(q.reference,q.render,q.render_frame,q.out)
 print('Private evidence generated; manually inspect the images, not just the JSON.')
if __name__=='__main__':main()
