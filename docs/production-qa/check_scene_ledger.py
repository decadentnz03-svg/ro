#!/usr/bin/env python3
"""Semantic-scene companion. Legacy v1.2 shot gate remains unchanged for history."""
import argparse
import hashlib
import json
import math
import subprocess
import sys
from fractions import Fraction
from pathlib import Path

import jsonschema
from PIL import Image

from check_ledger import (
    Gate, Blocked, require, basis, digest, signed, stamp_utc, assert_authority,
    by_id, shot_plan, approval_snapshot, snapshot_time, attempt_receipt,
    render_track_digest,
)

PHASE_FIELDS = ("cause_and_effect", "actor_and_prop", "hand_owner_before_contact_transfer_release_after",
                "hand_prop_relative_motion_and_deformation", "native_attachment_and_distal_endpoint",
                "root_vs_ground_background_camera", "left_foot_plant_lift_land_gap_slip",
                "right_foot_plant_lift_land_gap_slip", "visibility_or_source_exception")


def scene_plan(scene):
    return {k: v for k,v in scene.items() if k not in ("v1","v2","v1_attempts","v2_attempts")}


def scene_preflight_record(l):
    return {"episode":l["episode"],"authority":l["authority"],"source":l["source"],"base":l["base"],
            "scene_partition":[{k:v for k,v in scene_plan(s).items() if k!="intent_sheet"} for s in l["scenes"]],
            "shot_partition":[{k:s[k] for k in ("id","first","last")} for s in l["shots"]],
            "cast_variants":l["cast_variants"], **l["preflight"]}


def scene_spec_record(l,scene):
    shots={s["id"]:s for s in l["shots"]}
    used=[shots[x] for x in scene["shot_ids"]]
    def select(rows,key):
        ids={x for shot in used for x in (shot.get(key) or [])}
        return [r for r in rows if r["id"] in ids]
    return {"episode":l["episode"],"preflight_basis_sha256":basis(scene_preflight_record(l)),
            "scene_plan":scene_plan(scene),"shot_plans":[shot_plan(s) for s in used],
            "cast_variants":select(l["cast_variants"],"cast_variants"),
            "motion_library":select(l["motion_library"],"motion_ids"),"assets":select(l["assets"],"asset_ids")}


def internal_record(shot,version):
    return {"plan":shot_plan(shot),"version":version,"proof":shot[version.lower()]}


def scene_record(l,scene,version):
    shots={s["id"]:s for s in l["shots"]}
    ids=set(scene["shot_ids"])
    return {"episode":l["episode"],"authority":l["authority"],"version":version,"plan":scene_plan(scene),
            "preflight_basis_sha256":basis(scene_preflight_record(l)),
            "scene_spec_basis_sha256":basis(scene_spec_record(l,scene)),
            "attempt_history":scene[version.lower()+"_attempts"],
            "internal_shots":[internal_record(shots[x],version) for x in scene["shot_ids"]],
            "internal_cuts":[c for c in l["cuts"] if c["version"]==version and c["left_shot"] in ids and c["right_shot"] in ids],
            "issues":[i for i in l["issues"] if i["version"]==version and i["scene_id"]==scene["id"]],
            **scene[version.lower()]}


def boundary_record(l,c):
    return {"episode":l["episode"],"authority":l["authority"],
            "preflight_basis_sha256":basis(scene_preflight_record(l)),**c}


def scene_delivery_record(l,version):
    release=l["v1_lock"] if version=="V1" else l["v2_release"]["delivery"]
    r={"episode":l["episode"],"authority":l["authority"],"version":version,
       "preflight_basis_sha256":basis(scene_preflight_record(l)),
       "scene_bases":[basis(scene_record(l,s,version)) for s in l["scenes"]],
       "boundary_bases":[basis(boundary_record(l,c)) for c in l["scene_boundaries"] if c["version"]==version],
       "issue_bases":[basis(i) for i in l["issues"] if i["version"]==version],**release}
    if version=="V2":
        r["polish_changes"]=l["v2_release"]["polish_changes"]
        r["v1_delivery_basis_sha256"]=basis(scene_delivery_record(l,"V1"))
    return r


def scene_track_digest(manifest):
    return render_track_digest({**manifest,"shot_id":manifest["scene_id"]})


def pair_signature(row):
    return (row["ordinal"],row["source_pts"],Fraction(row["source_elapsed"]),Fraction(row["render_elapsed"]),
            row["source"]["sha256"],row["render"]["sha256"],row.get("v1",{}).get("sha256"))


def exact_scene_pairs(manifest,scene,version,source_hash,rows_by_shot):
    require((manifest["source_sha256"],manifest["scene_id"],manifest["version"])==
            (source_hash,scene["id"],version),"scene pair identity mismatch")
    expected=[(sid,row) for sid in scene["shot_ids"] for row in rows_by_shot[sid]]
    actual=manifest["rows"]
    require([r["ordinal"] for r in actual]==list(range(scene["first"],scene["last"]+1))
            and len(actual)==len(expected),"scene must include all exact source ordinals")
    for row,(sid,reference) in zip(actual,expected):
        require(row["shot_id"]==sid and pair_signature(row)==pair_signature(reference),
                "scene pair mismatches internal shot bytes/timing")


def media_timeline(path):
    """Decode frame metadata via ffprobe; a nonempty text/placeholder is not video proof."""
    result=subprocess.run(["ffprobe","-v","error","-show_streams","-show_frames",
                           "-show_entries","stream=index,codec_type,width,height,time_base:frame=media_type,stream_index,best_effort_timestamp",
                           "-of","json",str(path)],capture_output=True,text=True,timeout=180,check=False)
    require(result.returncode==0,"actual decodable video required")
    data=json.loads(result.stdout)
    streams=data.get("streams",[])
    videos=[s for s in streams if s.get("codec_type")=="video"]
    require(len(videos)==1,"exactly one video stream required")
    v=videos[0]; tb=Fraction(v["time_base"])
    frames=[int(f["best_effort_timestamp"]) for f in data.get("frames",[])
            if f.get("media_type")=="video" and f["stream_index"]==v["index"]]
    require(tb>0 and frames and all(b>a for a,b in zip(frames,frames[1:])),
            "actual decoded video frames and monotonic PTS required")
    require(v["width"]>0 and v["height"]>0,"invalid decoded video size")
    return {"pts":frames,"time_base":tb,"elapsed":[(f-frames[0])*tb for f in frames],
            "size":(v["width"],v["height"]),"has_audio":any(s.get("codec_type")=="audio" for s in streams)}


