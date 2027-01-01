"""Fail-closed checks for direct stylized V1.1 -> V1.2. No automatic art/QA sign-off."""
import hashlib,json,re,fcntl,os,wave,array,math
from pathlib import Path
import family_policy as family
import cinematic_guard as cinematic

MODE="stylized_stages"
SHA=re.compile(r"[0-9a-f]{64}")
RULES={"ground_support","prop_contact_collision","environment_collision","frustum","occlusion","continuity"}

def require(c,m):
    if not c:raise ValueError(m)
def digest(path):
    h=hashlib.sha256()
    with path.open("rb") as f:
        for p in iter(lambda:f.read(1024*1024),b""):h.update(p)
    return h.hexdigest()
def jread(p):return json.loads(p.read_text())
def hashval(v):return hashlib.sha256(json.dumps(v,sort_keys=True,separators=(",",":"),ensure_ascii=False,allow_nan=False).encode()).hexdigest()
def path(root,name):
    require(isinstance(name,str) and name and not Path(name).is_absolute() and Path(name).as_posix()==name and
            ".." not in Path(name).parts and "\\" not in name,"unsafe private evidence path")
    p=root
    for n in Path(name).parts:
        p=p/n;require(not p.is_symlink(),"symlink in evidence")
    require(p.is_file(),"missing private evidence file")
    return p
def ref(root,r):
    p=path(root,r["path"]);require(SHA.fullmatch(r["sha256"]) and digest(p)==r["sha256"],"evidence bytes differ")
    return p
def distinct(d):
    x=[d[k] for k in ("producer","qa","root")]
    require(all(isinstance(v,str) and v.strip() for v in x) and len(set(x))==3,"producer/QA/root must be distinct actual roles")
def covered(a,b,ranges):
    count=set()
    for x,y in ranges:
        require(type(x) is int and type(y) is int and a<=x<=y<=b,"invalid evidence range")
        count.update(range(x,y+1))
    require(count==set(range(a,b+1)),"incomplete evidence timeline")
def asset_checks(root,inventory,ledger):
    # Ledger is producer/QA testimony with verified evidence, not a web research bot.
    require(ledger["schema"]==1,"asset ledger schema")
    for key,asset in ledger["assets"].items():
        require(asset["provenance"].strip(),"missing provenance")
        cat,method=asset["category"],asset["method"]
        require(cat in {"specialized_small","furniture","architecture","environment","large_prop","other"} and
                method in {"self_build","free_licensed","approved_teacher_school"},"unknown asset class/method")
        require(asset["fit_note"].strip(),"asset dimensions/fit explanation missing")
        if method=="free_licensed":
            require(asset["source_url"].startswith("https://") and asset["license"].strip() and asset["license_evidence"],"free licensed asset needs real URL/licence evidence")
            ref(root,asset["license_evidence"])
        if cat=="specialized_small":
            require(isinstance(asset["search_attempts"],list) and asset["search_attempts"] and
                    all(x["query"].strip() and x["outcome"].strip() for x in asset["search_attempts"]),"specialized small asset needs documented real search first")
            if method=="self_build":require(asset["fallback_reason"].strip(),"specialized self-build needs no suitable licensed source reason")
        if cat in {"architecture","environment"}:require(method in {"self_build","approved_teacher_school"},"architecture and environment must be self-built; prebuilt maps/ready sets forbidden")
        if method=="approved_teacher_school":
            require(cat=="architecture" and asset["scope"]=="teacher_school_only","wrong architecture reuse exception")
            ref(root,asset["owner_approval"])
    for n,r in inventory["art"].items():
        if r["category"] not in {"light","effect"}:
            require(r["asset_id"] in ledger["assets"],f"art asset missing provenance: {n}")
            if r["category"] in {"set","environment"}:
                a=ledger["assets"][r["asset_id"]]
                require(a["category"] in {"architecture","environment"} and a["method"] in {"self_build","approved_teacher_school"},
                        f"environment object {n}: ready environment cannot be relabeled as furniture or prop")

def physical_checks(root,p,snapshot,snap_sha):
    distinct(p)
    require(p["native_sha256"]==snapshot["native_sha256"] and p["snapshot_sha256"]==snap_sha and
            p["method"]=="actual_loaded_native_review" and p["status"]=="PASS","physical review must match actual loaded evidence and PASS")
    a,b=snapshot["frame_range"];covered(a,b,[x["range"] for x in p["ranges"]])
    require(p["evidence"],"physical review needs actual evidence files")
    for x in p["evidence"]:ref(root,x)
    for row in p["ranges"]:
        require(set(row["checks"])==RULES,"physical checks missing")
        for k,c in row["checks"].items():
            require(c["status"] in {"PASS","SOURCE_INTENT_NA"} and c["basis"].strip(),"physical rule FAIL or missing evidence")
        require(row["reviewed_intersections"] is not None,"candidate collision dispositions absent")
        known={(x["actor"],x["art"]):x["basis"] for x in row["reviewed_intersections"] if x["basis"].strip() and x["status"] in {"INTENTIONAL_CONTACT","FALSE_POSITIVE"}}
        for n in range(row["range"][0],row["range"][1]+1):
            diag=snapshot["diagnostics"][str(n)]
            for a1,e,_ in diag["intersection_candidates"]:
                require((a1,e) in known,f"unreviewed evaluated intersection {a1}/{e} at {n}")
            require(diag["camera_points"] and isinstance(diag["support_rays"],list),"native camera/support diagnostic missing")

