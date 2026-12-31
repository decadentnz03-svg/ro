"""Authored clothing patterns only. No face pixels; source native Misc is packed separately."""
import sys,math
import numpy as np
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
from cast_plan import CAST
P=Path(__file__).resolve().parents[1]
OUT=P/'preflight/materials';OUT.mkdir(parents=True,exist_ok=True)
N=384
FONT='/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
def rgb(h):return tuple(int(h[i:i+2],16) for i in (0,2,4))
def font(sz):return ImageFont.truetype(FONT,sz)
def fabric(c,k,seed):
 rng=np.random.default_rng(seed);b=np.zeros((N,N,3),float)+np.array(rgb(c))
 b+=rng.normal(0,k,(N,N,1)); b+=np.cos(np.arange(N)[:,None,None]*2.6)*(.35*k)
 return Image.fromarray(np.clip(b,0,255).astype('uint8'),"RGB")
def base(role,part,skin):
 color={
 'jax':("0d0e10","0d0e10","0d0e10"),'mom':("87b7c6","87b7c6","f1ece4"),'blonde':("194a86","194a86","9b263d"),'brunette':("14161b","14161b","a91f29"),
 'principal':("121b30","101827","14161a"),'teacher':("1b812f","eeeeea","927550"),'bully':("141719","111516","7796b2"),'lunchlady':("c7d9e5","c7d9e5","b5ccdb"),
 'team_blue':("172d62","172d62","b6a8ca"),'team_red':("b91e22","b91e22","16141c"),'opp_red':("db191e","db191e","174169"),'nerd':("e9e7de","e9e7de","0c0d10"),
 'grandma':("6a281f","632820","1d1e30"),'queue':("806451","806451","393039"),'cafe_dark':("141820","141820","1b1c21"),'cafe_pink':("d686ad","d686ad","8e637c"),
 }[role][('torso','arm','leg').index(part)]
 im=fabric(color,1.8 if role=='jax' else 3.5,100+sum(map(ord,role+part)))
 d=ImageDraw.Draw(im)
 hand=rgb(skin)
 def rect(a,c):d.rectangle(a,fill=rgb(c))
 def line(a,c,width):d.line(a,fill=rgb(c),width=width)
 def poly(a,c):d.polygon(a,fill=rgb(c))
 if role=='jax':
  if part=='arm':rect((0,315,N,N),skin)
  if part=='torso':
   # dark fleece subtle zip front, zip remains clothing, not added part
   line([(191,12),(191,371)],'93969b',4);line([(188,14),(188,66)],'24282e',4);rect((185,48,197,70),'676e74')
 elif role=='mom':
  if part=='torso':
   d.ellipse((115,-16,193,65),fill=rgb('f1ede5'));d.ellipse((191,-16,269,65),fill=rgb('f1ede5'));poly([(190,37),(199,39),(196,143),(185,143)],'18232d')
  if part=='arm':rect((0,321,N,N),skin)
  if part=='leg':
   rect((0,0,N,100),'f0ede5');rect((0,101,N,273),skin);rect((0,274,N,N),'f5f4ee')
   for z in range(283,384,11):line([(0,z),(384,z)],'dfdfd9',2)
 elif role=='blonde':
  if part=='torso':
   rect((112,0,272,N),'e3ded5')
   for z in range(7,384,25):line([(112,z),(272,z)],'909a91',4)
   line([(90,18),(90,360)],'162d4d',5);line([(295,12),(295,367)],'162d4d',5)
   for x,z in [(87,100),(301,125)]:d.arc((x-9,z-9,x+9,z+9),0,320,fill=rgb('dbb148'),width=3)
  if part=='arm':rect((0,305,N,N),skin);rect((0,269,N,304),'c9dbe5')
  if part=='leg':rect((0,343,N,369),'ebd9c1');rect((0,370,N,N),'171418')
 elif role=='brunette':
  if part=='torso':
   poly([(150,0),(234,0),(206,70),(176,70)],'e4dfd4');line([(70,30),(125,133),(89,162),(149,226)],'efece3',7);line([(314,30),(259,133),(295,162),(235,226)],'efece3',7);line([(192,70),(192,384)],'c2b6a1',4);d.ellipse((270,100,315,145),outline=rgb('ded2b0'),width=4);d.ellipse((282,112,303,133),fill=rgb('741724'))
  if part=='arm':rect((0,315,N,N),skin);line([(0,299),(N,299)],'d3c9bd',5)
  if part=='leg':
   for x in range(0,N,48):rect((x,0,x+12,183),'291c1d')
   for z in range(0,184,31):line([(0,z),(384,z)],'d8c4aa',3);line([(0,z+12),(384,z+12)],'4c2021',5)
   rect((0,185,N,211),skin);rect((0,212,N,N),'16151c');line([(0,225),(N,225)],'dcd5c2',4);line([(0,240),(N,240)],'f6efd7',4)
 elif role=='principal':
  if part=='torso':
   poly([(104,0),(280,0),(228,226),(158,226)],'dedee1');poly([(180,20),(205,20),(220,52),(202,188),(183,218),(173,188),(181,52),(164,30)],'21335c');poly([(22,0),(113,0),(169,203),(101,146),(82,65)],'182333');poly([(362,0),(270,0),(215,203),(282,146),(301,65)],'182333')
   line([(120,33),(159,178),(192,242),(225,178),(264,33)],'203969',7)
   rect((116,224,268,310),'e4e8ef');rect((116,224,268,242),'243d70');d.text((128,257),'PRINCIPAL',font=font(21),fill=rgb('122957'))
   line([(191,300),(191,384)],'111b28',5)
  if part=='arm':rect((0,324,N,N),skin);rect((0,307,N,324),'ecece8')
 elif role=='teacher':
  if part=='torso':poly([(90,0),(294,0),(192,165)],'eee9df');poly([(179,10),(205,10),(220,35),(197,135),(188,135),(166,35)],'be2324')
  if part=='arm':rect((0,313,N,N),skin)
  if part=='leg':line([(190,0),(188,384)],'6c513a',3)
 elif role=='bully':
  if part=='torso':
   rect((143,0,239,N),'d7d2c8');line([(148,3),(148,380)],'8e7236',3);line([(238,3),(238,380)],'8e7236',3);d.text((262,125),'R',font=font(43),fill=rgb('b39342'),stroke_width=2,stroke_fill=rgb('514427'))
   d.text((247,100),'Varsity',font=font(16),fill=rgb('b39342'));line([(0,345),(N,345)],'bba05b',4);line([(0,359),(N,359)],'9d854b',5)
  if part=='arm':rect((0,313,N,N),skin);line([(0,281),(N,281)],'bb9f52',5);line([(0,295),(N,295)],'bb9f52',5)
  if part=='leg':
   rect((0,190,N,338),skin);rect((0,339,N,N),'e3d6ba');line([(0,363),(N,363)],'a6967d',4);d.arc((27,0,156,80),0,180,fill=rgb('415e7b'),width=4)
 elif role=='lunchlady':
  for j in range(7):
   poly([(j*65-80,0),(j*65-35,0),(j*65+95,384),(j*65+42,384)],'e7e8e4')
  if part=='arm':rect((0,285,N,N),skin)
 elif role=='team_blue':
  for x in range(0,N,48):line([(x,0),(x,N)],'7580bd',8);line([(x+12,0),(x+12,N)],'0d183d' if part!='leg' else '9b8cac',3)
  for z in range(0,N,47):line([(0,z),(N,z)],'6873a5' if part!='leg' else 'cabbd7',7);line([(0,z+11),(N,z+11)],'111a3b' if part!='leg' else '887b9b',3)
  if part=='torso':line([(192,0),(192,N)],'c2b2d1',4)
  if part=='arm':rect((0,326,N,N),skin)
 elif role in ('team_red','opp_red'):
  if part=='torso':
   line([(21,3),(64,34),(64,344)],'e9d6c4',5);line([(363,3),(320,34),(320,344)],'e9d6c4',5);d.ellipse((256,57,290,92),outline=rgb('f0d8c5'),width=3);line([(128,0),(192,54),(256,0)],'761312',5)
  if part=='arm':rect((0,252 if role=='opp_red' else 286,N,N),skin)
  if part=='leg':
   if role=='team_red':rect((0,255,N,N),skin)
   else:rect((0,266,N,N),'e6e3da');poly([(0,240),(62,270),(110,237),(154,277),(196,228),(257,255),(384,235),(384,270),(0,270)],'d6d8d4')
 elif role=='nerd':
  if part=='torso':
   rect((0,0,N,30),'1a1c23');rect((0,0,42,N),'212227');rect((342,0,N,N),'212227');rect((0,339,N,N),'212227');d.text((38,91),'N3RD',font=font(78),fill=rgb('25262a'))
   for x in (98,208):d.ellipse((x,200,x+78,265),outline=rgb('25262a'),width=9)
   line([(176,223),(206,223)],'25262a',7)
  if part=='arm':rect((0,0,N,N),skin)
 elif role=='grandma':
  if part=='torso':
   d.arc((125,-25,255,50),0,180,fill=rgb('f4e5cd'),width=16);line([(192,33),(192,N)],'3a201c',3)
  if part=='arm':rect((0,316,N,N),skin);rect((0,293,N,315),'605063')
  if part=='leg':
   rr=np.random.default_rng(9)
   for j in range(90):
    x,z=rr.integers(0,384,2);r=int(rr.integers(5,15));d.ellipse((x-r,z-r,x+r,z+r),fill=rgb(['b57484','5c8593','dc9285','d7baae'][j%4]))
   rect((0,344,N,363),skin);rect((0,364,N,N),'20232b')
 elif part=='arm':rect((0,324,N,N),skin)
 return im
for id,_,__,hair,scale,skin,haircolor,role,misc in CAST:
 for part in ('torso','arm','leg'):
  path=OUT/f'{role}-{part}.png'
  if not path.exists():base(role,part,skin).save(path)
  if part=='torso':
   # back uses matching garment base, no duplicated frontal typography on back
   cols={'jax':'0d0e10','mom':'87b7c6','blonde':'194a86','brunette':'14161b','principal':'121b30','teacher':'1b812f','bully':'141719','lunchlady':'c7d9e5','team_blue':'172d62','team_red':'b91e22','opp_red':'db191e','nerd':'e9e7de','grandma':'6a281f','queue':'806451','cafe_dark':'141820','cafe_pink':'d686ad'}
   p=OUT/f'{role}-torso-back.png'
   if not p.exists():fabric(cols[role],2.2,140+sum(map(ord,role))).save(p)
print('MATERIALS',len(list(OUT.glob('*.png'))))