def compose_rgb(source_path, render_path):
    """Deterministic actual-pair composition. No text/crop/grade inside proof."""
    with Image.open(source_path) as src:
        left=src.convert("RGB")
    with Image.open(render_path) as ren:
        right=ren.convert("RGB")
    if left.size!=right.size:
        left=left.resize(right.size,Image.Resampling.LANCZOS)
    both=Image.new("RGB",(right.width*2,right.height))
    both.paste(left,(0,0));both.paste(right,(right.width,0))
    return both


def decoded_pixel_hashes(path):
    # Framehash processes decoded RGB24 without streaming uncompressed video into memory.
    result=subprocess.run(["ffmpeg","-v","error","-threads","2","-noautorotate","-i",str(path),
                           "-map","0:v:0","-an","-fps_mode","passthrough","-pix_fmt","rgb24",
                           "-c:v","rawvideo","-threads","2","-f","framehash","-hash","sha256","-"],
                          capture_output=True,text=True,timeout=240,check=False)
    require(result.returncode==0,"actual RGB frame decode failed")
    rows=[line.split(",")[-1].strip() for line in result.stdout.splitlines() if line and not line.startswith("#")]
    require(rows and all(len(x)==64 and all(c in "0123456789abcdef" for c in x) for x in rows),"decoded RGB frame hashes unavailable")
    return rows


