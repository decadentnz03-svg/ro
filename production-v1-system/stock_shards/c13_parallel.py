#!/usr/bin/env python3
"""Exact C13 nonrender evidence collection and aggregate; no production stage approval."""
import argparse, hashlib, json, math, os, pathlib, re, shutil, subprocess, sys, tempfile, gzip
from pathlib import Path
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent))
import v1, style_guard as style, family_policy as family, cinematic_guard as cinema
NATIVE="1d7a9f7e27979b960b299a7184adffe44deb3d876203658c9654e4f023f89ec2"
SPEC="45c729b4513bdfe5f0fe094af28e76c33d02064b7c2ea19b3a043f3520e1ec46"
INVENTORY="f93612ff0d6406e6025f24d4eccf8c33a1f36b479eb8904bb6acf7d13e62bb62"
COLLECTOR="0c16bb9720991ec36acbf2967c79628aa5dd76dac872a72eb2109cc156a148b9"
V1="684db5545c178356e17bc5ff816e7f5204aca3a7f57744adf71defadd19c0abb"
FULL=[0,169]
SHARDS={"00":(0,42),"01":(43,84),"02":(85,126),"03":(127,169)}
DYNAMIC=("frames","diagnostics","cinematic")
RANGE=("frame_range","blender_first_frame")
REPO="decadentnz03-svg/ro"
BRANCH="refs/heads/jax-family/de-ch-20270101/ep02-c13-production-s01"
STATIC={"schema","method","native_sha256","inventory_sha256","actor_identities","roles","prop_anchors","cameras","fps","resolution","engine","camera_render_mapping","limits"}

def need(x,msg):
    if not x: raise ValueError(msg)
def hash_file(p):
    return v1.digest(p)
def data(x):
    return v1.data_bytes(x)
def read(p):
    return json.loads(p.read_text(),object_pairs_hook=no_duplicate)
def no_duplicate(pairs):
    d={}
    for k,v in pairs:
        need(k not in d,"duplicate JSON key: "+k);d[k]=v
    return d
def sig(p):return hashlib.sha256(data(p)).hexdigest()
def git(*args):
    return subprocess.check_output(["git",*args],text=True).strip()
def cfg(root):
    s=read(root/"spec.json"); clock=read(root/s["source_clock"])
    need(hash_file(root/"spec.json")==SPEC and hash_file(root/s["native_blend"])==NATIVE and hash_file(root/s["inventory"])==INVENTORY,"changed frozen inputs")
    need(hash_file(HERE.parent/"style_collect.py")==COLLECTOR and hash_file(HERE.parent/"v1.py")==V1,"changed stock tool")
    need(v1.profile(s,clock)==tuple(FULL) and s["blender_first_frame"]==1,"changed full clock")
    subprocess.run(["sha256sum","--check","PREPARE_SHA256SUMS"],cwd=root,check=True)
    subprocess.run(["sha256sum","--check","EP02_STOCK_TOOL_SHA256SUMS"],cwd=root.parent.parent,check=True)
    return s,clock
def variant(spec,shard):
    lo,hi=SHARDS[shard]
    return {**spec,"output_ordinals":[lo,hi],"blender_first_frame":spec["blender_first_frame"]+lo-spec["output_ordinals"][0]}
def env():
    e=os.environ
    need(e["GITHUB_ACTIONS"]=="true" and e["RUNNER_ENVIRONMENT"]=="github-hosted","not actual hosted GitHub runner")
    need(e["GITHUB_REPOSITORY"]==REPO and e["GITHUB_REF"]==BRANCH and git("rev-parse","HEAD")==e["GITHUB_SHA"],"wrong exact repository/commit/ref")
    return e
