"""75 frames of Foley, remixed from individual Jax Studio effects."""
from pathlib import Path
import numpy as np
import soundfile as sf
rate=44100
audio=np.zeros((75*1470,2))

def place(frame,sample,level,pan=0):
    start=round(frame*1470)
    sample=sample[:len(audio)-start]
    t=np.arange(len(sample))/rate
    fade=np.minimum(1,np.minimum(t*900,t[::-1]*35))
    audio[start:start+len(t)]+=((sample*fade)[:,None]*level/
        max(abs(sample).max(),.001)*np.sqrt([1-pan,1+pan]))

def effect(frame,asset,offset,duration,pitch,level,pan=0):
    wav,hz=sf.read(Path('project/studio/foley')/(asset+'.wav'),always_2d=True)
    pos=(offset+pitch*np.arange(round(duration*rate))/rate)*hz
    place(frame,np.interp(pos,np.arange(len(wav)),wav.mean(1),right=0),level,pan)

effect(0,'ep07v2/bump',.365,.31,.8,.67,-.36)
effect(1,'ep08/scuff',.09,.26,1.32,.20,-.1)
effect(2,'ep07v2/clink',.263,.22,1.13,.3,.5)
effect(6,'ep14/whip',0,.26,.8,.25,.36)
effect(14,'ep06v2/ink',.55,.64,1.24,.61)
effect(16,'ep07v2/bump',.37,.41,.57,.45)
effect(19,'ep08/sleeve',0,.27,1.12,.13,.22)
effect(34,'ep07v2/clink',.30,.28,.76,.09,.55)
rng=np.random.default_rng(48)
for f in (17,18,18.5,19,20,21,23,24,27,31,35,43,54,67):
    t=np.arange(4410)/rate
    hz=rng.uniform(320,1050)
    wet=np.sin(2*np.pi*hz*(t+9*t*t))*np.exp(-74*t)
    place(f,wet,.18 if f<28 else .089,rng.uniform(-.58,.58))
room=rng.normal(0,1,len(audio)+120)
bed=np.convolve(room,np.ones(121)/121,mode='valid')
audio+=.05*bed[:,None]
audio[-4410:]*=np.linspace(1,0,4410)[:,None]
sf.write('hook.wav',np.tanh(audio*1.64)*.95,rate)