# Scoped admission only for four exact current first scenes; never generic subset membership.
_JFCH04_S01_STORY = "55610c2fbf6f72b48c780261fe52bdf1f6aaf35d31164a6fa595e78343ff01a7"
_JFCH04_REGISTRY = "94b5ae567c4aacb229568315f8bf45d2d0f41525edf1af7413110127584f8e23"
_JFCH04_APPROVED_FULL_DONOR_SHA256 = "dac42975022ab76ff8edb503ccb5c6825c3c8eac8551ea767d97ea3bbe88f327"
_JFCH03_S01_STORY = "11d543f7d2b40377c0b66f7bb3ffd0f8e9f09bfb07573538479f5006a3794cf8"
_JFCH03_S02_STORY = "f3c5d62ffabcd35ca0fec36692fefc5f9ad8044957f3c907528d0f944e0119b3"
_JFCH03_S03_STORY = "e443cebf78ca422789eb8e4cf3e57fdba3a5e1525e34ef945b1b54eee94c4ecd"
_JFCH03_REGISTRY = "b5c516746ac6041f3b83cc22eada0c30e16c693c80f0fb778097b0f47c1a6a10"
_JFCH03_APPROVED_FULL_DONOR_SHA256 = "df2cf3de7b2a44dc263d1d1db5f45df97b24c2754f3ed7461dc911e683b6ac88"
_JFCH03_S02_APPROVED_FULL_DONOR_SHA256 = "3f0ff472986495df633a65656420a28f27025d9e6e6631b2d7fa8dfc350084fb"
_JFCH03_S03_APPROVED_FULL_DONOR_SHA256 = "bf5f96f952e298baa0e9679cfb71f1e9e024a3feb89a8881ec3610d75298b8dc"
_JFCH01_S01_STORY = "76dfd7024bd99e9e224d16a0731f8a265d9414ec2987b19650e453f061936115"
_JFCH01_S02_STORY = "f30f1760d1937e42db2c6468a7b9b78b3137244b02e38746ce1d955bf0999e3f"
_JFCH01_S03_STORY = "49b50f0a5a34536b8a70ba4bdb4d8a1c241fd001f365d44acaa492780d2e340b"
_JFCH01_REGISTRY = "fa6cbd5a44000ce5eac859e7196e9f67980e23b088bc1bb56408f325197d0073"
_JFCH01_APPROVED_FULL_DONOR_SHA256 = "6100a86bebc23e965599b33d32359ee0fe6ab8b9a6041a885ce66d55e306bd69"
_JFCH01_S02_APPROVED_FULL_DONOR_SHA256 = "932bb89984e436b66fcf14dd75e976316c458d8ff1658d228218755946ecdc3d"
# Source witness and whole cast semantic digest are reviewed in private before approval.
_JFCH02_SKY01_STORY = "471acc712f458fcec6721c058f0aecb822aa442be6db8737be642bae81cfbacc"
_JFCH02_SKY02_STORY = "c167347457aaee2399a05f134f00725be6d33c7d810f8cdd0e1e548dfefe8b56"
_JFCH02_REGISTRY = "0fc075731fa21ea5195fcb65dd3d5f19b1cc4cdcdce5438490d1c5c0af325b73"

# Actual full independent donor snapshots were separately reopened, collected and byte-verified.
# Only these exact evidence identities authorized; never infer visual stage approval from these pins.
_JFCH02_APPROVED_FULL_DONOR_SHA256 = "aefa42878db44b93ceac586ef6a32707d47c5667d010a4aaba4cfe12cc5400c9"
_JFCH02_SKY02_APPROVED_FULL_DONOR_SHA256 = "c5b6cd840e1d757bc97d2abe87ca5d9cb6073de9dd46eba6acbd5e9d85da42a7"

def donor_coverage(root,s,c,deps,donor,full):
    require(set(donor["actor_identities"])==full,"episode donor registry incomplete")
    fields={"rig","skin","hair","face","wardrobe_design","wardrobe_appearance"}
    for item in donor["actor_identities"].values():
        require(isinstance(item,dict) and fields<=set(item) and all(isinstance(item[k],str) and SHA.fullmatch(item[k]) for k in fields),
                "expected six actual SHA-256 identity values for every donor, including offstage actors")
    pin={("JFCH01","S01"):_JFCH01_APPROVED_FULL_DONOR_SHA256,("JFCH01","S02"):_JFCH01_S02_APPROVED_FULL_DONOR_SHA256,("JFCH01","S03"):_JFCH01_S02_APPROVED_FULL_DONOR_SHA256,("JFCH02","sky01"):_JFCH02_APPROVED_FULL_DONOR_SHA256,("JFCH02","sky02"):_JFCH02_SKY02_APPROVED_FULL_DONOR_SHA256,("JFCH03","S01"):_JFCH03_APPROVED_FULL_DONOR_SHA256,("JFCH03","S02"):_JFCH03_S02_APPROVED_FULL_DONOR_SHA256,("JFCH03","S03"):_JFCH03_S03_APPROVED_FULL_DONOR_SHA256,("JFCH04","S01"):_JFCH04_APPROVED_FULL_DONOR_SHA256}.get((s["episode"],s["scene"]))
    require(pin is not None and s["donor_snapshot"] in deps and
            c["donor_snapshot_sha256"]==pin==digest(path(root,s["donor_snapshot"])) and
            donor["method"]=="actual-loaded-blender-style-v1","independent complete donor evidence not verified/pinned")