def job_readback(p,shard,terminal=False,runner=None,jobid=None):
    e=env()
    jobs=read(p)["jobs"]
    match=[x for x in jobs if x["name"]=="stock-shard-"+shard and x["head_sha"]==e["GITHUB_SHA"] and x["run_id"]==int(e["GITHUB_RUN_ID"]) and x["run_attempt"]==int(e["GITHUB_RUN_ATTEMPT"])]
    need(len(match)==1,"actual provider matching job missing/duplicate")
    j=match[0]
    need(type(j["id"]) is int and j["id"]>0 and "ubuntu-22.04" in j["labels"],"wrong standard job")
    need(j["status"]==("completed" if terminal else "in_progress") and (not terminal or j["conclusion"]=="success"),"actual job isn't required state")
    if runner is not None:need(j["runner_name"]==runner and runner,"actual runner identity mismatch")
    if jobid is not None:need(jobid==j["id"],"actual job ID changed")
    return j
def snapshot_check(a,spec,shard):
    v=variant(spec,shard)
    need(set(a)==STATIC|set(DYNAMIC)|set(RANGE),"stock snapshot schema changed")
    need(a["method"]=="actual-loaded-blender-style-v1" and a["schema"]==1 and a["native_sha256"]==NATIVE and a["inventory_sha256"]==INVENTORY,"actual native identity changed")
    need(a["frame_range"]==v["output_ordinals"] and a["blender_first_frame"]==v["blender_first_frame"] and a["fps"]=="30/1" and a["resolution"]==v["resolution"] and a["engine"]==v["engine"],"actual shard mapping wrong")
    expected={str(n) for n in range(v["output_ordinals"][0],v["output_ordinals"][1]+1)}
    need(all(set(a[k])==expected for k in DYNAMIC),"actual shard frame keys incomplete/non-exact")
    return a
def manifest(dir,paths):
    need(all(p.is_file() and p.parent==dir and not p.is_symlink() for p in paths),"invalid return file")
    (dir/"SHA256SUMS").write_text("".join(f"{hash_file(p)}  {p.name}\n" for p in sorted(paths)))
def pack(src,out):
    with src.open("rb") as fi, (out/"native.json.gz").open("wb") as fo:
        with gzip.GzipFile(fileobj=fo,mode="wb",filename="",mtime=0,compresslevel=9) as z:shutil.copyfileobj(fi,z)
    # Current actual evidence is normally far below limit. Split if necessary.
    tmp=out/"native.json.gz"
    with tmp.open("rb") as f:
        i=0
        while True:
            b=f.read(40*1024*1024)
            if not b:break
            (out/f"native.json.gz.part-{i:03d}").write_bytes(b);i+=1
    tmp.unlink()
def unpack(dir):
    manifestfile=dir/"SHA256SUMS"
    rows={}
    for line in manifestfile.read_text().splitlines():
        m=re.fullmatch(r"([0-9a-f]{64})  ([A-Za-z0-9_.-]+)",line)
        need(m is not None,"malformed manifest")
        h,n=m.groups();need(n not in rows and n!="SHA256SUMS","duplicate manifest path");rows[n]=h
        need(hash_file(dir/n)==h,"returned payload digest mismatch")
    partnames=sorted(n for n in rows if re.fullmatch(r"native\.json\.gz\.part-\d{3}",n))
    need(partnames==[f"native.json.gz.part-{i:03d}" for i in range(len(partnames))] and partnames,"ordered gap-free native parts required")
    expected={"shard-report.json","collection-spec.json","actual-runner-runtime.json","provider-repository-readback.json","provider-current-job-readback.json"}|set(partnames)
    need(set(rows)==expected and {p.name for p in dir.iterdir()}==expected|{"SHA256SUMS"},"unexpected/missing generated shard files")
    raw=gzip.decompress(b"".join((dir/n).read_bytes() for n in partnames))
    result=json.loads(raw,object_pairs_hook=no_duplicate)
    need(raw==data(result),"noncanonical stock serialization")
    return result,hashlib.sha256(raw).hexdigest()
def return_ref(shard,e):
    return f"refs/heads/jax-family/de-ch-20270101/ep02-c13-stock-return-{e['GITHUB_RUN_ID']}-{e['GITHUB_RUN_ATTEMPT']}-{shard}"
