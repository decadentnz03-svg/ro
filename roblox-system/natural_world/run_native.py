"""Launch trusted adapter with original source SHA and resource guard; no source scripts."""
import os,sys,time,json,signal,threading,subprocess,hashlib
from pathlib import Path
blender,source,out,request=sys.argv[1:]
out=Path(out);out.mkdir(exist_ok=True,parents=True)
script=Path(__file__).with_name('native_panorama.py').resolve()
cmd=[blender,'-b','--factory-startup','--disable-autoexec','--python-exit-code','2','-t','4','-P',str(script),'--',source,str(out),str(Path(request).resolve())]
p=subprocess.Popen(cmd,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True,errors='replace',bufsize=1,start_new_session=True)
def log():
 with (out/'blender.log').open('w') as f:
  for line in p.stdout:
   print(line,end='',flush=True);f.write(line);f.flush()
t=threading.Thread(target=log);t.start()
start=time.monotonic();peak=0;last=0;stop=None
while p.poll() is None:
 try:
  rss=int(next(s for s in Path(f'/proc/{p.pid}/status').read_text().splitlines() if s.startswith('VmRSS:')).split()[1])//1024
  avail=int(next(s for s in Path('/proc/meminfo').read_text().splitlines() if s.startswith('MemAvailable:')).split()[1])//1024
  peak=max(peak,rss)
  if time.monotonic()-last>10:
   print('SOURCE_RUNTIME_MEMORY_MIB',rss,'available',avail,'elapsed_s',round(time.monotonic()-start),flush=True);last=time.monotonic()
  if rss>11800 or avail<450:
   stop=f'memory guard: Blender resident {rss}MiB, available {avail}MiB; no claim of render completion'
   os.killpg(p.pid,signal.SIGTERM)
   try:p.wait(timeout=10)
   except subprocess.TimeoutExpired:os.killpg(p.pid,signal.SIGKILL)
 except (FileNotFoundError,StopIteration,ProcessLookupError):pass
 if not stop and time.monotonic()-start>42*60:
  stop='render time guard 42 minutes'
  try:os.killpg(p.pid,signal.SIGTERM)
  except ProcessLookupError:pass
 time.sleep(2)
code=p.wait();t.join(timeout=5)
(out/'native-run-receipt.json').write_text(json.dumps({'command_args':cmd,'run':os.environ.get('GITHUB_RUN_ID'),'commit':os.environ.get('GITHUB_SHA'),'exit_code':code,'memory_peak_rss_mib':peak,'technical_stop':stop,'elapsed_seconds':round(time.monotonic()-start,2)},indent=2))
if code or stop:raise SystemExit(2)