def native_cast_required(root,s,c,clock,deps,inv,sn,donor):
    full=set(c["targets"])
    policy=s.get("native_cast_policy")
    if policy is None:
        require(full==set(inv["actors"])==set(sn["actor_identities"])==set(donor["actor_identities"]),"actor registry not current/native donor inventory")
        return full
    allowed=((s.get("episode"),s.get("scene")) in {("JFCH01","S01"),("JFCH01","S02"),("JFCH01","S03"),("JFCH02","sky01"),("JFCH02","sky02"),("JFCH03","S01"),("JFCH03","S02"),("JFCH03","S03"),("JFCH04","S01")} and s.get("stage") in {"V1.1","V1.2"}
             and s.get("workflow")==MODE and s.get("resolution")==[1080,1920] and not s.get("synthetic_fixture",False)
             and c["language_policy"].get("mode")==family.ch_mode(s.get("episode")) and s.get("audience_locale")=="de-CH"
             and c.get("audience_locale")=="de-CH" and policy=="source_locked_scene_roster_v1")
    require(allowed,"scene roster policy scope not authorised")
    # Production header already validates source + owner + locale. Check exact original cast
    # roles separately from per-scene bindings; this removes no episode-level policy duties.
    src,tgt,mp=c["source_roles"],c["targets"],c["mapping"]
    require(set(src)==set(mp) and full=={m["actor"] for m in mp.values()} and len(src)==len(full),"episode role map must be bijective")
    reg={r:[a["source_actor_id"],a["family_role"],a["story_lead"],mp[r]["actor"],
            tgt[mp[r]["actor"]]["canonical_actor_id"],tgt[mp[r]["actor"]]["family_role"],
            tgt[mp[r]["actor"]]["donor_source_actor_id"]] for r,a in src.items()}
    ep=s["episode"]
    ep01=ep=="JFCH01"
    registry_pin={"JFCH01":_JFCH01_REGISTRY,"JFCH02":_JFCH02_REGISTRY,"JFCH03":_JFCH03_REGISTRY,"JFCH04":_JFCH04_REGISTRY}[ep]
    story_pin={"JFCH01":_JFCH01_S01_STORY,"JFCH02":_JFCH02_SKY01_STORY,"JFCH03":_JFCH03_S01_STORY,"JFCH04":_JFCH04_S01_STORY}[ep]
    if ep=="JFCH01" and s["scene"]=="S02":story_pin=_JFCH01_S02_STORY
    if ep=="JFCH01" and s["scene"]=="S03":story_pin=_JFCH01_S03_STORY
    if ep=="JFCH03" and s["scene"]=="S02":story_pin=_JFCH03_S02_STORY
    if ep=="JFCH03" and s["scene"]=="S03":story_pin=_JFCH03_S03_STORY
    if ep=="JFCH02" and s["scene"]=="sky02":story_pin=_JFCH02_SKY02_STORY
    require(hashval(reg)==registry_pin,"unapproved episode cast registry")
    require(s["story_lock"] in deps and c["story_sha256"]==story_pin and digest(path(root,s["story_lock"]))==story_pin,
            "unapproved, stale or unlocked source beat evidence")
    story=jread(path(root,s["story_lock"]))
    require(story["source_sha256"]==c["source_sha256"]==clock["source_sha256"],"episode source differs from actual clock")
    if ep01:
        # Exact source-backed first scene from its immutable full-story ledger with a distinct format.
        # Preserve every complete source cut, role, event and ownership intent. Props are validated by the stock contract.
        ref=story["scene_scope"]
        if s["scene"]=="S02":
            require(ref["scene"]==s["scene"]=="S02" and s["output_ordinals"]==ref["output_ordinals"]==[271,487] and ref["source_ordinals"]==[542,975] and s["blender_first_frame"]==272, "not the exact source-verified Fruitcake S02")
        elif s["scene"]=="S03":
            require(ref["scene"]==s["scene"]=="S03" and s["output_ordinals"]==ref["output_ordinals"]==[488,642] and ref["source_ordinals"]==[976,1284] and s["blender_first_frame"]==489,"not the exact source-verified Fruitcake S03")
        else:
            require(ref["scene"]==s["scene"] and s["output_ordinals"]==ref["output_ordinals"]==[0,270],"not the exact Fruitcake S01")
        require(story["source_clock_sha256"]==c["source_clock_sha256"]==digest(path(root,s["source_clock"])) and
                len(clock["output_to_source_ordinal"])==story["output_frames"]==921,"source CFR map not exact")
        ordered=story["source_beats"]
        actual=c["beats"]
        require(len(actual)==len(ordered)==35 and all(
            (a["source_ordinals"],a["roles"],a["event"],a["intent"])==
            (z["source_frames_inclusive"],z["roles"],z["source_event"],z["ownership"]) for a,z in zip(actual,ordered)),
            "full source-backed Fruitcake beats differ from contract")
        covered(0,len(clock["source_pts"])-1,[x["source_frames_inclusive"] for x in ordered])
        beats=[x for x in ordered if x["source_scene"]==("S2" if s["scene"]=="S02" else "S3" if s["scene"]=="S03" else "S1")]
        src_a,src_b=beats[0]["source_frames_inclusive"][0],beats[-1]["source_frames_inclusive"][1]
        if s["scene"]=="S02":
            require([src_a,src_b]==[542,975] and len(beats)==9 and len(clock["source_pts"])==1841 and clock["output_to_source_ordinal"]==list(range(0,1841,2)), "Fruitcake S02 source range/clock differs")
        elif s["scene"]=="S03":
            require([src_a,src_b]==[976,1284] and len(beats)==4 and len(clock["source_pts"])==1841 and clock["output_to_source_ordinal"]==list(range(0,1841,2)), "Fruitcake S03 source range/clock differs")
        else:require([src_a,src_b]==[0,541],"Fruitcake first scene source range differs")
        covered(src_a,src_b,[row["source_frames_inclusive"] for row in beats])
        roles=set().union(*(set(row["roles"]) for row in beats))
        if s["scene"]=="S02":require(roles=={"father","lead","mother","younger"} and {mp[r]["actor"] for r in roles}=={"Brother","DAD | R6","Mom","Redhead"},"Fruitcake S02 exact active source roles differ")
        if s["scene"]=="S03":require(roles=={"dog","father","grandfather","grandmother","lead","santa","younger"} and {mp[r]["actor"] for r in roles}=={"Brother","DAD | R6","FR01.Grandma","FR01.Grandpa","FR01.Santa","Redhead","animal-golden-retriever"},"Fruitcake S03 exact active source roles differ")
        require(roles==set(ref["active_source_roles"]) and {mp[r]["actor"] for r in roles}==set(ref["actual_active_target_actors"]),
                "Fruitcake active roles changed from source evidence")
    elif ep=="JFCH03":
        ref=story["scene_scope"]
        if s["scene"]=="S02":
            require(ref["scene"]==s["scene"] and s["output_ordinals"]==ref["output_ordinals"]==[140,255] and ref["source_ordinals"]==[280,511] and set(ref["active_roles"])=={"mom","sister","cat"},
                    "not the exact source-verified Spelling S02")
        elif s["scene"]=="S03":
            require(ref["scene"]==s["scene"] and s["output_ordinals"]==ref["output_ordinals"]==[256,364] and ref["source_ordinals"]==[512,729] and set(ref["active_roles"])=={"lead","cat","dog"},
                    "not the exact source-verified Spelling S03")
        else:
            require(ref["scene"]==s["scene"]=="S01" and s["output_ordinals"]==ref["output_ordinals"]==[0,139] and ref["source_ordinals"]==[0,279],
                    "not the exact Spelling S01")
        require(story["source_clock_sha256"]==c["source_clock_sha256"]==digest(path(root,s["source_clock"])) and
                len(clock["output_to_source_ordinal"])==1398,"Spelling source CFR map not exact")
        require(c["beats"]==story["beats"] and len(story["beats"])==12,"Spelling whole-source beats changed")
        covered(0,len(clock["source_pts"])-1,[x["source_ordinals"] for x in story["beats"]])
        src_a,src_b=ref["source_ordinals"]
        beats=[row for row in story["beats"] if row["source_ordinals"][0]<=src_b and row["source_ordinals"][1]>=src_a]
        covered(src_a,src_b,[row["source_ordinals"] for row in beats])
        roles=set().union(*(set(row["roles"]) for row in beats))
        require(roles==set(ref["active_roles"]) and {mp[r]["actor"] for r in roles}=={story["full_source_roles"][r]["target"] for r in ref["active_roles"]},
                "Spelling active roles changed from source evidence")
    elif ep=="JFCH04":
        ref=story["scene_scope"]
        require(ref["scene"]==s["scene"]=="S01" and s["output_ordinals"]==ref["output_ordinals"]==[0,148],
                "not the exact Strength S01")
        require(story["source_clock_sha256"]==c["source_clock_sha256"]==digest(path(root,s["source_clock"])) and
                story["output_frames"]==1458 and len(clock["source_pts"])==2916 and
                clock["output_to_source_ordinal"]==list(range(0,2916,2)),"Strength source CFR map not exact")
        ordered=story["source_beats"]
        require(len(c["beats"])==len(ordered)==34 and all(
            (a["source_ordinals"],a["roles"],a["event"],a["intent"],a["prop_ids"])==
            (z["source_frames_inclusive"],z["roles"],z["source_event"],z["ownership"],z["prop_ids"]) for a,z in zip(c["beats"],ordered)),
            "full source-backed Strength beats differ from contract")
        covered(0,len(clock["source_pts"])-1,[row["source_frames_inclusive"] for row in ordered])
        beats=[row for row in ordered if row["scene"]=="S01"]
        src_a,src_b=beats[0]["source_frames_inclusive"][0],beats[-1]["source_frames_inclusive"][1]
        require([src_a,src_b]==[0,296],"Strength first scene source range differs")
        covered(src_a,src_b,[row["source_frames_inclusive"] for row in beats])
        roles=set().union(*(set(row["roles"]) for row in beats))
        require(roles==set(ref["active_source_roles"])=={"father","lead","younger"} and
                {mp[r]["actor"] for r in roles}==set(ref["actual_active_target_actors"])=={"DAD | R6","Redhead","Brother"},
                "Strength active roles changed from source evidence")
    else:
        require(c["beats"]==story["beats"],"source-backed beats differ from contract")
        rows=[row for row in story["scene_order"] if row["id"]==s["scene"]]
        require(len(rows)==1 and s["output_ordinals"]==rows[0]["output_ordinals"],"not the exact complete real scene")
        src_a,src_b=rows[0]["source_ordinals"]
        beats=[row for row in story["beats"] if row["source_ordinals"][0]<=src_b and row["source_ordinals"][1]>=src_a]
        covered(src_a,src_b,[row["source_ordinals"] for row in beats])
        roles=set().union(*(set(row["roles"]) for row in beats))
        if ep=="JFCH02" and s["scene"]=="sky02":
            require([src_a,src_b]==[339,967] and s["output_ordinals"]==[170,483] and roles=={"fam.narrator","fam.father","fam.grandmother","blue.blond","blue.long-dark","yellow.dark-short","yellow.rust-hair","purple.short-dark","purple.long-brown","purple.blond-leader"}, "not exact source-backed Sky Beds S02 cast/time")
    a,b=s["output_ordinals"]
    ts=clock["output_to_source_ordinal"]
    require([i for i,n in enumerate(ts) if src_a<=n<=src_b]==list(range(a,b+1)),"scene/clock selection mismatch")
    need={mp[r]["actor"] for r in roles}
    require(need and len(need)==len(roles),"missing or aliased scene role")
    # Full independent donor snapshot is still mandatory; the evaluated scene must include
    # exactly its required actors. Every saved role and per-frame identity remains compared.
    require(set(donor["actor_identities"])==full,"episode donor registry incomplete")
    require(set(inv["actors"])==need==set(sn["actor_identities"]),"native actor registry differs from exact source-derived scene roles")
    return need