class SceneGate(Gate):
    def __init__(self,l,root):
        super().__init__(l,root)
        self.scene_ids=by_id(l["scenes"],"scene")
        self.shot_ids=by_id(l["shots"],"shot")
        self.phase_sheets={}
        self.media_cache={}
        self.image_cache={}
        self.pixel_cache={}
        self.scene_rows={}
        self.spec_cache={}
        self.preflight_qa=None
        require(all(i["scene_id"] in self.scene_ids and i["shot_id"] in self.scene_ids[i["scene_id"]]["shot_ids"]
                    for i in l["issues"]),"issue must belong to declared scene/right shot")

    def file(self,record):
        path=super().file(record)
        require(path.stat().st_size>0,f"empty evidence: {record['path']}")
        return path

    def probe(self,record):
        path=self.file(record)
        key=record["sha256"]
        if key not in self.media_cache:
            self.media_cache[key]=media_timeline(path)
        return self.media_cache[key]

    def clip(self,record,first,last,factor=Fraction(1),silent=False):
        m=self.probe(record)
        expected=[(Fraction(self.frames[i]["elapsed"])-Fraction(self.frames[first]["elapsed"]))*factor
                  for i in range(first,last+1)]
        require(m["elapsed"]==expected,"actual clip missing frames or wrong displayed PTS/cadence")
        require(not silent or not m["has_audio"],"comparison must be silent")
        return m

    def image(self,record,source=False):
        p=self.file(record)
        key=record["sha256"]
        if key not in self.image_cache:
            with Image.open(p) as im:
                size=im.size; im.verify()
            with Image.open(p) as im:
                pixels=hashlib.sha256(im.convert("RGB").tobytes()).hexdigest()
            require(size[0]>0 and size[1]>0,"empty image")
            self.image_cache[key]=(size,pixels)
        (w,h),pixels=self.image_cache[key]
        sw,sh=self.l["source"]["width"],self.l["source"]["height"]
        require((w,h)==(sw,sh) if source else w*sh==h*sw,"frame aspect/source size changed")
        return pixels

    def pixels(self,record):
        path=self.file(record);key=record["sha256"]
        if key not in self.pixel_cache:self.pixel_cache[key]=decoded_pixel_hashes(path)
        return self.pixel_cache[key]

    def check_scene_decoded_frames(self,scene,proof,aggregate):
        original=self.pixels(self.l["source"]["video"])
        rendered=self.pixels(proof["full_scene_render"])
        require(len(original)==len(self.frames) and len(rendered)==len(aggregate["rows"]),"actual decoded source/render frame count mismatch")
        for j,row in enumerate(aggregate["rows"]):
            require(self.image(row["source"],True)==original[row["ordinal"]],"source witness image pixels not actual decoded source frame")
            require(self.image(row["render"])==rendered[j],"render witness image pixels not actual decoded whole-scene clip frame")

    def check_comparison_pixels(self,proof,aggregate):
        expected=[];size=None
        for row in aggregate["rows"]:
            composite=compose_rgb(self.file(row["source"]),self.file(row["render"]))
            if size is None:size=composite.size
            require(composite.size==size,"comparison scene frame dimensions changed")
            expected.append(hashlib.sha256(composite.tobytes()).hexdigest())
        for key in ("normal_silent_comparison","slow_comparison"):
            require(self.probe(proof[key])["size"]==size and self.pixels(proof[key])==expected,
                    f"{key}: decoded comparison pixels not deterministic actual source|render pairs")

    def check_source_context(self,scene,sheet):
        c=sheet["source_context"];a=scene["lead_in"]["first"] if scene["lead_in"] else scene["first"]
        b=scene["payoff"]["last"] if scene["payoff"] else scene["last"]
        m=self.read(c["frames"])
        require((m["source_sha256"],m["scene_id"],m["first"],m["last"])==(self.source_hash,scene["id"],a,b),
                "source context identity/range mismatch")
        rows=m["rows"];require([r["ordinal"] for r in rows]==list(range(a,b+1)),"source context lacks actual full scene/lead-in/payoff frames")
        actual=self.pixels(self.l["source"]["video"])
        require(len(actual)==len(self.frames),"decoded source frame count mismatch")
        for r in rows:
            i=r["ordinal"];f=self.frames[i]
            require(r["source_pts"]==f["pts"] and Fraction(r["elapsed"])==Fraction(f["elapsed"])
                    and self.image(r["source"],True)==actual[i],"source context frame bytes/timing not actual decoded source")
        self.clip(c["normal_silent_clip"],a,b,silent=True)
        require(self.probe(c["normal_silent_clip"])["size"]==(self.l["source"]["width"],self.l["source"]["height"])
                and self.pixels(c["normal_silent_clip"])==actual[a:b+1],"source context playback not actual source sequence")
        factor=Fraction(c["slow_factor"]);require(factor>1,"source context slow factor must exceed one")
        self.clip(c["slow_silent_clip"],a,b,factor,silent=True)
        require(self.probe(c["slow_silent_clip"])["size"]==(self.l["source"]["width"],self.l["source"]["height"])
                and self.pixels(c["slow_silent_clip"])==actual[a:b+1],"source context slow playback not actual source sequence")

    def check_episode_pixels(self,release,version):
        expected=[self.image(r["render"]) for scene in self.l["scenes"] for r in self.scene_rows[(version,scene["id"])]]
        require(self.pixels(release["full_render"])==expected,"final episode clip pixels not exact concatenation of approved scene renders")

    def source(self):
        super().source()
        m=self.probe(self.l["source"]["video"])
        require(m["size"]==(self.l["source"]["width"],self.l["source"]["height"])
                and m["time_base"]==self.timebase and m["pts"]==[f["pts"] for f in self.frames],
                "source PTS manifest does not match actual decoded video")

    def planned_scenes(self):
        last=-1; ids=[]
        for scene in self.l["scenes"]:
            a,b=scene["first"],scene["last"]
            require(a==last+1<=b<len(self.frames),"scene gap/overlap")
            shots=[self.shot_ids[sid] for sid in scene["shot_ids"]]
            require(shots and shots[0]["first"]==a and shots[-1]["last"]==b
                    and all(r["first"]==l["last"]+1 for l,r in zip(shots,shots[1:])),
                    "scene must group contiguous complete shots")
            ids.extend(scene["shot_ids"]); last=b
            lead,pay=scene["lead_in"],scene["payoff"]
            require((lead is None and a==0) or (lead and 0<=lead["first"]<=lead["last"]==a-1),
                    "scene lead-in must include adjacent source context or source start")
            require((pay is None and b==len(self.frames)-1) or
                    (pay and pay["first"]==b+1<=pay["last"]<len(self.frames)),
                    "scene payoff context missing")
        require(last==len(self.frames)-1 and ids==[s["id"] for s in self.l["shots"]],
                "scenes must partition the complete source/shot sequence")

    def validate_scene_spec(self,scene):
        require(scene["intent_sheet"],"current scene source context/intent/action preparation missing")
        pin=basis(scene_spec_record(self.l,scene))
        if self.spec_cache.get(scene["id"])==pin:return pin
        a,b=scene["first"],scene["last"];lead,pay=scene["lead_in"],scene["payoff"]
        shots=[self.shot_ids[sid] for sid in scene["shot_ids"]]
        for shot in shots:
            plan=shot_plan(shot)
            require(all(v is not None for v in plan.values()),"current scene detailed shot plan incomplete")
            for cid in shot["cast_variants"]:
                c=self.cast[cid];self.evidence(c);self.signed(c,cid)
            for mid in shot["motion_ids"]:
                m=self.moves[mid];self.evidence(m);self.signed(m,mid)
            for aid in shot["asset_ids"]:self.asset(self.assets[aid])
        sheet=self.read(scene["intent_sheet"])
        require((sheet["source_sha256"],sheet["scene_id"],sheet["first"],sheet["last"],sheet["lead_in"],sheet["payoff"])==
                (self.source_hash,scene["id"],a,b,lead,pay),"source scene sheet range mismatch")
        require(sheet["shots"]==[{"id":s["id"],"first":s["first"],"last":s["last"]} for s in shots],
                "source scene sheet shot boundary mismatch")
        viewing=sheet["source_viewing"]
        require(all(viewing[k] is True for k in ("full_source","normal_silent","slow","chronological"))
                and viewing["method"] in ("real_player","decoded_sequential_plus_tracking")
                and sheet["story_intent"].strip(),"full source scene understanding not recorded")
        phases=by_id(sheet["phases"],"action phase")
        cover=set()
        for p in phases.values():
            require(a<=p["first"]<=p["last"]<=b and
                    {p["first"],p["last"]}<=set(p["key_ordinals"])<=set(range(p["first"],p["last"]+1)),
                    "phase ranges/key ordinal mismatch")
            require(all(isinstance(p[k],str) and p[k].strip() for k in PHASE_FIELDS),
                    "source phase missing causal/contact/root/per-foot information")
            require(len(set(p["actor_ids"]))==len(p["actor_ids"]) and
                    all(isinstance(x,str) and x.strip() for x in p["actor_ids"]),"phase stable actor IDs incomplete")
            cover.update(range(p["first"],p["last"]+1))
        require(cover==set(range(a,b+1)),"scene action-phase sheet must cover all frames")
        self.check_source_context(scene,sheet)
        self.phase_sheets[scene["id"]]=sheet
        self.spec_cache[scene["id"]]=pin
        return pin

    def preflight(self):
        self.source()
        assert_authority(self.authority); self.planned_scenes()
        p=self.l["preflight"]
        require(p and p["status"]=="PASS","scene preflight not passed")
        self.evidence(p)
        self.checks(p["checks"],"preflight",always_pass=("source_bytes","exact_pts","story_intent","complete_shot_plan","map_base","asset_rules"))
        qa,root=self.signed(scene_preflight_record(self.l),"scene preflight")
        for c in self.l["cast_variants"]:
            self.evidence(c);require(self.signed(c,c["id"])[1]<=qa,"shared cast not approved before global preflight")
        self.preflight_qa=qa
        self.authorized_after["V1"]=root
        return root

    def prerequisite_ids(self,version,index):
        ep=self.l["episode"];sc=self.l["scenes"]
        return {"preflight":f"scene-preflight:{ep}","v1_delivery":f"scene-delivery:{ep}:V1" if version=="V2" else None,
                "previous_scene":f"scene:{ep}:{version}:{sc[index-1]['id']}" if index else None,
                "previous_inbound_boundary":f"scene-boundary:{ep}:{version}:{sc[index-2]['id']}→{sc[index-1]['id']}" if index>=2 else None}

    def prerequisite_time(self,prereq,version,index):
        keys=self.prerequisite_ids(version,index); require(set(keys)==set(prereq),"wrong scene prerequisite set")
        times=[]
        for key,rid in keys.items():
            if rid is None:require(prereq[key] is None,f"unexpected prerequisite {key}")
            else:times.append(snapshot_time(prereq[key],rid,self.authority))
        return max(times)

    def boundary_for(self,left,right,version):
        hits=[c for c in self.l["scene_boundaries"] if (c["left_scene"],c["right_scene"],c["version"])==(left["id"],right["id"],version)]
        require(len(hits)==1,"one inbound scene boundary required")
        return hits[0]

    def historical_prerequisite_time(self,auth):
        # Historical receipt scope is preserved even if a later approved segmentation
        # changes its neighbours. Only the latest receipt must match CURRENT context.
        p=auth["prerequisites"];ep=self.l["episode"];v=auth["version"];index=auth["scene_index"]
        expected={"preflight":True,"v1_delivery":v=="V2","previous_scene":index>0,"previous_inbound_boundary":index>=2}
        prefixes={"preflight":f"scene-preflight:{ep}","v1_delivery":f"scene-delivery:{ep}:V1",
                  "previous_scene":f"scene:{ep}:{v}:","previous_inbound_boundary":f"scene-boundary:{ep}:{v}:"}
        require(set(p)==set(expected),"historical scene prerequisite shape changed")
        times=[]
        for k,needed in expected.items():
            value=p[k]
            require(bool(value)==needed,"historical scene prerequisite missing or unexpected")
            if needed:
                rid=value["record_id"]
                require(rid==prefixes[k] if k in ("preflight","v1_delivery") else rid.startswith(prefixes[k]) and len(rid)>len(prefixes[k]),
                        "historical scene prerequisite wrong scope")
                times.append(snapshot_time(value,rid,self.authority))
        require((index==0)==(auth["scene_first"]==0) and auth["scene_first"]<=auth["scene_last"] and auth["shot_ids"],
                "invalid historical scene authorization range")
        return max(times)

    def context(self,version,index):
        require(version in self.authorized_after,"preflight/V1 lock not authorized")
        ids=self.prerequisite_ids(version,index);cur={k:None for k in ids};sc=self.l["scenes"]
        cur["preflight"]=approval_snapshot(scene_preflight_record(self.l),ids["preflight"])
        if version=="V2":cur["v1_delivery"]=approval_snapshot(scene_delivery_record(self.l,"V1"),ids["v1_delivery"])
        if index:cur["previous_scene"]=approval_snapshot(scene_record(self.l,sc[index-1],version),ids["previous_scene"])
        if index>=2:cur["previous_inbound_boundary"]=approval_snapshot(boundary_record(self.l,self.boundary_for(sc[index-2],sc[index-1],version)),ids["previous_inbound_boundary"])
        return cur

    def retained_scene(self,retained,scene,version,qa,receipts):
        old=self.read(retained["approved_scene_record"])
        require(old["episode"]==self.l["episode"] and old["authority"]==self.authority and old["version"]==version
                and old["plan"]["id"]==scene["id"] and old["status"]=="PASS","retained proof wrong scene")
        require(self.signed(old,"archived scene")[1]<=qa and old["attempt_history"][-1]["receipt"]["sha256"] in receipts,
                "retained scene not earlier approved started receipt")
        pairs=self.read(old["scene_pairs"])
        require(pairs["scene_id"]==scene["id"] and pairs["version"]==version and
                scene_track_digest(pairs)==retained["render_track_sha256"],"retained scene track mismatch")

    def attempts(self,scene,version,current,pending_allowed=False):
        index=next(i for i,s in enumerate(self.l["scenes"]) if s["id"]==scene["id"])
        self.prerequisite_time(current,version,index)
        history=scene[version.lower()+"_attempts"];require(history,"missing scene attempt authorization")
        prev_sha=None; end=None; first=None; last=None; receipts=set()
        for n,a in enumerate(history,1):
            auth=a["authorization"]; label=f"{version}/{scene['id']}/attempt {n}"
            require((auth["episode"],auth["scene_id"],auth["version"],auth["attempt_index"])==
                    (self.l["episode"],scene["id"],version,n),"wrong scene attempt identity")
            require(auth["prior_receipt_sha256"]==prev_sha,"scene attempt receipt chain changed")
            self.evidence(auth);qa,root=self.signed(auth,label)
            require(qa>=self.historical_prerequisite_time(auth) and (end is None or qa>=end),
                    "backdated scene authorization before prerequisites")
            require(first is None and auth["mode"]=="BUILD" or first is not None and auth["mode"] in ("RERENDER","REVALIDATE_ONLY"),"wrong scene attempt mode")
            if auth["mode"]=="REVALIDATE_ONLY":
                require(auth["retained_from"],"need archived approved scene for revalidation")
                self.retained_scene(auth["retained_from"],scene,version,qa,receipts)
            else:require(auth["retained_from"] is None,"unexpected retained scene")
            start,void,reason,receipt=(a[k] for k in ("attempt_started_utc","voided_utc","void_reason","receipt"))
            if start is None and void is None:
                require(pending_allowed and n==len(history) and reason is None and receipt is None,"unfinalized scene attempt receipt")
            else:
                require((start is None)!=(void is None) and receipt,"scene must have exactly one actual START or VOID")
                require(bool(reason and reason.strip()) if void else reason is None,"void reason mismatch")
                actual=stamp_utc(start or void,label)
                require(actual>=root and (end is None or actual>=end),"backdated actual scene start")
                require(self.read(receipt)==attempt_receipt(a),"immutable scene receipt changed")
                prev_sha=receipt["sha256"];end=actual
                if start:
                    first=first or start;last=actual;receipts.add(prev_sha)
            if n==len(history):
                require(void is None and auth["prerequisites"]==current,"stale scene authorization, append fresh one")
                require((auth["scene_index"],auth["scene_first"],auth["scene_last"],auth["shot_ids"])==
                        (index,scene["first"],scene["last"],scene["shot_ids"]),"current authority must bind exact scene range/shots")
                require(auth["scene_spec_basis_sha256"]==basis(scene_spec_record(self.l,scene)),
                        "stale current scene source/action/asset preparation authorization")
                for sid in scene["shot_ids"]:
                    for mid in self.shot_ids[sid].get("motion_ids") or []:
                        require(self.signed(self.moves[mid],mid)[1]<=qa,"motion approval postdates current scene authorization")
        tail=history[-1];return {"first":first,"last":last if tail["attempt_started_utc"] else None,
                                "mode":tail["authorization"]["mode"],"retained":tail["authorization"]["retained_from"]}

    def internal_shot(self,shot,version):
        proof=shot[version.lower()];label=f"internal {version}/{shot['id']}"
        require(proof and proof["status"]=="EVIDENCE_READY" and proof["produced_by"]==self.authority["producer"],
                f"{label}: missing actual internal shot proof")
        self.checks(proof["checks"],label,always_pass=("render_integrity",));self.evidence(proof)
        for mid in shot["motion_ids"]:
            m=self.moves[mid]
            require(m["rig_fingerprint"] in {self.cast[c]["rig_fingerprint"] for c in shot["cast_variants"]},"motion rig incompatible")
            if m["source_sha256"]==self.source_hash:
                require(0<=m["first"]<=m["last"]<len(self.frames) and Fraction(m["time_base"])==self.timebase and
                        (m["first_pts"],m["last_pts"])==(self.frames[m["first"]]["pts"],self.frames[m["last"]]["pts"]),"motion source window mismatch")
        keys={shot["first"],shot["last"]}
        for p in shot["critical_beats"]:
            require(shot["first"]<=p["before"]<=p["beat"]<=p["after"]<=shot["last"],"critical beat outside shot")
            keys.update((p["before"],p["beat"],p["after"]))
        for name in ("setup","reaction","hold","payoff"):
            p=shot["comedy"][name]
            if p:
                require(shot["first"]<=p["first"]<=p["last"]<=shot["last"],"comedy beat outside shot")
                keys.update((p["first"],p["last"]))
        require(keys<=set(proof["key_ordinals"])<=set(range(shot["first"],shot["last"]+1)),"missing action anchor")
        manifest=self.read(proof["pairs"])
        require((manifest["source_sha256"],manifest["shot_id"],manifest["version"])==(self.source_hash,shot["id"],version),"internal source identity mismatch")
        rows=manifest["rows"];require([r["ordinal"] for r in rows]==list(range(shot["first"],shot["last"]+1)),"missing/misordered internal frame")
        for r in rows:
            f=self.frames[r["ordinal"]];require(r["source_pts"]==f["pts"] and Fraction(r["source_elapsed"])==Fraction(r["render_elapsed"])==Fraction(f["elapsed"]),"wrong same-PTS pair")
            self.image(r["source"],True);self.image(r["render"])
            require(r["source"]["sha256"]!=r["render"]["sha256"],"source substituted as render")
            if version=="V2":
                old=self.pair_rows[("V1",shot["id"])][r["ordinal"]-shot["first"]];self.image(r["v1"])
                require(r["source"]["sha256"]==old["source"]["sha256"] and r["v1"]["sha256"]==old["render"]["sha256"],"V1 frame proof changed")
        self.pair_rows[(version,shot["id"])]=rows
        misc=self.read(proof["misc_switches"]);require(misc["shot_id"]==shot["id"] and misc["version"]==version,"Misc shot mismatch")
        actors=misc["actors"];require(sorted(a["cast_variant"] for a in actors)==sorted(shot["cast_variants"]),"Misc cast mismatch")
        for a in actors:
            require(a["binding"]=={"channel":"misc_fx","object":"Misc","material":"MT_Misc"} and a["other_expression_layers"] is False,"non-native expression layer")
            switches=a["switches"];ords=[x["ordinal"] for x in switches]
            require(ords and ords[0]==shot["first"] and ords==sorted(set(ords)) and ords[-1]<=shot["last"]
                    and all(type(x["texture_id"]) is int and x["texture_id"]>=0 for x in switches),"bad Misc timeline")
        if version=="V2":
            require(proof["version_ids"]==shot["v1"]["version_ids"] and actors==self.read(shot["v1"]["misc_switches"])["actors"],"V2 changed acting IDs/Misc")
        return rows

    def cut_evidence(self,c,left,right,version):
        require(c["produced_by"]==self.authority["producer"],"cut wrong producer")
        a,b=c["before"],c["after"];ln=left["last"]-left["first"]+1;rn=right["last"]-right["first"]+1
        require(min(3,ln)<=len(a)<=min(5,ln) and min(3,rn)<=len(b)<=min(5,rn)
                and a==list(range(left["last"]-len(a)+1,left["last"]+1)) and b==list(range(right["first"],right["first"]+len(b))),"cut requires actual 3–5 frames each side")
        require(ln>=3 and rn>=3 or c["short_edge_reason"].strip(),"short edge reason missing")
        self.checks(c["checks"],"cut",always_pass=("camera","story_continuity"));self.evidence(c)
        p=self.read(c["proof"])
        require((p["left_shot"],p["right_shot"],p["version"])==(left["id"],right["id"],version),"cut proof identity mismatch")
        for side,shot,ordinals in (("before",left,a),("after",right,b)):
            rows=self.pair_rows[(version,shot["id"])]
            expected=[{"ordinal":i,"source_sha256":rows[i-shot["first"]]["source"]["sha256"],"render_sha256":rows[i-shot["first"]]["render"]["sha256"]} for i in ordinals]
            require(p[side]==expected,"cut proof not bound to current actual pairs")

    def issue_scene(self,i,scene,version,qa):
        require(i["status"]=="FIXED" and i["after"],"unresolved scene error (all severity)")
        self.evidence(i);old,new=i["before"],i["after"];n=new["ordinal"]
        require(n==old["ordinal"] and 0<=n<len(self.frames),"error before/after ordinal mismatch")
        f=self.frames[n]
        require(old["source_pts"]==new["source_pts"]==f["pts"] and Fraction(old["elapsed"])==Fraction(new["elapsed"])==Fraction(f["elapsed"])
                and old["source"]["sha256"]==new["source"]["sha256"] and old["render"]["sha256"]!=new["render"]["sha256"],"issue retest not same source correction")
        right=self.shot_ids[i["shot_id"]];witness=right
        if i["scope"] in ("internal_cut","inbound_boundary"):
            index=next(j for j,s in enumerate(self.l["shots"]) if s["id"]==right["id"]);require(index>0,"cut issue has no predecessor")
            left=self.l["shots"][index-1]
            require((i["scope"]=="internal_cut" and left["id"] in scene["shot_ids"]) or
                    (i["scope"]=="inbound_boundary" and right["id"]==scene["shot_ids"][0] and left["id"] not in scene["shot_ids"]),
                    "issue cut scope does not match scene boundary")
            require(max(left["first"],left["last"]-4)<=n<=min(right["last"],right["first"]+4),"cut issue witness outside cut")
            if n<right["first"]:witness=left
        require(witness["first"]<=n<=witness["last"],"wrong issue witness shot")
        actual=self.pair_rows[(version,witness["id"])][n-witness["first"]]
        require(new["source"]["sha256"]==actual["source"]["sha256"] and new["render"]["sha256"]==actual["render"]["sha256"],"issue retest not current corrected render")
        require(not i["regression"] or i["rollback_checkpoint"],"regression rollback proof required")
        require(self.signed(i,i["id"])[1]<=qa,"scene QA predates independent error retest")

    def phase_track(self,record,kind,scene,version,phase,frame_map):
        doc=self.read(record)
        require((doc["source_sha256"],doc["scene_id"],doc["version"])==(self.source_hash,scene["id"],version),
                "motion track source/scene/version mismatch")
        rows=[r for r in doc["tracks"][kind] if r["phase_id"]==phase["id"]]
        require([r["ordinal"] for r in rows]==list(range(phase["first"],phase["last"]+1)),
                "motion track needs every phase frame (including occluded/N/A)")
        actors=phase["actor_ids"] or [None]
        def vec(x,n):
            return isinstance(x,list) and len(x)==n and all(type(y) in (int,float) and math.isfinite(y) for y in x)
        def number(x):
            return type(x) in (int,float) and math.isfinite(x)
        plant_refs={}
        close=lambda a,b: math.isclose(a,b,rel_tol=1e-6,abs_tol=1e-4)  # arithmetic consistency only
        for r in rows:
            f=frame_map[r["ordinal"]]
            require(r["source_pts"]==f["source_pts"] and r["source_sha256"]==f["source"]["sha256"]
                    and r["render_sha256"]==f["render"]["sha256"],"motion track not current source/render frame")
            obs=r["actor_samples"]
            require(len(obs)==len(actors) and {x["actor_id"] for x in obs}==set(actors),"motion track missing stable actor sample")
            for o in obs:
                visible=o["visibility"]
                require(visible in ("VISIBLE","OCCLUDED_IN_SOURCE","SOURCE_DETAIL_UNAVAILABLE","NOT_APPLICABLE")
                        and o["reason"].strip(),"motion track visibility/reason missing")
                if visible!="VISIBLE":
                    plant_refs.pop(o["actor_id"],None)
                    continue  # explicit source-evidenced exception, QA5 decides
                require(o["actor_id"] is not None,"environment-only observation cannot pretend actor visible")
                if kind=="hand_prop_track":
                    require(o["hand"] in ("LEFT","RIGHT","BOTH","NONE") and all(isinstance(o[k],str) and o[k].strip()
                            for k in ("contact_state","relative_motion","deformation_state")) and
                            "owner" in o and "prop_id" in o,"hand ownership/contact/deformation state incomplete")
                elif kind=="native_attachment_distal_endpoint":
                    require("prop_parent" in o and o["attachment_state"].strip() and vec(o["distal_endpoint_world_xyz"],3),
                            "native attachment/distal endpoint incomplete")
                elif kind=="root_vs_camera_world_track":
                    require(all(vec(o[k],3) for k in ("root_world_xyz","ground_landmark_world_xyz","camera_world_xyz"))
                            and o["movement_note"].strip(),"world root/camera/landmark track incomplete")
                elif kind in ("left_foot_eval_sole_gap_world_xy","right_foot_eval_sole_gap_world_xy"):
                    require(o["phase"] in ("PLANTED","LIFT","SWING","LAND","OTHER") and vec(o["evaluated_sole_xyz"],3)
                            and vec(o["world_xy"],2) and number(o["surface_z"]) and number(o["sole_gap_z"]),
                            "evaluated sole/surface gap/world XY missing")
                    require(all(close(a,b) for a,b in zip(o["world_xy"],o["evaluated_sole_xyz"][:2]))
                            and close(o["sole_gap_z"],o["evaluated_sole_xyz"][2]-o["surface_z"]),
                            "evaluated sole gap/world XY inconsistent")
                    if o["phase"]=="PLANTED":
                        ref=o["plant_reference_world_xy"];drift=o["planted_drift_xy"]
                        require(vec(ref,2) and vec(drift,2) and all(close(d,w-x) for d,w,x in zip(drift,o["world_xy"],ref)),
                                "planted interval drift arithmetic missing/inconsistent")
                        old=plant_refs.get(o["actor_id"])
                        require(old is None or all(close(a,b) for a,b in zip(old,ref)),
                                "planted interval reference reset mid-stance")
                        plant_refs[o["actor_id"]]=ref
                    else:plant_refs.pop(o["actor_id"],None)
                elif kind=="phase_motion":
                    require(o["motion_note"].strip(),"phase motion observation missing")

    def action_witness(self,scene,version,proof,aggregate):
        witness=self.read(proof["action_phase_witness"])
        require((witness["source_sha256"],witness["scene_id"],witness["version"])==(self.source_hash,scene["id"],version),"action witness source/scene mismatch")
        phases=by_id(self.phase_sheets[scene["id"]]["phases"],"source phase");actual=by_id(witness["phases"],"render action phase")
        require(set(phases)==set(actual),"every source phase needs action proof")
        frame_map={r["ordinal"]:r for r in aggregate["rows"]}
        for pid,p in phases.items():
            row=actual[pid];require(row["result"]=="PASS" and all(isinstance(row[k],str) and row[k].strip() for k in PHASE_FIELDS),"action/contact/root/foot phase not proven")
            tracks=("hand_prop_track","native_attachment_distal_endpoint","root_vs_camera_world_track",
                    "left_foot_eval_sole_gap_world_xy","right_foot_eval_sole_gap_world_xy","phase_motion")
            require(set(row["evidence"])==set(tracks) and all(row["evidence"][k] for k in tracks),
                    "explicit contact/attachment/root/left-right evaluated foot evidence required")
            self.evidence(row)
            for kind in tracks:self.phase_track(row["evidence"][kind],kind,scene,version,p,frame_map)
            require(row["key_pairs"],"actual action phase evidence missing")
            expected=set(p["key_ordinals"]);found={x["ordinal"] for x in row["key_pairs"]}
            require(expected<=found<=set(range(p["first"],p["last"]+1)),"missing chronological action anchor")
            require([r["ordinal"] for r in row["key_pairs"]]==sorted(found),"action pairs out of chronological order")
            for k in row["key_pairs"]:
                f=frame_map[k["ordinal"]]
                require(k["source_sha256"]==f["source"]["sha256"] and k["render_sha256"]==f["render"]["sha256"],"action proof not current actual frame")
        rev=self.read(proof["scene_review_motion"])
        require(all(rev[k] is True for k in ("normal_silent","slow","chronological","intent_understood"))
                and rev["method"] in ("real_player","decoded_sequential_plus_tracking") and rev["notes"].strip(),"whole scene motion/intent review missing")
        require((rev["normal_sha256"],rev["slow_sha256"],rev["pairs_sha256"])==
                (proof["normal_silent_comparison"]["sha256"],proof["slow_comparison"]["sha256"],proof["scene_pairs"]["sha256"]),"review not bound to latest actual clips/frames")

    def scene(self,scene,version,current):
        proof=scene[version.lower()];label=f"{version}/{scene['id']}"
        require(proof and proof["status"]=="PASS","whole scene proof not passed")
        issues=[i for i in self.l["issues"] if i["scene_id"]==scene["id"] and i["version"]==version]
        require(all(i["status"]=="FIXED" for i in issues),"open scene issue blocks release")
        self.validate_scene_spec(scene)
        qa,root=self.signed(scene_record(self.l,scene,version),label)
        at=self.attempts(scene,version,current)
        require(proof["started_utc"]==at["first"] and at["last"] is not None and at["last"]<=qa,
                "first scene start rewritten or scene reviewed before actual latest attempt")
        self.evidence(proof)
        ids=scene["shot_ids"]; rows_by={x:self.internal_shot(self.shot_ids[x],version) for x in ids}
        internal=[c for c in self.l["cuts"] if c["version"]==version and c["left_shot"] in ids and c["right_shot"] in ids]
        require(sorted((c["left_shot"],c["right_shot"]) for c in internal)==sorted(zip(ids,ids[1:])),"missing/extra internal cut evidence")
        for c in internal:self.cut_evidence(c,self.shot_ids[c["left_shot"]],self.shot_ids[c["right_shot"]],version)
        aggregate=self.read(proof["scene_pairs"]);exact_scene_pairs(aggregate,scene,version,self.source_hash,rows_by)
        for row in aggregate["rows"]:
            self.image(row["source"],True);self.image(row["render"])
            if version=="V2":self.image(row["v1"])
        if at["mode"]=="REVALIDATE_ONLY":
            require(scene_track_digest(aggregate)==at["retained"]["render_track_sha256"],"revalidate-only changed actual frame track")
        self.scene_rows[(version,scene["id"])]=aggregate["rows"]
        a,b=scene["first"],scene["last"];factor=Fraction(proof["slow_factor"]);require(factor>1,"slow proof requires slower-than-real cadence")
        self.clip(proof["full_scene_render"],a,b);self.clip(proof["normal_silent_comparison"],a,b,silent=True)
        self.clip(proof["slow_comparison"],a,b,factor,silent=True)
        self.check_scene_decoded_frames(scene,proof,aggregate)
        self.check_comparison_pixels(proof,aggregate)
        self.action_witness(scene,version,proof,aggregate)
        for issue in issues:self.issue_scene(issue,scene,version,qa)
        return root

    def inbound(self,left,right,version,left_pass,right_pass):
        c=self.boundary_for(left,right,version)
        require((c["left_shot"],c["right_shot"])==(left["shot_ids"][-1],right["shot_ids"][0]),"boundary must connect exact scene edge shots")
        require(c["left_scene_basis_sha256"]==basis(scene_record(self.l,left,version)) and
                c["right_scene_basis_sha256"]==basis(scene_record(self.l,right,version)),"stale boundary scene proof")
        self.cut_evidence(c,self.shot_ids[c["left_shot"]],self.shot_ids[c["right_shot"]],version)
        qa,root=self.signed(boundary_record(self.l,c),"inbound scene boundary")
        require(qa>=max(left_pass,right_pass),"scene boundary review predates scene PASS")
        return root

    def scenes(self,version,through=None):
        require(version in self.authorized_after,"scene preflight/V1 lock not authorized")
        prev=None;last=self.authorized_after[version];found=False
        for index,scene in enumerate(self.l["scenes"]):
            new=self.scene(scene,version,self.context(version,index))
            last=self.inbound(prev,scene,version,prev_pass,new) if prev else new
            prev,prev_pass=scene,new
            if scene["id"]==through:found=True;break
        require(through is None or found,"unknown scene")
        return last

    def prerequisites(self,version,scene_id):
        require(version in self.authorized_after,"scene preflight/V1 lock not authorized")
        index=next((i for i,s in enumerate(self.l["scenes"]) if s["id"]==scene_id),None)
        require(index is not None,"unknown scene")
        if index:self.scenes(version,self.l["scenes"][index-1]["id"])
        self.validate_scene_spec(self.l["scenes"][index])
        return self.context(version,index)

    def start_scene(self,version,scene_id):
        return self.attempts(self.scene_ids[scene_id],version,self.prerequisites(version,scene_id),pending_allowed=True)

    def lock(self,version,last):
        release=self.l["v1_lock"] if version=="V1" else self.l["v2_release"]["delivery"]
        require(release,"missing scene delivery");self.evidence(release)
        qa,root=self.signed(scene_delivery_record(self.l,version),"scene episode delivery")
        require(qa>=last,"whole episode review stale")
        expected_boundaries=list(zip([s["id"] for s in self.l["scenes"]],[s["id"] for s in self.l["scenes"]][1:]))
        require(sorted(expected_boundaries)==sorted((c["left_scene"],c["right_scene"]) for c in self.l["scene_boundaries"] if c["version"]==version),"extra/missing scene boundary")
        expected_cuts=[(a,b) for s in self.l["scenes"] for a,b in zip(s["shot_ids"],s["shot_ids"][1:])]
        require(sorted(expected_cuts)==sorted((c["left_shot"],c["right_shot"]) for c in self.l["cuts"] if c["version"]==version),"extra/missing internal cut")
        self.clip(release["full_render"],0,len(self.frames)-1)
        self.check_episode_pixels(release,version)
        inv=self.read(release["invariants"]);keys={"timeline_pts","camera","cast_appearance","native_rigs","misc_timing","pose_and_actions","prop_and_layout","continuity","cause_state","interpolation"}
        require(keys<=set(inv),"invariant manifest incomplete")
        state=self.read(release["causal_state_ledger"]);require(state["source_sha256"]==self.source_hash,"causal state source mismatch")
        events=by_id(state["events"],"causal events")
        for e in events.values():
            require(0<=e["cause_ordinal"]<=e["effect_ordinal"]<len(self.frames) and all(k in e and e[k] is not None for k in ("held_by_before","held_by_after","hand_before","hand_after","prop_state_before","prop_state_after","misc_before","misc_after","event_and_response")),"causal state missing/reversed")
        if version=="V2":
            require(release["invariants"]["sha256"]==self.l["v1_lock"]["invariants"]["sha256"] and state==self.read(self.l["v1_lock"]["causal_state_ledger"]),"V2 changed V1 invariants/causal state")
        else:self.authorized_after["V2"]=root
        return root


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("ledger",type=Path)
    p.add_argument("--mode",choices=("draft","preflight","prerequisites","start-scene","scene","v1","v2"),default="draft")
    p.add_argument("--scene");p.add_argument("--version",choices=("V1","V2"),default="V1");args=p.parse_args()
    l=json.loads(args.ledger.read_text());schema=json.loads(Path(__file__).with_name("scene_ledger.schema.json").read_text())
    jsonschema.Draft202012Validator(schema,format_checker=jsonschema.FormatChecker()).validate(l)
    g=SceneGate(l,args.ledger.parent)
    if args.mode=="draft":print("DRAFT VALID; no source, visual or scene approval asserted");return
    g.preflight()
    if args.mode=="preflight":print("PREFLIGHT CHECKS PASS; obtain entire scene authorization before animation");return
    if args.mode in ("prerequisites","start-scene","scene"):
        require(args.scene,"specify --scene ID")
        if args.version=="V2":g.lock("V1",g.scenes("V1"))
        if args.mode=="prerequisites":
            current=g.prerequisites(args.version,args.scene);scene=g.scene_ids[args.scene]
            print(json.dumps({"prerequisites":current,"scene_spec_basis_sha256":basis(scene_spec_record(l,scene)),
                              "scene_id":scene["id"],"scene_first":scene["first"],"scene_last":scene["last"],"shot_ids":scene["shot_ids"]},
                             ensure_ascii=False,indent=2));return
        if args.mode=="start-scene":
            a=g.start_scene(args.version,args.scene)
            print("AUTHORIZED ENTIRE SCENE RANGE; no formal internal shot gate. "+("record actual START receipt when work begins" if a["last"] is None else "continue existing attempt; do not rewrite receipt"));return
        g.scenes(args.version,args.scene)
    else:
        require(l["phase"] in ("V1_LOCKED","V2","COMPLETE"),"V1 not locked");g.lock("V1",g.scenes("V1"))
        if args.mode=="v2":
            require(l["phase"]=="COMPLETE" and l["v2_release"],"V2 not released");g.lock("V2",g.scenes("V2"))
    print("SCENE STRUCTURE/MEDIA/TIMING CHECKS PASS; actual intent, visual review and reviewer authenticity remain human")


if __name__=="__main__":
    try:main()
    except (Blocked,ValueError,KeyError,TypeError,OSError,ArithmeticError,subprocess.SubprocessError,jsonschema.ValidationError) as exc:
        print(f"BLOCKED: {exc}",file=sys.stderr);sys.exit(2)
