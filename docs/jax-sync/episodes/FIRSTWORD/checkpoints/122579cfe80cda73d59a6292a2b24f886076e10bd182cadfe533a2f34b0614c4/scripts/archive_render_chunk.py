from pathlib import Path
import re,json,hashlib,sys,zipfile
from PIL import Image
R=Path(__file__).resolve().parents[1];P=R/'episode/SCENE01-recovery'
n=sys.argv[1];log=P/f'E-full-chunk{n}.log';tim=P/f'E-full-chunk{n}-timing.txt'
assert log.is_file() and tim.is_file()
def ref(p):
 with p.open('rb') as f:h=hashlib.file_digest(f,'sha256').hexdigest()
 return {'path':str(p.relative_to(R)),'sha256':h,'bytes':p.stat().st_size}
rs=[]
for k,h in re.findall(r'ACTUAL native raw E (\d+) ([0-9a-f]{64})',log.read_text()):
 p=P/f'native-raw-E/f{int(k):04}.png';r=ref(p);assert r['sha256']==h;Image.open(p).verify()
 rs.append({'ordinal':int(k),'source_pts':int(k)*256,'native_raw':r})
assert 1<=len(rs)<=24 and len(set(x['ordinal'] for x in rs))==len(rs)
timing=tim.read_text().splitlines();assert len(timing)==2
receipt={'actual_chunk':n,'process_exit_code':int(sys.argv[2]) if len(sys.argv)>2 else 0,'interrupted_partial':(len(sys.argv)>2 and int(sys.argv[2])!=0),'native_checkpoint':ref(P/'FIRSTWORD-SCENE01-native-E.blend'),'actual_mode':'full original canonical T1 geometry, no forest exclusion, true shadow, native Misc, 540x960 EEVEE8, 60fps','actual_completed_ordinals':rs,'actual_timing_utc':timing,'actual_log':ref(log),'native_clean_reopen':ref(P/'scene-E-actual-clean-reopen.json')}
queue=P/f'E-full-chunk{n}-queue.txt'
if queue.is_file():
 from datetime import datetime
 queued=queue.read_text().strip();start,end=map(datetime.fromisoformat,timing);q=datetime.fromisoformat(queued)
 receipt['actual_fair_queue']={'queued_utc':queued,'acquired_utc':timing[0],'queue_wait_seconds':(start-q).total_seconds(),'native_process_elapsed_seconds':(end-start).total_seconds(),'queue_log':ref(queue)}
receipt['actual_blender_render_elapsed_samples_seconds']=[int(h or 0)*3600+int(m)*60+float(sec) for h,m,sec in re.findall(r'Time: (?:(\d{2}):)?(\d{2}):(\d{2}\.\d+) \(Saving:',log.read_text())]
memory=P/f'E-full-chunk{n}-memory.log'
if memory.is_file():
 receipt['actual_process_memory_monitor']=ref(memory)
 rss=[int(x) for x in re.findall(r'VmRSS:(\d+)kB',memory.read_text())];hwm=[int(x) for x in re.findall(r'VmHWM:(\d+)kB',memory.read_text())];avail=[int(x) for x in re.findall(r'host_mem_available_kB=(\d+)',memory.read_text())]
 receipt['actual_RSS_HWM_memavailable_kB']={'max_sample_RSS':max(rss) if rss else None,'max_sample_HWM':max(hwm) if hwm else None,'min_sample_host_MemAvailable':min(avail) if avail else None}
p=P/f'E-full-chunk{n}-actual-manifest.json';p.write_text(json.dumps(receipt,indent=2))
out=R/f'FIRSTWORD-SCENE01-E-full-chunk{n}-private.zip'
with zipfile.ZipFile(out,'w',zipfile.ZIP_DEFLATED,compresslevel=1) as z:
 for a in [p,log,tim]+([queue] if queue.is_file() else [])+([memory] if memory.is_file() else [])+[R/x['native_raw']['path'] for x in rs]:z.write(a,arcname=str(a.relative_to(R)))
print('ACTUAL chunk archive',len(rs),ref(out),timing)