def validate(root,s,clock):
    if s.get("workflow","exact_v1")=="exact_v1":
        if family.fixture(s):return None
        require(s.get("project",{}).get("lifecycle")=="historic","new production uses staged English policy; exact mode reserved for explicitly historic jobs")
        return {"audio_policy":family.language(root,s,s,set(s["dependencies"]))}
    require(s["workflow"]==MODE and s["stage"] in {"V1.1","V1.2"},"unknown workflow/stage")
    deps=set(s["dependencies"])
    for n in ("style_contract","inventory","native_evidence","donor_snapshot","story_lock","asset_ledger","physical_review","cinematic_plan"):
        require(s[n] in deps,f"unlocked stylized dependency: {n}")
    cpath=path(root,s["style_contract"]);c=jread(cpath)
    inv=jread(path(root,s["inventory"]));snap_path=path(root,s["native_evidence"]);sn=jread(snap_path)
    donor_path=path(root,s["donor_snapshot"]);donor=jread(donor_path)
    require(c["schema"]==1 and c["style"]=="stylized_3d_roblox_cartoon" and c["duration_policy"]=="source_clock_unchanged","wrong style or timing contract")
    require(c["source_sha256"]==clock["source_sha256"] and c["source_clock_sha256"]==digest(path(root,s["source_clock"])),"source identity/timing changed")
    require(c["donor_snapshot_sha256"]==digest(donor_path) and donor["method"]=="actual-loaded-blender-style-v1","unlocked donor identity witness")
    require(c["story_sha256"]==digest(path(root,s["story_lock"])),"source story lock changed")
    require(c["project"]["id"] in {"jax_family","other_stylized","historic_storytime"},"unknown project profile")
    require(c["project"]["lifecycle"] in {"new","historic"},"invalid project lifecycle")
    audio_policy=family.language(root,c,s,deps)
    src,tgt,mp=c["source_roles"],c["targets"],c["mapping"]
    require(src and set(mp)==set(src) and len({x["source_actor_id"] for x in src.values()})==len(src),"source registry/mapping incomplete or duplicate")
    require(set(x["actor"] for x in mp.values())==set(tgt) and len(mp)==len(tgt),"role-to-target actor mapping not bijective")
    active=native_cast_required(root,s,c,clock,deps,inv,sn,donor)
    if s.get("native_cast_policy") is not None: donor_coverage(root,s,c,deps,donor,set(tgt))
    source_ids={v["source_actor_id"] for v in src.values()}
    known=[a["donor_source_actor_id"] for a in tgt.values() if a["donor_source_actor_id"] is not None]
    require(len(set(known))==len(known) and set(known)<=source_ids,"target donor source identities duplicated/unknown")
    family.family_roles(root,c,s,deps)
    for role,m in mp.items():
        require(src[role]["location"].strip() and src[role]["role"].strip(),"source role/location missing")
        target=tgt[m["actor"]];did=target["donor_source_actor_id"]
        if did is None:
            require(c["project"]["id"]=="jax_family" and target["family_role"]=="redhead_older_main" and
                    m["change_intent"]=="canonical_family_recast" and m["why"].strip(),"external donor requires explicit canonical Redhead family recast")
        elif did!=src[role]["source_actor_id"]:
            intents={"deliberate_role_swap"}
            if c["project"].get("teacher_existing_recast"):intents.add("preserve_existing_recast")
            require(m["change_intent"] in intents and m["why"].strip(),"wrong protagonist/implicit actor swap")
        else:require(m["change_intent"]=="retain_role","unexpected mapping override")
        if c["project"].get("teacher_existing_recast"):
            require(m["change_intent"] in {"retain_role","preserve_existing_recast"},"Teacher recast already applied; do not repeat swap")
    anchored={x["role"] for x in c["role_anchors"]}
    swapped={r for r,m in mp.items() if m["change_intent"]!="retain_role"}
    require(swapped<=anchored<=set(src),"deliberate role swap needs actual target placement anchors")
    for x in c["role_anchors"]:
        require(x["scene"].strip() and type(x["output_ordinal"]) is int and
                0<=x["output_ordinal"]<len(clock["output_to_source_ordinal"]) and x["part_id"].strip() and x["why"].strip() and
                len(x["expected_world_xyz"])==3 and all(math.isfinite(v) for v in x["expected_world_xyz"]) and
                math.isfinite(x["tolerance"]) and x["tolerance"]>0,"invalid role placement anchor")
    for actor,t in tgt.items():
        require(t["donor_id"].strip() and t["outfit_intent"].strip(),"donor and outfit intent required")
        if actor not in active:
            require(not t.get("identity_overrides") and t["wardrobe"] in {"preserve","new_design"}, "unreviewed offstage override or invalid wardrobe policy")
            require(set(donor["actor_identities"][actor]) >= {"rig","skin","hair","face","wardrobe_design","wardrobe_appearance"}, "incomplete offstage donor identity")
            continue  # source-proven offstage; full episode identities/roles remain locked
        expected=donor["actor_identities"][actor];actual=sn["actor_identities"][actor]
        io=t.get("identity_overrides",{})
        require(set(io)<={"rig","skin","hair","face"},"invalid identity override")
        for k in ("rig","skin","hair","face"):
            if k in io:
                o=io[k]
                require(o["reason"].strip() and o["target_sha256"]==actual[k],"identity override does not match actual")
                ref(root,o["owner_approval"])
            else:require(actual[k]==expected[k],f"protected {k} changed for {actor}; costume is not identity permission")
        mode=t["wardrobe"]
        require(mode in {"preserve","new_design"},"unknown wardrobe intent")
        if mode=="preserve":
            require(actual["wardrobe_design"]==expected["wardrobe_design"] and actual["wardrobe_appearance"]==expected["wardrobe_appearance"],f"unexpected wardrobe change {actor}")
        else:
            require(actual["wardrobe_design"]!=expected["wardrobe_design"] and actual["wardrobe_appearance"]!=expected["wardrobe_appearance"],
                    f"wardrobe {actor} is unchanged or tint-only")
    for b in c["beats"]:
        require(set(b["roles"])<=set(src) and b["event"].strip() and b["intent"].strip() and isinstance(b["prop_ids"],list),"source story beat incomplete")
    covered(0,len(clock["source_pts"])-1,[b["source_ordinals"] for b in c["beats"]])
    a,b=s["output_ordinals"]
    require(sn["method"]=="actual-loaded-blender-style-v1" and sn["native_sha256"]==digest(path(root,s["native_blend"])) and
            sn["inventory_sha256"]==digest(path(root,s["inventory"])) and sn["frame_range"]==[a,b] and
            sn["blender_first_frame"]==s["blender_first_frame"] and sn["fps"]=="30/1" and sn["engine"]==s["engine"] and sn["resolution"]==s["resolution"],
            "native state evidence stale or different recipe")
    exact={str(n) for n in range(a,b+1)}
    require(set(sn["frames"])==set(sn["diagnostics"])==exact,"actual evaluated timeline incomplete")
    if s["stage"]=="V1.1":
        for x in c["role_anchors"]:
            if x["scene"]==s["scene"]:
                require(a<=x["output_ordinal"]<=b,"role anchor outside declared scene")
                actor=mp[x["role"]]["actor"]
                pos=sn["frames"][str(x["output_ordinal"])]["fixed"]["actor_anchors"][actor][x["part_id"]]
                err=math.dist(pos,x["expected_world_xyz"])
                require(err<=x["tolerance"],f"actual target role placement disagrees: {x['role']} -> {actor}")
    for fr in sn["frames"].values():
        require(set(fr["fixed"]["cast"])==active and set(fr["fixed"]["prop_motion"])==set(inv["prop_anchors"]) and
                fr["fixed"]["active_camera"] in inv["cameras"] and set(fr["art"])==set(inv["art"]),"native frame actor/prop/camera/art inventory mismatch")
    assets=jread(path(root,s["asset_ledger"]));physical=jread(path(root,s["physical_review"]))
    must_refs=list(physical["evidence"])
    for t in tgt.values():
        must_refs.extend(x["owner_approval"] for x in t.get("identity_overrides",{}).values())
    for arow in assets["assets"].values():
        for k in ("license_evidence","owner_approval"):
            if k in arow:must_refs.append(arow[k])
    for item in must_refs:require(item["path"] in deps,"manual proof file must be locked dependency for checkpoint restore")
    asset_checks(root,inv,assets)
    physical_checks(root,physical,sn,digest(snap_path))
    cinema_report=cinematic.assess(root,s,clock,jread(path(root,s["cinematic_plan"])),sn,deps)
    fixed={"contract_sha256":digest(cpath),"story_sha256":c["story_sha256"],"clock_sha256":c["source_clock_sha256"],
           "range":[a,b],"blender_first_frame":s["blender_first_frame"],"fps":sn["fps"],"resolution":sn["resolution"],"camera_render_mapping":sn["camera_render_mapping"],
           "cinematic_plan_sha256":digest(path(root,s["cinematic_plan"])),"role_inventory":sn["roles"],"cameras":sn["cameras"],"prop_anchors":sn["prop_anchors"],"actor_identities":sn["actor_identities"],
           "frame_fixed":{k:row["fixed"] for k,row in sn["frames"].items()}}
    if s["stage"]=="V1.2":
        require(s["v11_lock"] in deps,"V1.2 lacks locked V1.1 artifact")
        lock=jread(path(root,s["v11_lock"]))
        require(lock["schema"]==1 and lock["stage"]=="V1.1" and lock["status"]=="LOCKED" and
                lock["fixed_sha256"]==hashval(lock["fixed"]),"invalid V1.1 stage lock")
        require(lock["fixed"]==fixed,"V1.2 changed locked cast/camera/lens/acting/prop motion/timing/story; reopen V1.1")
        distinct(lock["reviewers"])
    return {"fixed":fixed,"fixed_sha256":hashval(fixed),"snapshot_sha256":digest(snap_path),"stage":s["stage"],
            "contract_sha256":digest(cpath),"audio_policy":audio_policy,"cinematic_report":cinema_report,"art_sha256":hashval({k:v["art"] for k,v in sn["frames"].items()})}

