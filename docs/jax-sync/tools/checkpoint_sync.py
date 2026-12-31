#!/usr/bin/env python3
"""Text-only, fail-closed checkpoint packer for the dedicated public docs branch.

No credentials, private media, proprietary assets or native scenes are accepted.
A human coordinator still confirms audience/license and semantic truth before push.
"""
import argparse
import ast
import hashlib
import json
import re
import shutil
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path, PurePosixPath
from urllib.parse import urlsplit

EPISODES={"PRINCIPAL","SUPERHERO","FIRSTWORD","WHOLEHOUSE","QA","SYSTEM"}
EXTENSIONS={".md",".json",".csv",".py",".txt",".sha256"}
MAX_BYTES=2_000_000
PUBLIC_HOSTS={
    "github.com","raw.githubusercontent.com","api.github.com","docs.github.com",
    "creativecommons.org","www.creativecommons.org","poly.pizza","static.poly.pizza","polyhaven.com","dl.polyhaven.org","ambientcg.com",
    "sketchfab.com","www.sketchfab.com","free3d.com","cults3d.com","www.cadcrowd.com","www.meshy.ai","tevy.dev","mint.gg",
    "quaternius.com","www.quaternius.com","kenney.nl","www.kenney.nl","kenney-assets.itch.io","blender.org","docs.blender.org","mirror.blender.org","download.blender.org",
    "ffmpeg.org","www.blender.org","www.polyhaven.com","www.ambientcg.com",
}
PATTERNS={
    "private file ID":r"\b(?:libfile[_-]|CalpicoFile_)[A-Za-z0-9_-]{12,}\b|oai-library://|sandbox:/",
    "private machine path":r"(?<![A-Za-z0-9_])(?:/workspace/|/home/agent/|/tmp/|/mnt/data/|/private/var/|[A-Za-z]:\\Users\\|file://)",
    "credential format":r"\b(?:gh[pousr]_[A-Za-z0-9]{20,}|github_pat_[A-Za-z0-9_]{25,}|sk-(?:proj-)?[A-Za-z0-9_-]{20,}|AKIA[A-Z0-9]{16}|AIza[0-9A-Za-z_-]{30,})\b",
    "bearer credential":r"\bBearer\s+[A-Za-z0-9._~-]{20,}",
    "signed/access token URL":r"[?&](?:access_token|token|sig|signature|x-amz-signature|key)=[^&#\s\"']+",
    "credential literal":r"\b(?:password|api[_ -]?key|access[_ -]?token|client_secret)\s*[:=]\s*[\"'][A-Za-z0-9._~+/=-]{16,}[\"']",
    "private key or inline binary":r"data:[^;\s]+;base64,|-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----|[A-Za-z0-9+/]{1200,}={0,2}",
    "credential in URL":r"https?://[^\s/@]+:[^\s/@]+@",
}
MANIFEST_NAMES=("manifest.json","inventory.json","MANIFEST.sha256")


class Blocked(ValueError):pass


def check(ok,why):
    if not ok:raise Blocked(why)

def sha(data):return hashlib.sha256(data).hexdigest()

def canonical(data):return json.dumps(data,ensure_ascii=False,sort_keys=True,separators=(",",":")).encode("utf-8")

def safe_path(rel):
    p=PurePosixPath(rel)
    check(not p.is_absolute() and rel==p.as_posix() and all(x not in (".","..") and not x.startswith(".") for x in p.parts)
          and not any(c in rel for c in "\\\r\n\x00") and p.suffix.lower() in EXTENSIONS,
          f"unsupported/unsafe path: {rel}")
    return p

