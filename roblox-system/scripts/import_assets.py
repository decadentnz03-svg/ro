"""Nhập các ZIP nguồn đã biết. Không thực thi bất kỳ script nào trong gói."""
import argparse, hashlib, json, re, shutil, stat, tempfile, zipfile
from pathlib import Path, PurePosixPath
ROOT = Path(__file__).resolve().parents[1]
SOURCES = {"rigs":"Roblox Starter Rigs.zip","faces":"Roblox HD Faces.zip","shorts":"kreelux-roblox-animated-shorts-claude-blender.zip","series":"roblox-in-this-town-main.zip"}
SAFE = {".blend",".fbx",".obj",".mtl",".png",".jpg",".jpeg",".webp",".tga",".json",".md",".txt",".pdf",".yaml",".yml",".csv",".py",".lua",".luau",".psd",".svg",".webm",".glb",".gltf",".rbxm",".rbxmx"}
DENY_PART = re.compile(r"(^|[._ -])(tokens?|secrets?|credentials?|api[ _-]?keys?|passwd|password)([._ -]|$)",re.I)
def digest(p):
    h=hashlib.sha256()
    with p.open('rb') as f:
        for b in iter(lambda:f.read(1024*1024),b''):h.update(b)
    return h.hexdigest()
def unpack(src,dst):
    files=[]; seen=set()
    with zipfile.ZipFile(src) as z:
        members=z.infolist()
        if len(members)>12000 or sum(x.file_size for x in members)>1000*1024**2: raise ValueError("Gói lớn hơn giới hạn an toàn.")
        for m in members:
            name=m.filename.replace('\\','/'); p=PurePosixPath(name)
            if p.is_absolute() or '..' in p.parts or re.match(r'^[a-zA-Z]:',name) or stat.S_ISLNK(m.external_attr>>16):raise ValueError("Đường dẫn không an toàn: "+name)
            if m.is_dir() or not p.parts or any(x.startswith('.') or x=='__MACOSX' or DENY_PART.search(x) for x in p.parts): continue
            if p.suffix.lower() not in SAFE and p.name.upper() not in {'LICENSE','NOTICE','COPYING'}:continue
            if p.as_posix().casefold() in seen: raise ValueError("Trùng tên: "+name)
            seen.add(p.as_posix().casefold()); out=dst.joinpath(*p.parts);out.parent.mkdir(parents=True,exist_ok=True)
            with z.open(m) as a,out.open('xb') as b:shutil.copyfileobj(a,b)
            files.append({"path":p.as_posix(),"size":out.stat().st_size,"sha256":digest(out)})
    return files
def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('directory',type=Path,help='Thư mục chứa đúng 4 ZIP gốc');p.add_argument('--out',type=Path,default=ROOT/'local'/'import');a=p.parse_args()
    paths={k:a.directory/name for k,name in SOURCES.items()}
    for path in paths.values():
        if not path.is_file():p.error("Thiếu "+str(path))
    if a.out.exists():p.error("Đích đã tồn tại. Dùng --out với đường dẫn trống mới để không ghi đè.")
    a.out.parent.mkdir(parents=True,exist_ok=True)
    with tempfile.TemporaryDirectory(dir=a.out.parent) as temp:
        tmp=Path(temp)/'import';tmp.mkdir(); manifest={}
        for k,path in paths.items():
            files=unpack(path,tmp/k); manifest[k]={"archive":path.name,"sha256":digest(path),"files":files}; print(k,len(files))
        (tmp/'manifest.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2),encoding='utf8');tmp.rename(a.out)
    print("Đã nhập riêng tư:",a.out)
if __name__=="__main__":main()
