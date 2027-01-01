"""Package one actual private transient native sequence. Output only derived visual media and numeric proof."""
import pathlib,sys,json,hashlib,subprocess,math,shutil
from fractions import Fraction
import numpy as np
from PIL import Image
R,out=map(pathlib.Path,sys.argv[1:]);rd=R/'full-native-render-frames'
def sha(p):return hashlib.file_digest(open(p,'rb'),'sha256').hexdigest()
def load(p):return json.loads(p.read_text())
def save(p,x):p.write_text(json.dumps(x,indent=2)+'\n')
build=load(R/'actual-f7-fresh-native-build-proof.json');native=build['actual_new_transient_native_sha256'];batches=load(R/'actual-f7-batches.json');assert len(batches)==31 and native==sha(R/'runner-transient-WHOLEHOUSE.blend')==build['actual_clean_reopened_native_sha256']
frames=[];rt=None;misc=None
for j,br in enumerate(batches):
 first=j*12;last=min(first+11,368);assert (br['first'],br['last'])==(first,last) and br['actual_exit_code']==0
 p=rd/br['file'];assert sha(p)==br['sha256'];q=load(p)
 assert q['actual_native_sha256']==native and q['actual_clean_native_loaded'] and [x['ordinal'] for x in q['frames']]==list(range(first,last+1)) and len(q['actual_required_original_Misc'])==7
 if rt is None:rt=q['actual_runtime'];misc=q['actual_required_original_Misc']
 assert q['actual_runtime']==rt and q['actual_required_original_Misc']==misc
 for v in q['frames']:
  i=v['ordinal'];f=rd/f'f{i:04d}.png'
  assert sha(f)==v['actual_raw_png_sha256'] and f.stat().st_size==v['actual_bytes'] and v['actual_native_sha256']==native and v['source_pts']==i*256 and v['source_time_base']=='1/15360'
  with Image.open(f) as im:
   assert im.size==(270,480);v['actual_raw_decoded_RGB_sha256']=hashlib.sha256(im.convert('RGB').tobytes()).hexdigest()
  frames.append(v)
assert len(frames)==369 and [q['ordinal'] for q in frames]==list(range(369)) and len(list(rd.glob('f*.png')))==369
master=out/'Agent4-WHOLEHOUSE-F7-hosted-lossless-RGB-master.mp4';preview=out/'Agent4-WHOLEHOUSE-F7-hosted-whole-scene-review.mp4'
for p,opts in ((master,['-c:v','libx264rgb','-threads','2','-preset','ultrafast','-crf','0','-pix_fmt','rgb24']),(preview,['-c:v','libx264','-threads','2','-preset','fast','-crf','18','-pix_fmt','yuv420p','-movflags','+faststart'])):
 subprocess.run(['ffmpeg','-v','error','-framerate','60','-start_number','0','-i',str(rd/'f%04d.png'),'-frames:v','369','-an',*opts,'-video_track_timescale','60000',str(p)],check=True)
 forder=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_streams','-show_frames','-show_entries','stream=codec_type,width,height,r_frame_rate,time_base:frame=media_type,best_effort_timestamp','-of','json',str(p)]));st=forder['streams'];assert len(st)==1 and st[0]['codec_type']=='video' and st[0]['width']==270 and st[0]['height']==480 and st[0]['r_frame_rate']=='60/1' and st[0]['time_base']=='1/60000'
 assert [f['best_effort_timestamp'] for f in forder['frames']]==[i*1000 for i in range(369)]
def decoder(p):return subprocess.Popen(['ffmpeg','-v','error','-threads','2','-i',str(p),'-f','rawvideo','-pix_fmt','rgb24','pipe:1'],stdout=subprocess.PIPE)
x,y=decoder(master),decoder(preview);errors=[]
try:
 n=270*480*3
 for i,v in enumerate(frames):
  a=x.stdout.read(n);b=y.stdout.read(n);assert len(a)==len(b)==n
  h=hashlib.sha256(a).hexdigest();assert h==v['actual_raw_decoded_RGB_sha256']
  err=float(np.abs(np.frombuffer(a,np.uint8).astype(np.int16)-np.frombuffer(b,np.uint8).astype(np.int16)).mean());errors.append(err);v.update({'actual_lossless_master_RGB_sha256':h,'actual_output_pts':i*1000,'output_time_base':'1/60000','actual_preview_to_master_RGB_MAE':err})
 assert not x.stdout.read(1) and not y.stdout.read(1) and x.wait()==y.wait()==0 and len(errors)==369 and max(errors)<8
finally:
 for p in (x,y):
  if p.poll() is None:p.kill()
assert sha(R/'runner-transient-WHOLEHOUSE.blend')==native
shutil.copyfile(R/'actual-f7-fresh-native-build-proof.json',out/'actual-f7-fresh-native-build-proof.json')
fp=out/'actual-f7-uniform-369-frame-receipt.json';save(fp,{'actual_native_sha256':native,'actual_runtime':rt,'actual_original_required_Misc':misc,'actual_bounded_batches':batches,'actual_frames':frames,'same_native_all369':True,'no_probe_cloud_or_other_provider_pixels':True,'formal_source_scene_pass':False})
result={'actual_github':build['actual_github'],'actual_native_sha256':native,'actual_build_proof_sha256':sha(out/'actual-f7-fresh-native-build-proof.json'),'actual_frame_receipt_sha256':sha(fp),'actual_lossless_master':{'name':master.name,'sha256':sha(master)},'actual_compact_preview':{'name':preview.name,'sha256':sha(preview)},'frame_count':369,'output_size':[270,480],'fps':60,'source_clock':'f*256@1/15360','output_clock':'f*1000@1/60000','actual_lossless_all_decoded_RGB_equal':True,'actual_no_audio':True,'actual_preview_to_master_max_per_frame_RGB_MAE':max(errors),'no_public_native_or_raw_source':True,'actual_source_scene_review_pending':True}
save(out/'actual-f7-uniform-derived-media-receipt.json',result)
print('ACTUAL F7 ALL369 DECODED LOSSLESS RGB/PTS AND PREVIEW VERIFIED',native,sha(master),sha(preview),flush=True)