def issues(events, require_closed=False):
    states={};fingerprints={};ids={}
    for x in events:
        issue,kind,who=x["issue_id"],x["event"],x["by"]
        require(issue and who and x["timestamp_utc"],"issue event identity/time missing")
        basis=x["basis_sha256"];require(SHA.fullmatch(basis),"issue basis must be exact")
        prev=states.get(issue)
        if kind=="FAIL":
            require(x["role"]=="qa" and x["rule"] and x["source_pts"] and x["subject"] and x["evidence"] and x["reason"],"QA FAIL lacks rule/time/actual evidence/reason")
            group=(x["rule"],x["source_pts"],x["subject"])
            require(group not in fingerprints or fingerprints[group]==issue,"repeat defect must use original issue ID")
            require(prev is None or prev["state"]=="FIX" and prev["basis"]==basis or
                    prev["state"]=="PASS" and basis not in ids.get(issue,set()) and x.get("regression_reason","").strip(),"invalid re-FAIL / unchanged submission")
            if prev:require(who==prev["qa"],"reviewer changed without escalation")
            fingerprints[group]=issue
            states[issue]={"state":"FAIL","basis":basis,"qa":who,"producer":None if prev is None else prev["producer"]}
        elif kind=="ACK":
            require(prev and prev["state"]=="FAIL" and basis==prev["basis"] and who!=prev["qa"] and x["role"]=="producer" and
                    x["root_cause"] and x["fix_plan"],"ACK must identify producer/root cause and plan on failed basis")
            prev.update(state="ACK",producer=who)
        elif kind=="FIX":
            require(prev and prev["state"]=="ACK" and who==prev["producer"] and basis!=prev["basis"] and
                    basis not in ids.get(issue,set()) and x["fix"] and x["regression_prevention"] and x["retest_evidence"],"same submission/missing concrete fix or prevention")
            prev.update(state="FIX",basis=basis)
        elif kind=="PASS":
            require(prev and prev["state"]=="FIX" and who==prev["qa"] and who!=prev["producer"] and basis==prev["basis"] and
                    x["role"]=="qa" and x["evidence"] and x["reason"],"QA PASS must retest exact fixed basis and not self-pass")
            prev.update(state="PASS")
        elif kind=="ESCALATE":
            require(prev and prev["state"] in {"FAIL","ACK","FIX"} and who in {prev["qa"],prev["producer"]} and x["reason"],"bad escalation")
            prev.update(state="ESCALATE")
        elif kind=="ROOT_RESOLVE":
            require(prev and prev["state"]=="ESCALATE" and x["role"]=="root" and who not in {prev["qa"],prev["producer"]} and x["resolution"],"bad root resolution")
            # Resolution opens another producer/QA iteration, never grants silent PASS.
            prev.update(state="FAIL",basis=basis)
        else:raise ValueError("unknown QA event")
        ids.setdefault(issue,set()).add(basis)
    if require_closed:require(all(x["state"]=="PASS" for x in states.values()),"unresolved QA issue")
    return {"issues":{k:v["state"] for k,v in states.items()},"closed":all(v["state"]=="PASS" for v in states.values()),
            "scope":"protocol integrity only; actual agent identity/QA evidence reviewed separately"}