def collect(args):
    e=env();root=args.root.resolve();s,_=cfg(root)
    shard=args.shard
    need(shard in SHARDS,"unknown shard")
    out=args.out.resolve();out.mkdir(parents=True,exist_ok=False)
    repo=read(args.repo)
    need(repo["full_name"]==REPO and repo["private"] is False and repo["visibility"]=="public","wrong public repository")
    j=job_readback(args.jobs,shard,runner=e["RUNNER_NAME"])
    runtime={"repository":REPO,"ref":BRANCH,"commit":e["GITHUB_SHA"],"run":e["GITHUB_RUN_ID"],"attempt":e["GITHUB_RUN_ATTEMPT"],"job":"stock-shard-"+shard,"actual_job_id":j["id"],"runner_name":e["RUNNER_NAME"],"runner_environment":e["RUNNER_ENVIRONMENT"],"runner_labels":j["labels"],"repo_visibility":repo["visibility"],"blender":subprocess.check_output(["blender","--version"],text=True).splitlines()[0],"blender_binary_sha256":hash_file(Path(shutil.which("blender")).resolve()),"stage":"actual stock shard collection only; no image or V1.1 lock"}
    need(runtime["blender"]=="Blender 4.3.2" and runtime["blender_binary_sha256"]=="23fa8e83d8152f11246d7172819baa5a00e8e1e706dbc204cc85912db3f368c4","unexpected Blender binary")
    runtime["graphics_probe"]=subprocess.check_output(["xvfb-run","-a","glxinfo","-B"],text=True)
    local=variant(s,shard)
    # The canonical job inputs and manifest are byte-unchanged in checkout. Independent temporary copy only.
    with tempfile.TemporaryDirectory(dir=e["RUNNER_TEMP"],prefix=f"stock-{shard}-") as work:
        work=Path(work); copy=work/"scene";shutil.copytree(root,copy)
        (copy/"spec.json").write_bytes(data(local))
        need({k:v for k,v in read(copy/"spec.json").items() if k not in ("output_ordinals","blender_first_frame")}=={k:v for k,v in s.items() if k not in ("output_ordinals","blender_first_frame")},"unexpected spec delta")
        native=work/"actual-native.json"
        subprocess.run([sys.executable,str(HERE.parent/"v1.py"),"style-collect",str(copy),str(native),"--threads","2"],check=True)
        a=snapshot_check(read(native),s,shard)
        need(hash_file(root/"spec.json")==SPEC and hash_file(root/s["native_blend"])==NATIVE,"canonical inputs mutated")
        report={"schema":1,"shard":shard,"range":a["frame_range"],"blender_first_frame":a["blender_first_frame"],"native_sha256":NATIVE,"inventory_sha256":INVENTORY,"full_spec_sha256":SPEC,"collection_spec_sha256":sig(local),"native_evidence_sha256":hash_file(native),"stock_collector_sha256":COLLECTOR,"stock_v1_sha256":V1,"static_sha256":sig({k:a[k] for k in STATIC}),"frames":len(a["frames"]),"rendered_frames":0,"job_id":j["id"],"return_ref":return_ref(shard,e)}
        pack(native,out)
        (out/"collection-spec.json").write_bytes(data(local))
        (out/"shard-report.json").write_bytes(data(report))
    (out/"actual-runner-runtime.json").write_bytes(data(runtime))
    shutil.copyfile(args.repo,out/"provider-repository-readback.json")
    shutil.copyfile(args.jobs,out/"provider-current-job-readback.json")
    manifest(out,list(out.iterdir()))
    # Decode exact packed bytes again before returning.
    decoded,h=unpack(out)
    need(h==report["native_evidence_sha256"] and decoded==a,"shard packing changed native evidence")
