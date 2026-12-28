"""Poly Haven CC0 physically-based texture maps; source metadata and checksums."""
import argparse,json
from fetch_assets import AS,api,stream,save_record
def main():
 p=argparse.ArgumentParser();p.add_argument('uid');p.add_argument('--resolution',default='2k');a=p.parse_args()
 uid=a.uid;root=AS/'polyhaven'/uid
 if root.exists():raise FileExistsError('Không ghi đè asset '+uid)
 url='https://api.polyhaven.com';m=api(url+'/info/'+uid);f=api(url+'/files/'+uid);root.mkdir(parents=True)
 rows={}
 for k,alias in [('Diffuse','diff'),('nor_gl','normal'),('Rough','rough')]:
  rec=f[k][a.resolution];fmt='jpg' if 'jpg' in rec else 'png';file=root/(alias+'.'+fmt)
  rows[alias]={'file':str(file.relative_to(AS)),**stream(rec[fmt]['url'],file)}
 save_record({'name':m.get('name',uid),'author':list(m.get('authors',{})),'license':'CC0','license_url':'https://polyhaven.com/license','url':'https://polyhaven.com/a/'+uid,'uid':uid,'maps':rows},root/'source.json')
 print(uid,rows,flush=True)
if __name__=='__main__':main()