def append_issue(file,event):
    file.parent.mkdir(parents=True,exist_ok=True)
    with file.open("a+",encoding="utf-8") as f:
        fcntl.flock(f,fcntl.LOCK_EX);f.seek(0)
        rows=[json.loads(line) for line in f if line.strip()]
        result=issues(rows+[event]);f.seek(0,os.SEEK_END)
        f.write(json.dumps(event,sort_keys=True,ensure_ascii=False)+"\n");f.flush();os.fsync(f.fileno())
        return result
def read_issues(file):
    return [json.loads(l) for l in file.read_text().splitlines() if l.strip()]

def read_pcm(p,samples):
    with wave.open(str(p),"rb") as f:
        require(f.getnchannels()==2 and f.getframerate()==48000 and f.getsampwidth()==2 and f.getnframes()==samples,"audio must be exact 48k stereo PCM16 and output clock")
        data=array.array("h");data.frombytes(f.readframes(samples))
    if os.sys.byteorder!="little":data.byteswap()
    return data

def srt_duration(text):
    # Require nonempty, strictly ordered timestamps. Language is human-checked against lock.
    pat=re.compile(r"^(\d\d):(\d\d):(\d\d),(\d\d\d) --> (\d\d):(\d\d):(\d\d),(\d\d\d)$")
    prev=0;ends=[]
    for block in re.split(r"\n\s*\n",text.strip()):
        lines=block.splitlines()
        require(len(lines)>=3 and lines[0].strip().isdigit() and any(t.strip() for t in lines[2:]),"bad/empty SRT cue")
        m=pat.fullmatch(lines[1].strip());require(m,"bad SRT timestamp")
        nums=list(map(int,m.groups()));t=lambda n:((n[0]*60+n[1])*60+n[2])*1000+n[3]
        require(all(0<=nums[i]<60 for i in (1,2,5,6)),"invalid SRT clock")
        a,b=t(nums[:4]),t(nums[4:]);require(a>=prev and b>a,"overlapping/unordered SRT");prev=b;ends.append(b)
    require(ends,"empty subtitles");return ends[-1]

