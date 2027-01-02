"""Compare two new no-render actual native diagnostic artifacts. Never stitch or approve.
Independent authenticated server/job/upload observations must be verified separately.
"""
import argparse,copy,json,hashlib
from pathlib import Path
from check_remote_native import digest,sha,is_sha,need
from scene_matrix_recipe import R5D_OFFICIAL,R5D_ANCHOR_SHA,r5d_numeric_from_world,close_numeric

def validate_diagnostic(d):
    need(d["status"]=="ACTUAL_NATIVE_MATERIAL_DIAGNOSTIC_ONLY_NO_RENDER_NO_STITCH_NO_SOURCE_QA" and d["actual_render_call_count"]==0
         and d["renderer_never_invoked"] is True and d["actual_source_media_accessed"] is False and d["actual_source_qa_pass"] is False
         and d["no_raw_pixels_native_or_rig_artifact"] is True and d["clean_reopen_actual"] is True
         and is_sha(d["fresh_native_sha256"]) and d["fresh_native_sha256"]==d["actual_clean_reopened_native_sha256"],
         "diagnostic no-render clean reopen identity invalid")
    need(d["actual_all16_original_rig_fingerprint_equal"] is True and all(is_sha(d[k]) for k in
        ("original_rig_sha256","original_misc_sha256","legacy_static_world_sha256","actual_dependency_audit_sha256","actual_cash_source_variant_packed_sha256","actual_cash_geometry_UV_sha256")),
         "actual original rig/Misc/static current cash proof missing")
    imgs=d["actual_material_images_after_clean_reopen"];need(imgs,"actual per-image metadata absent")
    for name,r in imgs.items():
        l=r["legacy_static_image_row"];s=r["decoded_semantic_identity"];p=r["actual_packed_container"]
        need(l["size"]==s["size"] and l["source"]==s["source"] and (p is None and l["packed_sha256"] is None or p is not None and p["sha256"]==l["packed_sha256"] and is_sha(p["sha256"])),
             "actual image metadata identity differs "+name)
        if s["decoded_available"] and s["finite"]:
            need(is_sha(s["decoded_float32_RGBA_sha256"]) and is_sha(s["decoded_RGBA8_sha256"]),"actual decoded float/RGBA8 hash absent")
        if p is not None and p["format"]=="PNG":
            need(p["chunks"][0]["type"]=="IHDR" and p["chunks"][-1]["type"]=="IEND" and
                 all(is_sha(x["payload_sha256"]) and type(x["length"]) is int and x["length"]>=0 for x in p["chunks"]) and
                 is_sha(p["IDAT_combined_sha256"]),"actual packed PNG chunk descriptor missing")
    lock=d["legacy_static_inputs"];need(lock["fresh_native_sha256"]==d["fresh_native_sha256"] and len(lock["rows"])==2,"actual pre-save static identity differs")
    for row in lock["rows"]:
        c=row["actual_legacy_components"]
        for key,rows in (("existing_packed_images","actual_legacy_image_rows"),("all_meshes_and_UV","actual_mesh_UV_id_hashes"),
            ("other_action_channels","actual_action_channel_hashes"),("noncash_materials","actual_non_cash_material_rows"),("objects_static","actual_objects_static_records")):
            need(c[key]==digest(row[rows]),"legacy component digest differs from retained full evidence "+key)
    need(lock["rows"][0]["actual_legacy_components"]==lock["rows"][1]["actual_legacy_components"],"cash-only legacy static lock failed")
    st=lock["rows"][1]["actual_legacy_components"]
    need(d["legacy_static_world_sha256"]==digest({"locked_noncash_native_static_inputs":st,
        "actual_cash_mesh_UV":d["actual_cash_geometry_UV_sha256"],
        "actual_cash_print_packed_sha256":d["actual_cash_source_variant_packed_sha256"],
        "original_rig_sha256":d["original_rig_sha256"],"original_misc_sha256":d["original_misc_sha256"]}),
        "legacy static world aggregate recompute differs")
    ss=d["actual_material_states"];need([x["ordinal"] for x in ss]==[48,77,90,93],"actual diagnostic state coverage missing")
    for s in ss:
        raw=s["actual_legacy_material_rows"];sem=s["actual_semantic_diagnostic_only_rows"]
        need(digest(raw)==s["actual_legacy_material_state_sha256"] and digest(sem)==s["actual_semantic_diagnostic_only_sha256"],"legacy/material diagnostic state digest differs")
        need({r["material"]:digest(r) for r in raw}==s["actual_legacy_material_id_hashes"] and {r["material"]:digest(r) for r in sem}==s["actual_semantic_diagnostic_only_material_id_hashes"],"actual per-material digest differs")
        w=s["actual_normalized_world_row"];need(w["ordinal"]==s["ordinal"] and w["fresh_native_sha256"]==d["fresh_native_sha256"] and w["source_pts"]==s["ordinal"]*512 and
            digest(w["evaluated_world"])==w["world_sha256"] and w["evaluated_world"]["lighting"]["material_state_sha256"]==digest(raw),"actual legacy material/world binding differs")
        converted=copy.deepcopy(raw);sem_map={r["material"]:r for r in sem}
        for mat in converted:
            mat["explicit_material_render_properties"]=sem_map[mat["material"]]["explicit_material_render_properties"]
            for node in mat["nodes"]:
                if "actual_image_pixels" not in node:continue
                name=s["actual_material_image_binding_names"][mat["material"]+"/"+node["name"]]
                im=imgs[name];sem_im=im["decoded_semantic_identity"]
                need(sem_im["decoded_available"] and sem_im["finite"] and node["actual_image_pixels"]==
                     {"rgba8_sha256":sem_im["decoded_RGBA8_sha256"],"packed_sha256":im["legacy_static_image_row"]["packed_sha256"],"size":sem_im["size"]},
                     "legacy node image identity differs from actual decoded image witness")
                node["actual_image_pixels"]=sem_im
        need(converted==sem,"semantic material mapping changed non-image property/node/link unexpectedly")
    return True

