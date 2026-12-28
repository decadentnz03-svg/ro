"""Découpage tập 3; cut theo từ trong audio chứ không theo số giây phỏng đoán."""
import json,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'02_script'))
from resolve_plan import resolve,make_captions
# đoạn; cụm đầu (None = đầu đoạn); bối cảnh, camera, diễn viên, hành động của cú máy
ROWS=[
(0,None,'shop','insert','LINH','draw_white'),(0,'một bức tường','shop','rise','LINH','grow'),
(1,None,'garden','side','MẸ','garden'),(1,'Bác bán hoa','flower','street','BÁC','flowers'),(1,'Còn cô giáo','school','wide','CÔ','split'),
(2,None,'school','low','TÙNG','push'),(2,'nhưng chỉ có mưa','school','detail','LINH','wash'),
(3,None,'shop','medium','TÙNG','box'),(4,None,'shop','medium','LINH','hello'),(4,'Ba tôi làm nghề','road','side','BA','give'),(4,'Tôi thử vẽ','road','insert','LINH','gray'),
(5,None,'class','side','TÙNG','room'),(5,'Tớ có phòng riêng','class','medium','TÙNG','joke'),
(6,None,'school','side','LINH','draw_gray'),(6,'Trên tường xuất hiện','school','detail','LINH','crack'),(6,'Cô giáo đi ngang','school','street','CÔ','cross'),
(7,None,'school','medium','LINH','shrug'),
(8,None,'fair','wide','LINH','fair'),(8,'Có quầy bánh','fair','street','MI','treat'),
(9,None,'road','side','BA','mark'),(9,'Còn em gái','sweet','medium','MI','cotton'),
(10,None,'fair','sky','LINH','sky'),(11,None,'kitchen','side','BÁC','wind'),(11,'Trong chốc lát','kitchen','wide','BÁC','smoke'),
(12,None,'maze','wide','BA','lost'),(12,'còn em tôi','sweet','low','MI','wait'),
(13,None,'maze','street','BA','crowd'),(13,'Một chú bảo vệ','maze','side','CHÚ','push'),
(14,None,'maze','medium','CHÚ','call'),(15,None,'fair','sky','LINH','kite'),
(16,None,'maze','detail','LINH','lookline'),(17,None,'maze','insert','LINH','draw_gray'),(17,'Một vệt xám','maze','low','LINH','crack'),
(18,None,'maze','rise','LINH','open'),(19,None,'maze','medium','LINH','call'),
(20,None,'maze','street','BA','escape'),(20,'Tôi chạy dọc','road','side','LINH','run'),
(21,None,'maze','medium','TÙNG','offer'),(21,'Bây giờ mình','maze','side','LINH','gesture'),
(22,None,'maze','wide','TÙNG','guide'),(22,'Em Mi bước ra','sweet','side','MI','cotton_end'),
(23,None,'fair','wide','LINH','empty'),(24,None,'shop','street','BA','newsign'),(24,'Ba tôi treo','shop','sign','BA','newsign'),
(25,None,'class','side','TÙNG','door'),(25,'Hóa ra phòng','class','medium','TÙNG','joke_end')]
def build(g,out):
 words=json.loads((g/'words.json').read_text()); starts=json.loads((g/'paragraphs.json').read_text());allw=[w['word'].casefold() for w in words];rows=[]
 for i,(p,frag,place,view,actor,act) in enumerate(ROWS):
  j=starts[p]
  if frag:
   key=frag.casefold().split();stop=starts[p+1] if p+1<len(starts) else len(words)
   j=next(jj for jj in range(j,stop) if allw[jj:jj+len(key)]==key)
  w=words[j]
  rows.append(dict(shot=f'S{i+1:02}',camera=f'CAM-{i+1:02}',cut_on_word=w['word'],occurrence=allw[:j+1].count(allw[j]),offset_s=-w['start'] if i==0 else 0,place=place,view=view,actor=actor,act=act,word_index=j))
 plan=resolve(words,rows);out.mkdir(exist_ok=True,parents=True);(out/'plan.json').write_text(json.dumps(plan,ensure_ascii=False));make_captions(plan,out/'words.srt')
 print(plan['frames'],'frames',len(plan['shots']),'plans')
if __name__=='__main__':build(Path(sys.argv[1]),Path(sys.argv[2]))