def inspect_bytes(rel,data):
    safe_path(rel)
    check(0<len(data)<=MAX_BYTES and b"\x00" not in data,f"empty, oversize or binary: {rel}")
    try:s=data.decode("utf-8")
    except UnicodeError:raise Blocked(f"not UTF-8 text: {rel}")
    for label,pattern in PATTERNS.items():
        check(not re.search(pattern,s,re.I),f"{label}: {rel}") # never print matching sensitive text
    for raw in re.findall(r"https?://[^\s\"'<>)]*",s):
        u=urlsplit(raw.rstrip(".,;"))
        check(u.scheme=="https" and u.hostname in PUBLIC_HOSTS and not u.username and not u.password,
              f"unreviewed URL host/credential: {rel}")
    suffix=PurePosixPath(rel).suffix.lower()
    try:
        if suffix==".json":json.loads(s)
        elif suffix==".py":ast.parse(s,filename=rel)
    except (ValueError,SyntaxError) as exc:raise Blocked(f"invalid text structure: {rel} ({type(exc).__name__})")
    return {"sha256":sha(data),"bytes":len(data)}

def read_stage(stage):
    check(stage.is_dir() and not stage.is_symlink(),"staging folder unavailable/symlink")
    data={};meta={}
    for path in sorted(stage.rglob("*")):
        check(not path.is_symlink(),f"symlink rejected: {path.relative_to(stage)}")
        if path.is_dir():continue
        check(path.is_file(),"not regular file")
        rel=path.relative_to(stage).as_posix();b=path.read_bytes()
        meta[rel]=inspect_bytes(rel,b);data[rel]=b
    check(data,"no files")
    return data,meta

def manifest_verify(data,meta):
    names=[x for x in MANIFEST_NAMES if x in data]
    check(len(names)==1,"exactly one producer manifest required")
    name=names[0]
    if name.endswith(".sha256"):
        entries={}
        for line in data[name].decode().splitlines():
            if not line.strip():continue
            m=re.fullmatch(r"([0-9a-f]{64})  (.+)",line)
            check(m is not None and m[2] not in entries,"invalid/duplicate SHA manifest")
            entries[m[2]]={"sha256":m[1]}
    else:
        obj=json.loads(data[name]);entries=obj.get("files")
        if isinstance(entries,list):
            indexed={}
            for row in entries:
                key=row.get("path",row.get("name"))
                check(isinstance(key,str) and key not in indexed,"invalid/duplicate inventory path")
                indexed[key]=row
            entries=indexed
        check(isinstance(entries,dict),"JSON manifest files map/list required")
    check(set(entries)==set(data)-{name},"producer manifest must enumerate exactly every payload file")
    for rel,item in entries.items():
        safe_path(rel)
        check(item["sha256"]==meta[rel]["sha256"] and ("bytes" not in item or item["bytes"]==meta[rel]["bytes"]),
              f"producer manifest payload changed: {rel}")
    return name,meta[name]["sha256"]

def checkpoint(stage,episode):
    check(episode in EPISODES,"unknown episode")
    data,meta=read_stage(stage)
    pname,phash=manifest_verify(data,meta)
    cid=sha(canonical({"episode":episode,"files":meta}))
    rec={"schema":"jax-docs-checkpoint/1","episode":episode,"checkpoint_id":cid,
         "created_utc":datetime.now(timezone.utc).isoformat(),"producer_manifest":pname,
         "producer_manifest_sha256":phash,"payload_file_count":len(data),"payload_bytes":sum(x["bytes"] for x in meta.values()),
         "files":meta}
    return data,rec

def prepare(stage,episode,out=None):
    data,record=checkpoint(stage,episode)
    if out is None:return record
    check(not out.exists(),"prepare needs a fresh output folder; never overwrite")
    base=out/"episodes"/episode
    dest=base/"checkpoints"/record["checkpoint_id"]
    dest.mkdir(parents=True)
    for rel,content in data.items():
        p=dest/rel;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(content)
    (dest/"CHECKPOINT.json").write_text(json.dumps(record,indent=2,ensure_ascii=False)+"\n")
    pointer={"episode":episode,"checkpoint_id":record["checkpoint_id"],"checkpoint_path":"checkpoints/"+record["checkpoint_id"],
             "payload_file_count":record["payload_file_count"],"producer_manifest_sha256":record["producer_manifest_sha256"]}
    (base/"LATEST.json").write_text(json.dumps(pointer,indent=2)+"\n")
    (base/"LATEST.md").write_text(f"# {episode} — latest documentation checkpoint\n\n"
        f"[Open checkpoint docs]({pointer['checkpoint_path']}/) · {pointer['payload_file_count']} files. "
        f"[Exact inventory]({pointer['checkpoint_path']}/CHECKPOINT.json).\n\n"
        "This is documentation/recovery evidence, not a visual or scene PASS. Native media/rigs remain private.\n")
    audit(out)
    return record

