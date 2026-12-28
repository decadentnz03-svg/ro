"""Ghép 46 đoạn do Blender thực sự render; cổng người duyệt không thể tự tạo tại đây."""
from pathlib import Path
import hashlib,json,sys,subprocess,os,wave
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from media import subtitles,P,HERE
def sh(*cmd):subprocess.run([str(x) for x in cmd],check=True)
def info(fn):return json.loads(subprocess.check_output(['ffprobe','-v','error','-show_streams','-show_format','-of','json',str(fn)]))
def segment(src,i,dest):
 row=P['shots'][i-1];a,b=row['frame_in'],row['frame_out'];fs=sorted((src/'frames').glob('*.png'));assert [int(x.stem) for x in fs]==list(range(a,b+1))
 dest.mkdir(exist_ok=True,parents=True);name=dest/(row['shot']+'.mp4')
 sh('ffmpeg','-y','-nostdin','-loglevel','error','-framerate','24','-start_number',a,'-i',src/'frames/%06d.png','-frames:v',b-a+1,'-an','-c:v','libx264','-pix_fmt','yuv420p','-preset','veryfast','-crf','16','-movflags','+faststart',name)
 v=info(name)['streams'][0];assert (v['width'],v['height'],v['r_frame_rate'],int(v['nb_frames']))==(1080,1920,'24/1',b-a+1)
 (dest/(row['shot']+'-qa.json')).write_bytes((src/(row['shot']+'-qa.json')).read_bytes())
def finish(parts,out):
 out.mkdir(exist_ok=True,parents=True);file=out/'tap-03-cay-phan-ve-loi-thoat.mp4';streams=[parts/(s['shot']+'.mp4') for s in P['shots']];assert all(x.is_file() for x in streams)
 sub=out/'phu-de.ass';subtitles(sub);concat=out/'manifest.txt';concat.write_text('\n'.join("file '"+str(s.resolve())+"'" for s in streams)+'\n')
 sh('ffmpeg','-y','-nostdin','-loglevel','error','-f','concat','-safe','0','-i',concat,'-i',HERE/'data/voice.ogg','-vf','ass='+str(sub),'-c:v','libx264','-preset','veryfast','-crf','19','-c:a','aac','-b:a','128k','-t',str(P['frames']/24),'-movflags','+faststart',file)
 d=info(file);v=d['streams'][0];assert (v['width'],v['height'],v['r_frame_rate'],int(v['nb_frames']))==(1080,1920,'24/1',P['frames']);assert any(p['codec_type']=='audio' for p in d['streams'])
 concat.unlink();(out/'kiem-tra.json').write_text(json.dumps({'file':file.name,'sha256':hashlib.sha256(file.read_bytes()).hexdigest(),'run':os.getenv('GITHUB_RUN_ID'),'commit':os.getenv('GITHUB_SHA'),'frames':P['frames'],'shots':len(streams),'size':[1080,1920],'fps':24,'word_count':len(P['captions']),'qa_from':[json.loads((parts/(s['shot']+'-qa.json')).read_text())['shot'] for s in P['shots']]},ensure_ascii=False,indent=2))
if __name__=='__main__':
 if sys.argv[1]=='segment':segment(Path(sys.argv[2]),int(sys.argv[3]),Path(sys.argv[4]))
 else:finish(Path(sys.argv[2]),Path(sys.argv[3]))