def combine(s,snapshots):
    need(set(snapshots)==set(SHARDS),"four exact shard keys required")
    base=None; merged={k:{} for k in DYNAMIC};nextn=0
    for sh in SHARDS:
        a=snapshot_check(snapshots[sh],s,sh)
        lo,hi=SHARDS[sh];need(lo==nextn,"range gap or overlap");nextn=hi+1
        static={k:a[k] for k in STATIC}
        if base is None:base=static
        else:need(base==static,"cross-shard static/identity/clock differs")
        for key in DYNAMIC:
            need(not (set(merged[key])&set(a[key])),"duplicate actual ordinal")
            merged[key].update(a[key])
    need(nextn==170 and all(set(d)=={str(i) for i in range(170)} for d in merged.values()),"full coverage mismatch")
    return {**base,**merged,"frame_range":FULL,"blender_first_frame":s["blender_first_frame"]}
def global_assess(root,s,clock,snap):
    c=read(root/s["style_contract"]);inv=read(root/s["inventory"]);donor=read(root/s["donor_snapshot"]);deps=set(s["dependencies"])
    family.language(root,c,s,deps);family.family_roles(root,c,s,deps)
    active=style.native_cast_required(root,s,c,clock,deps,inv,snap,donor)
    style.donor_coverage(root,s,c,deps,donor,set(c["targets"]))
    need(snap["actor_identities"]==read(root/"C13-targeted-oneframe-stock.json")["actor_identities"],"active scene identities changed from exact C12 saved oneframe")
    unchanged={"Redhead","DAD_TANK","fam.grandmother","purple.short-dark","purple.long-brown","purple.blond-leader"}
    expected_six={"blue.blond","blue.long-dark","yellow.dark-short","yellow.rust-hair","red.blond-long","red.rust-hair"}
    need(active==unchanged|expected_six and set(donor["actor_identities"])-active=={"MOM_REAL"},"source active12/full13 scope changed")
    for a in unchanged:need(snap["actor_identities"][a]==donor["actor_identities"][a],"actual preserved donor identity mismatch")
    for a in expected_six:
        need(all(snap["actor_identities"][a][k]==donor["actor_identities"][a][k] for k in ("rig","skin","hair","face")) and all(snap["actor_identities"][a][k]!=donor["actor_identities"][a][k] for k in ("wardrobe_design","wardrobe_appearance")),"actual intended costume/identity mismatch")
    need(snap["roles"]=={a:x["parts"] for a,x in inv["actors"].items()} and snap["cameras"]==inv["cameras"] and snap["prop_anchors"]==inv["prop_anchors"],"actual global inventory mismatch")
    for fr in snap["frames"].values():
        need(set(fr["fixed"]["cast"])==active and set(fr["fixed"]["prop_motion"])==set(inv["prop_anchors"]) and fr["fixed"]["active_camera"] in inv["cameras"] and set(fr["art"])==set(inv["art"]),"actual frame inventory mismatch")
    anchors=[]
    for x in c["role_anchors"]:
        if x["scene"]==s["scene"]:
            n=x["output_ordinal"];need(0<=n<=169,"role anchor outside scene")
            a=c["mapping"][x["role"]]["actor"]
            pos=snap["frames"][str(n)]["fixed"]["actor_anchors"][a][x["part_id"]]
            err=math.dist(pos,x["expected_world_xyz"]);need(err<=x["tolerance"],"actual role anchor differs")
            anchors.append({"actor":a,"role":x["role"],"output_ordinal":n,"error":err,"tolerance":x["tolerance"]})
    ep=read(root/"C12-expression-source-ledger-plan.json");actual_ep=read(root/"C13-actual-expression-fx-retest.json")
    need(actual_ep["native_sha256"]==NATIVE and actual_ep["source_plan_sha256"]==hash_file(root/"C12-expression-source-ledger-plan.json") and not actual_ep["failures"] and len(actual_ep["actual_rows"])==170,"actual current expression/FX prerequisite")
    need(all(x["ordinal"]==n and x["source_ordinal"]==clock["output_to_source_ordinal"][n] for n,x in enumerate(actual_ep["actual_rows"])),"actual expression source-clock coverage")
    localcam=read(root/"C13-actual-source-camera-retest.json")
    need(localcam["native_sha256"]==NATIVE and not localcam["failures"] and len(localcam["all170_actual_cinematic"])==170,"current actual source camera preflight absent")
    for n in range(170):
        actual=snap["cinematic"][str(n)]["camera"];refcam=localcam["all170_actual_cinematic"][n]["cinematic"]["camera"]
        need(actual["active"]==refcam["active"] and actual["type"]==refcam["type"] and math.dist(actual["position"],refcam["position"])<1e-5 and math.dist(actual["forward"],refcam["forward"])<1e-5 and math.dist(actual["up"],refcam["up"])<1e-5 and abs(actual["lens"]-refcam["lens"])<1e-5,"actual current provider camera differs from verified source fit")
    style.asset_checks(root,inv,read(root/s["asset_ledger"]))
    report=cinema.assess(root,s,clock,read(root/s["cinematic_plan"]),snap,deps)
    return {"cinematic":report,"active_roles":sorted(active),"actual_role_anchors":anchors,"status":"FULL actual merged stock numerical cinematic and role/identity/asset scopes; physical candidate adjudication and stock init still pending."}