def audit(root):
    eps=root/"episodes"
    check(eps.is_dir(),"episode folder missing")
    central={"README.md","SOURCE-PROJECT.md","QA-RECOVERY.md","SYNC-WORKFLOW.md"}
    for p in root.iterdir():
        check(not p.is_symlink() and p.name in central|{"episodes","tools"},"unexpected file/folder outside docs checkpoints")
        if p.name in central:inspect_bytes(p.name,p.read_bytes())
        if p.name=="tools":
            # The reviewed validator/test contain rejection patterns and synthetic fixtures.
            # Do not accept arbitrary files hidden alongside them.
            for q in p.iterdir():
                if q.name=="__pycache__":  # local Python cache, never part of a committed package
                    check(not (root.parent.parent/".git").exists(),"local bytecode in Git checkout; use python -B")
                    continue
                check(q.name in ("checkpoint_sync.py","test_checkpoint_sync.py") and q.is_file() and not q.is_symlink(),
                      "unexpected tool payload")
                b=q.read_bytes();check(b"\x00" not in b and len(b)<=MAX_BYTES,"invalid tool text")
                ast.parse(b.decode("utf-8"))
    count=0
    for ep in sorted(eps.iterdir()):
        check(ep.is_dir() and ep.name in EPISODES and not ep.is_symlink(),"invalid episode scope")
        check({p.name for p in ep.iterdir()}=={"LATEST.json","LATEST.md","checkpoints"}
              and not any(p.is_symlink() for p in ep.iterdir()),"unexpected file outside immutable episode checkpoints")
        inspect_bytes("LATEST.md",(ep/"LATEST.md").read_bytes())
        inspect_bytes("LATEST.json",(ep/"LATEST.json").read_bytes())
        pointers=json.loads((ep/"LATEST.json").read_text())
        check(pointers["episode"]==ep.name and pointers["checkpoint_path"]=="checkpoints/"+pointers["checkpoint_id"],"invalid latest pointer")
        latest=ep/pointers["checkpoint_path"]
        check(latest.is_dir(),"latest checkpoint missing")
        latest_record=json.loads((latest/"CHECKPOINT.json").read_text())
        check(pointers["payload_file_count"]==latest_record["payload_file_count"]
              and pointers["producer_manifest_sha256"]==latest_record["producer_manifest_sha256"]
              and pointers["checkpoint_id"]==latest_record["checkpoint_id"],"latest pointer metadata mismatch")
        for ck in sorted((ep/"checkpoints").iterdir()):
            check(ck.is_dir() and not ck.is_symlink(),"invalid checkpoint")
            record=json.loads((ck/"CHECKPOINT.json").read_text())
            actual={}
            for p in sorted(ck.rglob("*")):
                check(not p.is_symlink(),"checkpoint symlink rejected")
                if p.is_dir() or p==ck/"CHECKPOINT.json":continue
                rel=p.relative_to(ck).as_posix();actual[rel]=inspect_bytes(rel,p.read_bytes())
            check(record["files"]==actual and record["episode"]==ep.name
                  and record["checkpoint_id"]==ck.name==sha(canonical({"episode":ep.name,"files":actual}))
                  and record["payload_file_count"]==len(actual)
                  and record["payload_bytes"]==sum(v["bytes"] for v in actual.values()),"checkpoint manifest/hash mismatch")
            data={k:(ck/k).read_bytes() for k in actual}
            m,ph=manifest_verify(data,actual)
            check(record["producer_manifest"]==m and record["producer_manifest_sha256"]==ph,"producer manifest mismatch")
            count+=len(actual)
    check(count,"no checkpoint payload")
    return count

