"""Actual ffmpeg-decoded synthetic diagnostic, never an episode or native receipt."""
import sys,unittest,tempfile,pathlib,subprocess,shutil,json
import numpy as np
ROOT=pathlib.Path(__file__).parents[1];sys.path.insert(0,str(ROOT/'06_qa'/'cinematic'));sys.path.insert(0,str(pathlib.Path(__file__).parent))
from gate import *
from media import actual_media
from cinematic_fixture import fixture
@unittest.skipUnless(shutil.which('ffmpeg') and shutil.which('ffprobe'),'ffmpeg required')
class ActualMediaTest(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  cls.tmp=tempfile.TemporaryDirectory();cls.p=pathlib.Path(cls.tmp.name);cls.m,cls.w,cls.t=fixture();cls.clip=cls.p/'test-only-animatic.mp4'
  # Synthetic chart rectangles/gradients and pink diagnostic noise; no external audio/video.
  h,w=480,270;yy,xx=np.indices((h,w));rng=np.random.default_rng(124)
  patterns=[]
  for i,s in enumerate(cls.m['shots']):
   bg=np.zeros((h,w,3),dtype=np.uint8)
   colors=np.array([[30,55,130],[210,165,65],[70,150,175],[190,55,90],[40,150,60],[230,180,160],[85,45,150],[210,220,65],[95,110,140],[210,80,40],[50,180,195]],dtype=np.uint8)
   base=colors[i];pattern=((xx//(17+i*3)+yy//(21+i*2))%2).astype(np.uint8)
   alt=np.clip(base.astype(int)+np.array([32,-18,18]),0,255).astype(np.uint8)
   bg[:]=np.where(pattern[...,None]>0,base,alt)
   patterns.append(bg)
  process=subprocess.Popen(['ffmpeg','-hide_banner','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-video_size','270x480','-framerate','24','-i','-','-f','lavfi','-i','anoisesrc=color=pink:amplitude=0.7:r=48000','-af','loudnorm=I=-15:TP=-2.5:LRA=11,volume=-1dB','-map','0:v:0','-map','1:a:0','-frames:v',str(cls.m['frames']),'-c:v','libx264','-preset','ultrafast','-crf','17','-pix_fmt','yuv420p','-c:a','aac','-t',str(cls.m['frames']/24),'-threads','2',str(cls.clip)],stdin=subprocess.PIPE)
  for i,s in enumerate(cls.m['shots']):
   for f in range(s['start'],s['end']+1):
    # Smoothly displaced actual image content, plus large moving calibration target.
    k=f-s['start'];b=np.roll(patterns[i],(k*2,k*3),axis=(0,1)).copy()
    x=10+k*2+(i%3)*8;y=100+k;b[y:y+150,x:x+100]=[240,235,222] if i%2==0 else [22,27,39]
    process.stdin.write(b.tobytes())
  process.stdin.close()
  if process.wait()!=0:raise RuntimeError('synthetic diagnostic encode failed')
 @classmethod
 def tearDownClass(cls):cls.tmp.cleanup()
 def test_actual_complete_encoded_preview_and_sheets(self):
  r=actual_media(self.m,self.clip,Report(),self.p/'evidence')
  self.assertFalse(r.errors,r.obj());self.assertEqual(r.metrics['frames_decoded'],480)
  e=load(self.p/'evidence/evidence.json');self.assertEqual(e['preview_sha256'],sha(self.clip));self.assertEqual(len(e['actual_frame_numbers']),len(set(e['actual_frame_numbers'])))
  self.assertTrue(all(sha(self.p/'evidence'/x['file'])==x['sha256'] for x in e['files']))
  from media import decode
  f=e['actual_frame_numbers'][0];self.assertEqual(e['actual_frame_rgb_sha256'][str(f)],hashlib.sha256(decode(self.clip,270,480,[f])[0].tobytes()).hexdigest())
 def test_private_pair_reopens_exact_reference_and_matches_actual_rgb(self):
  from reference_review import before,after
  p=self.p/'private-test-only';orig=self.p/'synthetic-original.mp4'
  subprocess.run(['ffmpeg','-hide_banner','-loglevel','error','-f','lavfi','-i','testsrc2=size=270x480:rate=30','-frames:v','12','-c:v','libx264','-pix_fmt','yuv420p','-threads','2',str(orig)],check=True)
  a=before(orig,'TEST-ONLY',7,p);self.assertEqual(a['source_time_ms'],200);self.assertEqual(a['decision'],'pending')
  with self.assertRaises(ValueError):after(orig,self.clip,1,p)
  a['before_observation']='test-only source color bars inspected';write(p/'reference-before.json',a)
  b=after(orig,self.clip,1,p);self.assertEqual(b['before_source_rgb_sha256'],b['after_source_rgb_sha256'])
  from media import decode
  self.assertEqual(b['render_frame_rgb_sha256'],hashlib.sha256(decode(self.clip,270,480,[1])[0].tobytes()).hexdigest());self.assertEqual(b['private_comparison_sha256'],sha(p/'private-original-left-render-right.png'));self.assertEqual(b['decision'],'pending')
  with self.assertRaises(ValueError):after(self.clip,self.clip,1,p)
  git=self.p/'test-private-export-block';git.mkdir();(git/'.git').mkdir()
  with self.assertRaises(ValueError):before(orig,'TEST-ONLY',7,git/'unsafe')

 def test_truncated_or_no_audio_media_fails(self):
  p=self.p/'incomplete.mp4';subprocess.run(['ffmpeg','-v','error','-i',str(self.clip),'-t','1','-an','-c:v','copy',str(p)],check=True)
  self.assertIn('MEDIA_FORMAT',{q['code'] for q in actual_media(self.m,p,Report()).errors})
if __name__=='__main__':unittest.main()