def merge(args):
    e=env();root=args.root.resolve();s,clock=cfg(root);out=args.out.resolve();out.mkdir(parents=True,exist_ok=False)
    repo=read(args.repo);need(repo["full_name"]==REPO and repo["private"] is False and repo["visibility"]=="public","wrong repo")
    snapshots={};receipts=[];runtimes=[];binary=None
    with tempfile.TemporaryDirectory(dir=e["RUNNER_TEMP"],prefix="stock-aggregate-") as temp:
        temp=Path(temp)
        for sh in SHARDS:
            ref=return_ref(sh,e)
            j=job_readback(args.jobs,sh,terminal=True)
            # Read only exact generated ref, no checkout or running code from shard branch.
            subprocess.run(["git","fetch","--no-tags","--depth=1","origin",ref],check=True)
            commit=git("rev-parse","FETCH_HEAD")
            parents=[l.split()[1] for l in git("cat-file","-p",commit).splitlines() if l.startswith("parent ")]
            need(parents==[e["GITHUB_SHA"]],"unexpected shard parent lineage")
            prefix=f"returned-stock-shards/{e['GITHUB_RUN_ID']}-{e['GITHUB_RUN_ATTEMPT']}/{sh}"
            changed=git("diff","--name-only",e["GITHUB_SHA"],commit).splitlines()
            need(changed and all(p.startswith(prefix+"/") and "/" not in p[len(prefix)+1:] for p in changed),"shard changed non-return input")
            folder=temp/sh;folder.mkdir()
            for p in changed:
                name=p[len(prefix)+1:]
                with (folder/name).open("xb") as f:subprocess.run(["git","show",f"{commit}:{p}"],stdout=f,check=True)
            a,h=unpack(folder);snapshot_check(a,s,sh)
            r=read(folder/"shard-report.json");rt=read(folder/"actual-runner-runtime.json")
            collection=read(folder/"collection-spec.json")
            need(collection==variant(s,sh) and hash_file(folder/"collection-spec.json")==sig(collection),"nonexact shard spec")
            expected_report={"schema":1,"shard":sh,"range":a["frame_range"],"blender_first_frame":a["blender_first_frame"],"native_sha256":NATIVE,"inventory_sha256":INVENTORY,"full_spec_sha256":SPEC,"collection_spec_sha256":sig(collection),"native_evidence_sha256":h,"stock_collector_sha256":COLLECTOR,"stock_v1_sha256":V1,"static_sha256":sig({k:a[k] for k in STATIC}),"frames":len(a["frames"]),"rendered_frames":0,"job_id":j["id"],"return_ref":ref}
            need(r==expected_report,"shard report not exact data")
            repos=read(folder/"provider-repository-readback.json");need(repos["full_name"]==REPO and repos["private"] is False and repos["visibility"]=="public","shard provider repo")
            prior=job_readback(folder/"provider-current-job-readback.json",sh,runner=j["runner_name"],jobid=j["id"])
            need(rt["actual_job_id"]==j["id"] and rt["job"]==j["name"] and rt["runner_name"]==j["runner_name"]==prior["runner_name"] and rt["runner_labels"]==prior["labels"] and rt["runner_environment"]=="github-hosted" and rt["repo_visibility"]=="public" and rt["repository"]==REPO and rt["ref"]==BRANCH and rt["commit"]==e["GITHUB_SHA"] and rt["run"]==e["GITHUB_RUN_ID"] and rt["attempt"]==e["GITHUB_RUN_ATTEMPT"] and rt["blender"]=="Blender 4.3.2" and re.fullmatch(r"[0-9a-f]{64}",rt["blender_binary_sha256"]),"runtime/actual job mismatch")
            if binary is None:binary=rt["blender_binary_sha256"]
            else:need(binary==rt["blender_binary_sha256"],"Blender binary differs across actual shards")
            snapshots[sh]=a;runtimes.append(rt)
            receipts.append({**r,"return_commit":commit,"manifest_sha256":hash_file(folder/"SHA256SUMS"),"terminal_job_id":j["id"],"terminal_status":j["status"],"terminal_conclusion":j["conclusion"],"runner_name":j["runner_name"]})
        merged=combine(s,snapshots)
        # Preserve authentic complete provider data even if a numerical stock gate fails;
        # the final workflow step fails explicitly after the evidence is returned.
        try:
            checks=global_assess(root,s,clock,merged); gate_ok=True
        except (ValueError, KeyError, TypeError, AssertionError) as ex:
            checks={"status":"FAIL_ACTUAL_GLOBAL_STOCK_NUMERICAL_SCOPE","error_type":type(ex).__name__,"error":str(ex)};gate_ok=False
        p=temp/"native.json";p.write_bytes(data(merged));h=hash_file(p)
        pack(p,out)
    shutil.copyfile(args.repo,out/"provider-repository-readback.json")
    shutil.copyfile(args.jobs,out/"provider-completed-shard-jobs.json")
    report={"native_sha256":NATIVE,"native_evidence_sha256":h,"frames":170,"rendered_frames":0,"scope":"actual stock native evidence four shards, exact whole-source scene numerical role/cinematic preflight; independent physical candidate decisions and full stock init not yet complete.","checks":checks,"global_numerical_gate_ok":gate_ok,"shards":receipts}
    (out/"prepare-result.json").write_bytes(data(report))
    (out/"actual-runner-runtime.json").write_bytes(data({"repository":REPO,"ref":BRANCH,"commit":e["GITHUB_SHA"],"run":e["GITHUB_RUN_ID"],"attempt":e["GITHUB_RUN_ATTEMPT"],"stage":"parallel four actual provider collections aggregated, NO render/V1.1 lock","runner_environment":"github-hosted","blender_binary_sha256":binary,"shards":runtimes}))
    manifest(out,list(out.iterdir()))
    print(f"merged 170 actual stock ordinal rows across 4 verified completed standard jobs; SHA256={h}; numeric gate={gate_ok}; no render.")
def main():
    p=argparse.ArgumentParser();p.add_argument("mode",choices=["collect","merge"]);p.add_argument("--root",type=Path,required=True);p.add_argument("--out",type=Path,required=True);p.add_argument("--repo",type=Path,required=True);p.add_argument("--jobs",type=Path,required=True);p.add_argument("--shard",choices=list(SHARDS))
    a=p.parse_args();need((a.mode=="collect")==bool(a.shard),"shard argument only collection");(collect if a.mode=="collect" else merge)(a)
if __name__=="__main__":main()