def git(cwd,*args):
    r=subprocess.run(["git","-C",str(cwd),*args],capture_output=True,text=True,check=False)
    if r.returncode:raise Blocked("git "+args[0]+" failed; stop, use authorized coordinator (no force/retry credentials)")
    return r.stdout.strip()

def publish(stage,episode,checkout):
    """Optional authenticated official git path; connector coordinator can use prepare instead."""
    branch="jax/docs-sync"
    check(git(checkout,"branch","--show-current")==branch,"must use dedicated docs branch")
    remote=git(checkout,"remote","get-url","origin")
    check(remote in ("https://github.com/decadentnz03-svg/ro","https://github.com/decadentnz03-svg/ro.git",
                     "git@github.com:decadentnz03-svg/ro.git"),"wrong origin or embedded credentials")
    check(not git(checkout,"status","--porcelain"),"checkout must be clean")
    git(checkout,"fetch","origin","refs/heads/"+branch)
    check(git(checkout,"rev-parse","HEAD")==git(checkout,"rev-parse","FETCH_HEAD"),"branch moved: coordinate; no force")
    import tempfile
    with tempfile.TemporaryDirectory() as tmp:
        staged=Path(tmp)/"prepared";record=prepare(stage,episode,staged)
        destination=checkout/"docs/jax-sync/episodes"/episode
        source=staged/"episodes"/episode
        checkpoint_id=record["checkpoint_id"];fresh=destination/"checkpoints"/checkpoint_id
        if fresh.exists():
            audit(checkout/"docs/jax-sync")
            check(json.loads((fresh/"CHECKPOINT.json").read_text())["files"]==record["files"],"checkpoint collision")
        else:
            fresh.parent.mkdir(parents=True,exist_ok=True)
            shutil.copytree(source/"checkpoints"/checkpoint_id,fresh)
        for name in ("LATEST.json","LATEST.md"):shutil.copyfile(source/name,destination/name)
    audit(checkout/"docs/jax-sync")
    scope=f"docs/jax-sync/episodes/{episode}"
    git(checkout,"add","--",scope)
    if not git(checkout,"diff","--cached","--name-only"):return "unchanged checkpoint"
    git(checkout,"commit","-m",f"Checkpoint {episode} {checkpoint_id[:12]}","--",scope)
    commit=git(checkout,"rev-parse","HEAD")
    git(checkout,"push","origin","HEAD:refs/heads/"+branch) # never force
    check(git(checkout,"ls-remote","origin","refs/heads/"+branch).split()[0]==commit,"remote readback mismatch")
    return commit

def main():
    p=argparse.ArgumentParser(description=__doc__);sp=p.add_subparsers(dest="mode",required=True)
    for mode in ("dry-run","prepare","publish"):
        q=sp.add_parser(mode);q.add_argument("--stage",type=Path,required=True);q.add_argument("--episode",choices=sorted(EPISODES),required=True)
        if mode=="prepare":q.add_argument("--out",type=Path,required=True)
        if mode=="publish":q.add_argument("--checkout",type=Path,required=True)
    q=sp.add_parser("audit");q.add_argument("--root",type=Path,required=True)
    a=p.parse_args()
    if a.mode=="audit":print(f"Doc audit OK; {audit(a.root)} payload files.")
    elif a.mode=="publish":print(publish(a.stage,a.episode,a.checkout))
    else:
        rec=prepare(a.stage,a.episode,getattr(a,"out",None))
        print(json.dumps({k:v for k,v in rec.items() if k!="files"},ensure_ascii=False,indent=2))

if __name__=="__main__":
    try:main()
    except (Blocked,ValueError,KeyError,TypeError,OSError) as exc:
        print(f"BLOCKED: {exc}",file=sys.stderr);sys.exit(2)
