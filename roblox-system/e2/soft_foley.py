"""Subtle original, nonmusical sound effects only. No outside audio, voice or music sampled."""
import wave,sys,json,random,math,struct
from pathlib import Path
E=Path(__file__).resolve().parent
def main(out):
 import numpy as np
 data=json.loads((E/'cue/plan.json').read_text());from direction import apply_direction
 shot=apply_direction(data);sr=16000;length=data['frames']/24;buf=np.zeros(math.ceil(sr*length),np.float32);rng=np.random.default_rng(2048)
 def burst(at,duration,amp,tau,seed=1):
  n=max(1,int(duration*sr));noise=rng.normal(0,.24,n).astype(np.float32);env=np.exp(-np.arange(n)/(sr*tau));return put(at,noise*env*amp)
 def put(at,signal):
  i=max(0,round(at*sr));n=min(len(signal),len(buf)-i)
  if n>0:buf[i:i+n]+=signal[:n]
 for r in shot:
  a=(r['frame_in']-1)/24;b=r['frame_out']/24
  if r['stage'] in ('station','golf','mountain','valley') and b-a>.35:
   # soft, slow environmental air; FFT filtering to remove white hiss. Fade against both cuts.
   n=max(1,round((b-a)*sr));white=rng.normal(0,.1,n);fr=np.fft.rfftfreq(n,1/sr);lp=np.exp(-((fr/510)**2))*(1-np.exp(-((fr/93)**2)));air=np.fft.irfft(np.fft.rfft(white)*lp,n=n);env=np.minimum(1,np.minimum(np.arange(n),np.arange(n-1,-1,-1))/(sr*.20));put(a,air*env*.18)
  if r['setup'] in ('click','unhook','clockwork'):
   t=a+(b-a)*.48;burst(t,.06,.24,.012);burst(t+.028,.06,.13,.016)
  if r['setup'] in ('portal','warehouse'):burst(a+(b-a)*.58,.095,.14,.021)
 data=np.int16(np.clip(buf,-.4,.4)*32767)
 with wave.open(str(out),'wb') as f:f.setparams((1,2,sr,len(data),'NONE','not compressed'));f.writeframes(data.tobytes())
 print('Original Foley peak',float(abs(buf).max()),'no music')
if __name__=='__main__':main(sys.argv[1])