def compare(a,b):
    validate_diagnostic(a);validate_diagnostic(b)
    need(a["fresh_native_sha256"]!=b["fresh_native_sha256"],"actual fresh independent native lineages required")
    ca=a["legacy_static_inputs"]["rows"][1]["actual_legacy_components"];cb=b["legacy_static_inputs"]["rows"][1]["actual_legacy_components"]
    static_diff=[k for k in ca if ca[k]!=cb.get(k)]
    ai=a["actual_material_images_after_clean_reopen"];bi=b["actual_material_images_after_clean_reopen"]
    image_diffs=[]
    for k in sorted(set(ai)|set(bi)):
        x,y=ai.get(k),bi.get(k)
        if x==y:continue
        row={"image":k,"name_present_both":x is not None and y is not None}
        if x is not None and y is not None:
            row.update({"semantic_identity_equal":x["decoded_semantic_identity"]==y["decoded_semantic_identity"],
                        "actual_decoded_identity_usable":all(v["decoded_semantic_identity"]["decoded_available"] and v["decoded_semantic_identity"]["finite"] for v in (x,y)),
                        "legacy_packed_sha_equal":x["legacy_static_image_row"]["packed_sha256"]==y["legacy_static_image_row"]["packed_sha256"],
                        "left_container":x["actual_packed_container"],"right_container":y["actual_packed_container"]})
        image_diffs.append(row)
    states=[]
    for x,y in zip(a["actual_material_states"],b["actual_material_states"]):
        rawA=x["actual_legacy_material_id_hashes"]; rawB=y["actual_legacy_material_id_hashes"]
        semA=x["actual_semantic_diagnostic_only_material_id_hashes"];semB=y["actual_semantic_diagnostic_only_material_id_hashes"]
        wa=copy.deepcopy(x["actual_normalized_world_row"]["evaluated_world"]);wb=copy.deepcopy(y["actual_normalized_world_row"]["evaluated_world"])
        del wa["lighting"]["material_state_sha256"];del wb["lighting"]["material_state_sha256"]
        states.append({"ordinal":x["ordinal"],"legacy_digest_equal":x["actual_legacy_material_state_sha256"]==y["actual_legacy_material_state_sha256"],
            "legacy_material_ids_differ":[k for k in sorted(set(rawA)|set(rawB)) if rawA.get(k)!=rawB.get(k)],
            "semantic_material_ids_differ":[k for k in sorted(set(semA)|set(semB)) if semA.get(k)!=semB.get(k)],
            "all_other_actual_world_fields_equal":wa==wb,
            "image_bindings_equal":x["actual_material_image_binding_names"]==y["actual_material_image_binding_names"]})
    same_active=all(not s["semantic_material_ids_differ"] and s["all_other_actual_world_fields_equal"] and s["image_bindings_equal"] for s in states)
    same_images=all(x.get("semantic_identity_equal") is True and (x.get("legacy_packed_sha_equal") is True or x.get("actual_decoded_identity_usable") is True) for x in image_diffs)
    same_original=all(a[k]==b[k] for k in ("original_rig_sha256","original_misc_sha256","actual_cash_source_variant_packed_sha256","actual_cash_geometry_UV_sha256"))
    return {"status":"DIAGNOSTIC_COMPARISON_REQUIRES_INDEPENDENT_REVIEW_NOT_PRODUCTION_APPROVAL",
            "actual_legacy_static_component_differences":static_diff,"actual_image_differences":image_diffs,
            "actual_state_differences":states,"actual_render_relevant_material_and_world_witnesses_equal_in_new_no_render_diagnostics":same_active and same_images and same_original,
            "only_legacy_packed_images_component_differs":static_diff==["existing_packed_images"],
            "actual_original_rig_misc_cash_equal":same_original,
            "historical_pilot_stitch_authorized":False,"historical_material_semantic_proof_reconstructed":False,
            "actual_render_or_source_qa_pass":False,
            "note":"New no-render diagnostics cannot reconstruct absent historical pilot material evidence. Even exact diagnosed metadata difference requires independent review and newly approved exact recipe before a future render pilot."}
def main():
    ap=argparse.ArgumentParser();ap.add_argument("--left",type=Path,required=True);ap.add_argument("--right",type=Path,required=True);ap.add_argument("--output",type=Path,required=True);a=ap.parse_args()
    need(not a.output.exists(),"fresh output required")
    r=compare(json.loads(a.left.read_text()),json.loads(a.right.read_text()))
    with a.output.open("x") as f:json.dump(r,f,indent=2);f.write("\n")
    print(r["status"],sha(a.output))
if __name__=="__main__":main()