def de_ch_audio_mode(m,source_sha,policy,fixture_test):
    require(policy["mode"]==family.ch_mode(m["episode"]) and not fixture_test and policy["source_sha256"]==source_sha
            and policy["episode"]==m["episode"] and m["episode"] in family.CH_EPISODES,
            "missing real production de-CH job policy")
    require(m["audience_locale"]=="de-CH" and m["subtitle_metadata"]=={"locale":"de-CH","sha256":m["subtitles"]["sha256"]},"de-CH subtitle metadata missing or stale")
    return {"replace_source_dialogue_with_de_ch_no_source_dialogue_overlay"}

def audio_validate(root,manifest,wav,frames,source_sha,policy=None,fixture_test=False):
    m=jread(manifest);n=frames*1600
    lang=policy["delivery_language"] if policy else "en"
    allowed_modes={"replace_source_dialogue_with_en_no_source_dialogue_overlay","retain_authorized_english_dialogue"} if lang=="en" else {"replace_en_with_vi_no_source_dialogue_overlay"}
    if lang=="de-CH":
        allowed_modes=de_ch_audio_mode(m,source_sha,policy,fixture_test)
    require(m["schema"]==1 and m["source_sha256"]==source_sha and m["source_language"].strip() and
            m["script_language"]==m["voice_language"]==m["subtitle_language"]==lang and m["dialogue_mode"] in allowed_modes,
            "audio replacement/language/source contract mismatch; English default, historic VI only if locked")
    script=ref(root,m["dialogue_script"])
    if policy:require(digest(script)==policy["dialogue_script_sha256"],"dialogue script differs from locked production contract")
    require(m["script_language_review"].strip(),"dialogue script language review missing")
    distinct(m)
    subtitle=ref(root,m["subtitles"]);voice=ref(root,m["voice"])
    if lang=="de-CH":
        family.ch_text(subtitle.read_text(encoding="utf-8"))
        family.ch_text(script.read_text(encoding="utf-8"))
    require(srt_duration(subtitle.read_text())*30<=frames*1000,"subtitle exceeds exact output duration")
    require(digest(wav)==m["mix_sha256"],"master audio bytes mismatch")
    master=read_pcm(wav,n);v=read_pcm(voice,n)
    require(m["rights_note"].strip() and m["voice_language_review"].strip() and m["subtitle_language_review"].strip() and
            m["dialogue_removal_review"].strip() and m["perceptual_listening"] in {"REVIEWED","UNVERIFIED"},"audio rights/manual language/dialogue evidence missing")
    # Independent same-source BGM/SFX proof requires authorized actual supplied
    # component files, not a guessed separation from a mixed clip.
    mode=m["stem_mode"];require(mode in {"independent_source_stems","mixed_or_separated_unverified","authorized_recorded_substitute"},"unknown source stem provenance")
    require(isinstance(m["claim_unchanged_source_bgm_sfx"],bool),"missing parity claim")
    provenance=family.audio_provenance(root,m,["voice","bgm","sfx"] if mode=="independent_source_stems" else ["voice","bed"],source_sha,fixture_test)
    provenance["production_audio_eligible"] = not fixture_test and bool(policy)
    if m["dialogue_mode"]=="retain_authorized_english_dialogue" and not fixture_test:
        require(m["source_language"]=="en" and m["audio_provenance"]["components"]["voice"]["origin"]=="user_supplied_source","retained English voice must be authorized original source dialogue")
    if mode=="independent_source_stems":
        a,b=ref(root,m["bgm"]),ref(root,m["sfx"])
        require(m["stem_provenance"]=="user_supplied_independent_stems" and m["stem_authorization_note"].strip(),"independent stem source/authorization missing")
        x,y=read_pcm(a,n),read_pcm(b,n)
        require(m["claim_unchanged_source_bgm_sfx"],"independent proof inconsistent")
        for i,(g,h,z) in enumerate(zip(x,y,v)):
            expected=g+h+z
            require(-32768<=expected<=32767 and master[i]==expected,"master altered BGM/SFX/VO timing/gain or clipped")
    else:
        require(not m["claim_unchanged_source_bgm_sfx"],"mixed/separated/substitute track cannot claim identical original BGM/SFX")
        require(m["limitation_note"].strip() and m["leakage_status"] in {"MEASURED","UNVERIFIED_NOT_SEPARABLE","NOT_APPLICABLE_SUBSTITUTE"},"mixed source leakage/limitation not reported")
        if m["leakage_status"]=="MEASURED":ref(root,m["leakage_evidence"])
        bed=read_pcm(ref(root,m["bed"]),n)
        require(m["bed_provenance"].strip(),"mixed/substitute bed provenance missing")
        if mode=="authorized_recorded_substitute":
            ref(root,m["owner_substitute_approval"])
            require(m["leakage_status"]=="NOT_APPLICABLE_SUBSTITUTE","substitute leakage status mismatch")
        for i,(x,z) in enumerate(zip(bed,v)):
            expected=x+z
            require(-32768<=expected<=32767 and master[i]==expected,"master not exact declared bed + approved dialogue VO or clipped")
    ready=(mode=="independent_source_stems" or mode=="authorized_recorded_substitute" or m["leakage_status"]=="MEASURED")
    return {"subtitle":subtitle,"voice_sha256":digest(voice),"stem_mode":mode,"source_bgm_sfx_claim":m["claim_unchanged_source_bgm_sfx"],"audio_candidate_ready":ready,
            "delivery_language":lang,"dialogue_script_sha256":digest(script),"policy_bound_to_job":bool(policy),"production_provenance":provenance,
            "technical_audio":"exact master/voice clock, SRT bounds and declared stem parity checks", "perceptual_listening":m["perceptual_listening"],
            "manual_limits":"No automatic proof of spoken language, rights, semantic stem independence, laughter/dialogue leakage or intelligibility."}
