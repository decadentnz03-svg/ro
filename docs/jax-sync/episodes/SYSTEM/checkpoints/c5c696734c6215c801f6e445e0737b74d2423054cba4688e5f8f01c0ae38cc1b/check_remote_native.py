#!/usr/bin/env python3
"""Remote-native evidence companion. No change to canonical local scene gate.

Local byte/structure/media checks; a live authorized connector observation is
collected independently by each reviewer, NOT authenticated by offline JSON.
"""

import argparse
from datetime import datetime, timezone
from fractions import Fraction
import hashlib
import io
import json
import math
import os
from pathlib import Path, PurePosixPath
import re
import subprocess
import sys
import tempfile
import zipfile

from PIL import Image, ImageChops, ImageStat

SCHEMA = "jax-remote-native/1"
REPO = "decadentnz03-svg/ro"
MAX_FILE = 2 * 1024**3
PROTOCOLS = {
 "superhero-full/1": {
   "steps": ["Verify pinned public ordinary docs","Build one fresh native, render every ordinal f0–101, encode videos","Verify actual full clock, video and metadata allowlist","Run actions/upload-artifact@ea165f8d65b6e75b540449e92b4886f43607fa02"],
   "markers": ["CLEAN REOPEN ALL REQUIRED STEPPED MISC","ACTUAL SAME GITHUB NATIVE CHUNK","ACTUAL GITHUB UNIFORM FULL102","ACTUAL GITHUB FULL102 UNIFORM CANDIDATE"],
   "props": {"piano","cash","actual_native_placard_grips"},
   "adapter":"scripts/github_runner_scene001_full.py",
   "essential":["scripts/github_runner_scene001_full.py","scripts/render_scene001_native.py","scripts/rebuild_native_cast.py","scripts/build_scene001_native.py","scripts/repair_scene001_R5c_source_head_yaw.py","scripts/convert_cash_donor.py","native-build-R5b-proof.json"]
 },
 "principal-full/1": {
   "steps": ["Verify exact pinned public numeric-only recipe","Build one fresh native, read back actual world and render all130","Verify strict derived video and actual native proof allowlist","Run actions/upload-artifact@ea165f8d65b6e75b540449e92b4886f43607fa02"],
   "markers": ["ACTUAL_NATIVE_READBACK","ACTUAL PUBLIC CI CHUNK COMPLETE","ACTUAL COMPLETE PUBLIC CI FULL130 LOSSLESS AND PREVIEW","ACTUAL GITHUB FULL130 UNIFORM PRINCIPAL CANDIDATE"],
   "props": {"clipper_grip_gap","tail_endpoint_gap","actual_source_projection","native_actor_hair_blob_identity"},
   "adapter":"ci-public-principal/prepare_and_render_public_ci.py",
   "essential":["ci-public-principal/prepare_and_render_public_ci.py","ci-public-principal/ci_render_numeric_scene01.py","ci-public-principal/ci_native_contact_readback.py","ci-public-principal/ci_apply_numeric_scene01.py","ci-public-principal/SCENE01-R4b-numeric-native-recipe.json","ci-public-principal/public-inputs.json"]
 }
}

# Specific authorized corrected recipe, not a generic alias for R4b.
PR_R5D_PROTOCOL = "principal-r5d-full/1"
PR_R5D_PREFIX = "docs/jax-sync/episodes/PRINCIPAL/checkpoints/52f7e0ce64875451d338deef82d157156adb0494e4aee6aebd46a57e28a95228"
PR_R5D_HEAD = "3e5e6589f9daf96986d21f776240c4208ae07a26"
PR_R5D_MANIFEST_SHA = "e7db47f6926d77f54cfb0dda1c35d2d46393f8e361472358b20042ac7ffe5bae"
PR_R5D_NUMERIC_SHA = "98516341c28b2baf3900a3e1918fab88fb966e6a8226664e76985f5ba8fa37fa"
PR_R5D_WORKFLOW = ".github/workflows/jax-principal-r5d-github-full-scene001.yml"
PR_R5D_WORKFLOW_SHA = "bd9961a8d6e0ecc69fa71e443251b64c33d453b6f7fdec0a4616aa29fe39afed"
PR_R5D_SOURCE_SHA = "aecc03f6061811819399625638e9268feda546d54be36248199711124be41dfc"
PR_R5D_CLOUD = "025f9316a5334715908e51168ca15afa4014f7782fc928d8e48e9b039912af8c"
PR_R5D_REL = "ci-public-principal-r5d/"
PR_R5D_FILES = {
    'ci-public-principal-r5d/SCENE01-R5d-numeric-native-recipe.json': '98516341c28b2baf3900a3e1918fab88fb966e6a8226664e76985f5ba8fa37fa',
    'ci-public-principal-r5d/SCENE01-caption-exact.json': '5b203127889ecbeb7959f571b66d528927808df012f6907fb747538c39f72a69',
    'ci-public-principal-r5d/actual-corrected-numeric-only-export-proof.json': 'd2681ea324ac9012902a19db5a48c8045170bfd329411547f3d44b490a1295fd',
    'ci-public-principal-r5d/ci_apply_numeric_scene01.py': '4f2bdc6de479a958c4f2c2640a18f368f53017a88b6ac2fdb589de0bf7573c53',
    'ci-public-principal-r5d/ci_native_contact_readback.py': 'e4fdd8fcdfbb83472ad04abf17e474d35b835bdcf4bdd74ba52a8396cf23b075',
    'ci-public-principal-r5d/ci_render_numeric_scene01.py': 'fe7ce6d70c115a31e26bc97f29f97d89d039be2477e69ca748db1c5ce37dbf34',
    'ci-public-principal-r5d/own-authored-knit-numeric-recipe.json': '45ad69fd09812e9adcd3cd53d8b8973dba1bfd7709b7901a4a8bfe1e40701bfa',
    'ci-public-principal-r5d/own-knit-mom-arm-signed-int-rows.json': '39b0dbaf649c8913c492615589a7ab12f3f98ca370e11df8fffc58233e629bc3',
    'ci-public-principal-r5d/own-knit-mom-torso-back-signed-int-rows.json': '687ebf458be275b00c35e4e8811fa3c162185e3ab3808ea52c382b6366e18754',
    'ci-public-principal-r5d/own-knit-mom-torso-signed-int-rows.json': 'f5b5352e21bb636d9008bd3a1665485bb68296f0a1c32d981dccd27c531acc82',
    'ci-public-principal-r5d/prepare_and_render_public_ci.py': '2e95e5b8b059f7c81edd1e85eeba902a719039cd8036c1f137e7237b4405ecb9',
    'ci-public-principal-r5d/public-inputs.json': '8989b7fd4d5048d19d83c18ee44ecb4bb87b6c698fae6042894e1b6c2faa1c85',
}
PROTOCOLS[PR_R5D_PROTOCOL] = {**PROTOCOLS["principal-full/1"],
    "adapter":PR_R5D_REL+"prepare_and_render_public_ci.py",
    "essential":list(PR_R5D_FILES)}
PRINCIPAL_PROTOCOLS = {"principal-full/1", PR_R5D_PROTOCOL}

SH_R5D_PROTOCOL = "superhero-r5d-uniform-full/1"
SH_R5D_PREFIX = "docs/jax-sync/episodes/SUPERHERO/checkpoints/b7bd6dceef9f8a975c5bdb8b88b2b682f0cb7d3d30fc7e5c102e5c85baf3829e"
SH_R5D_HEAD = "61743c3e58b1b13314b79c6ffa7566d15878b552"
SH_R5D_MANIFEST_SHA = "af24cc66a05936734a295c2a3c60153d8fb1b45bbab42721cf498646801aee9a"
SH_R5D_WORKFLOW = ".github/workflows/jax-superhero-r5d-uniform-full-scene001.yml"
SH_R5D_WORKFLOW_SHA = "c3f3d8e35c2f20fbbdc32eec472798194fa11df99e105242e98e64ec337e2c2f"
SH_R5D_AUTH_PATH = "docs/jax-sync/matrix-dispatch-pins/SUPERHERO-R5d-uniform-full102.json"
SH_R5D_AUTH_PIN_SHA = "5d15c37402c480f483955d8b803674c0c3087345bb78ffc4fc25b57bc58d8c84"
SH_R5D_AUTH_SHA = "5a39fc01e4cbf17ebd8af83779e77ae09625b9a8151108c0996b2988d85b1b19"
SH_R5D_SOURCE = "1fb65bca6280e2b672f08f1c8c21cfad56dd462c204f2fa3059e9a435c564133"
SH_R5D_CLOUD = "cd942f1e81a94bad3b719e9eb65bc9737321e29ac60a64273d352b7aa3b5c2dc"
SH_R5D_NATIVE = "2d7b2465f3c94f8f3e2765cadf2aba888728b11ccd5089508b11b6a7ab795c3c"
SH_R5D_ARTIFACT_SHA = "c6fc06f9c5cb1fb65674804e331e4e02f4f22e427cd9b72860499ee104ca610b"
SH_R5D_FULL_WORLD = "b6be8eb08ac9ac1a172dcd245d42d06f3fefbbb1aa6e955d4939c61ffb075ab5"
SH_R5D_INPUT_MANIFEST = "876002dd35274082e1a9b62b3687b04fc67b765617d02fc88d95302b620d83a5"
SH_R5D_ACTORS = ["Hero","BlondeFan","BrunetteFan","BlueFan","WhiteFan","Statue"]
SH_R5D_FILES = {'scripts/rebuild_native_cast.py': '17bbe8bdfec312f730c93eb674b915b2de8ad0a4dd16e8feb2f38ef1ab47d900', 'scripts/build_scene001_native.py': '25d0116769e872b7954f4ba8bbb7972cbb2c896b7a423e2e83a1f364c0c40d9f', 'scripts/stabilize_scene001_camera.py': 'b808df178d1cc66de895e8ef822b20ca8f3f34525c0a89421b74b35dbd542c76', 'scripts/refine_scene001_after_actual_anchors.py': 'bb70581546af7cd70bbdf7a0792f3b4d1832d3ef51ae4956e085acb34b2ac8ae', 'scripts/finalize_scene001_preview_camera.py': 'a29c005135793b53d3f27f0e1492616436a8b52a9e39d986a67b28d1b7f1a59c', 'scripts/repair_scene001_R5_actual.py': 'ae56101af92bc89b1dedb8a88187233bfbaf7426ff28480677f1b27aa7a7d4ba', 'scripts/refine_scene001_R5b.py': 'f932e2deb906803e1c5d98bd1a980d6feb3faf20e7e51bb7d65a4b1d19fdc6ea', 'scripts/repair_scene001_R5c_source_head_yaw.py': '2f4cd4d1cdb461b33558d158f562ea0152895145fcb7a6be3a5e80c38b4777ac', 'scripts/rebuild_cast_atlas.py': 'd493ca21be359c9190a5dc11d31377efb4eebf3d269ef4e61e56b59a9ca2051d', 'scripts/convert_cash_donor.py': '0dc70d32c7611c74afd8499c8e2d87aeba73d96ee03108f2fa25220e8123ba1e', 'scripts/repair_scene001_R5d_remote_cash_readability.py': 'b19b616b87751c74ee6f40efe8449a3cb2e09b942d1ca7eda0b8243aa40471f0', 'scripts/render_scene001_R5d_remote_current_exact.py': '585529f61c297e17341aba755f26a3bd3257ce362b39a04520b0c2fe25544e8e', 'scripts/github_runner_scene001_R5d_uniform_full.py': 'e9a717f6d03675a3252d493edeb294bc21199b8ed510fef86dd4628a379b8933', 'scripts/verify_R5d_uniform_full.py': '726b5c8aa5c5afaf4e0a637a7ec640c38953fa0b8dbd9bbdd45ae69b0904596c', 'scripts/scene_matrix_recipe.py': '1ffa8652a8b40693fbcdd1a84fa8a2d71b71dd880b3fc940dbc85e647ece2a1b', 'scripts/check_remote_native.py': '29ea19af8aeb8912bf5522f85b1a14333dc9f2363399202302dd5de1639f468f', 'SH-R5d-uniform-policy.json': '75c5f9c016fa81a0f620b9f1072fa92c9d764e77e5f9b398e150f18b484c3b53', 'SH-R5d-matrix-runtime-setup.txt': 'f4ac152d033b1d1e768c8fd5f57c490016cf33cc26fde954863c08c355633321', 'matrix-approved-cloud-numeric-anchors.json': 'c03da1e4f2c5237d3b5b97b8c94d63f8128dcd3be25bc94562cb892b3125b125', 'SCENE001-recovery-source-landmark-diagnostics.json': 'bceff7b500fbaa1f7197b2022c7b5930cd8b1548e99fdd1c09b8f190dead7664', 'cast-source-original-anchor-manifest.json': 'a3e91712cdca245a2c696a95581f5f04f7cfe1315f00c77aeeff0757bd9708bc', 'native-build-R5b-proof.json': '7f50b7cb3d96427a929ab599d70f76535fbb8d08d456257dafdf086d235c6f8e', 'banknote-actual-conversion-proof.json': '2ed0e4c68ca9252e9d250e51c1927bdac26aa224dfe75d55b7bf45db271dda49'}
SH_R5D_INPUTS = {("cash_raw_sha256",):"e18717706f657f93f28d0be374c333168e04ae4c4e8bd5e68b944e2196d4874f",
 ("cash_compatible_sha256",):"63e4c7882d4a280424d7b8bdea7853579de428837e7eafed28c7bbd6bcd4c277"}
PROTOCOLS[SH_R5D_PROTOCOL] = {
 "steps":["Verify exact authorized current R5d uniform public recipe","Prepare verified Blender and pinned public runtime","Build one fresh original native and render actual uniform full102","Verify complete actual uniform derived-only media and native proof","Run actions/upload-artifact@ea165f8d65b6e75b540449e92b4886f43607fa02"],
 "markers":["ACTUAL CLEAN REOPEN MISC all required packed native","ACTUAL R5D UNIFORM CURRENT NATIVE CLEAN REOPEN","ACTUAL GITHUB UNIFORM R5D FULL102 SOURCE QA PENDING","ACTUAL R5D SINGLE UNIFORM FULL102 DERIVED VIDEO VERIFIED","ACTUAL CONVERTED DONOR "+SH_R5D_INPUTS[("cash_compatible_sha256",)],"HEAD is now at 80a4d15","80a4d152e7f34c38513b5b0d8279552b41dc468f"],
 "props":PROTOCOLS["superhero-full/1"]["props"],
 "adapter":"scripts/github_runner_scene001_R5d_uniform_full.py","essential":list(SH_R5D_FILES)
}


class Blocked(ValueError):
    pass


def need(test, message):
    if not test:
        raise Blocked(message)


def canon(j):
    return json.dumps(j, sort_keys=True, separators=(",", ":"), ensure_ascii=False,
                      allow_nan=False).encode("utf-8")


def digest(j):
    return hashlib.sha256(canon(j)).hexdigest()


def sha(p):
    with p.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def is_sha(s, n=64):
    return isinstance(s, str) and re.fullmatch("[0-9a-f]{%d}" % n, s) is not None


def get_json(p):
    return json.loads(p.read_text(encoding="utf-8"))


def utc(s):
    q = datetime.fromisoformat(s.replace("Z", "+00:00"))
    need(q.tzinfo is not None, "timestamp must include timezone")
    return q.astimezone(timezone.utc)


def relpath(s):
    p = PurePosixPath(s)
    need(isinstance(s, str) and p.as_posix() == s and not p.is_absolute()
         and all(x not in ("", ".", "..") for x in p.parts)
         and not any(x in s for x in ("\\", "\x00", "\n", "\r")), "unsafe relative path")
    return p


def file_ref(root, row):
    need(isinstance(row, dict) and set(row) >= {"path", "sha256"}, "file pin missing")
    rp = relpath(row["path"])
    p = root / rp
    need(p.is_file() and p.resolve().is_relative_to(root.resolve())
         and not any((root / PurePosixPath(*rp.parts[:i])).is_symlink()
                     for i in range(1, len(rp.parts)+1)), "file missing/unsafe")
    need(0 < p.stat().st_size <= MAX_FILE and is_sha(row["sha256"])
         and sha(p) == row["sha256"], "file digest mismatch: " + str(rp))
    if "bytes" in row:
        need(row["bytes"] == p.stat().st_size, "file size changed")
    return p


def git_blob(p):
    data = p.read_bytes()
    return hashlib.sha1(b"blob " + str(len(data)).encode() + b"\0" + data).hexdigest()


def ptr(j, p):
    need(isinstance(p, list) and len(p) > 0, "receipt JSON path required")
    for k in p:
        j = j[k]
    return j


def scope_fields(packet):
    need(packet["schema"] == SCHEMA, "remote schema mismatch")
    s = packet["scope"]
    p = packet["producer_id"]
    need(isinstance(p, str) and p and is_sha(s["source_sha256"]), "producer/source identity missing")
    need(isinstance(s["scene_id"], str) and s["scene_id"] and isinstance(s["episode"], str)
         and type(s["first"]) is int and type(s["last"]) is int
         and 0 <= s["first"] <= s["last"], "bad scene scope")
    need(type(s["scene_number"]) is int and s["scene_number"]>=1, "scene number missing")
    need(s["version"] == "V1", "this companion covers remote V1 only; V2 canonical lock remains")
    need(all(isinstance(v, str) and v for v in s["actor_ids"]) and s["actor_ids"]
         and len(set(s["actor_ids"])) == len(s["actor_ids"]), "bad scene cast")
    need(Fraction(s["source_time_base"]) > 0, "bad source clock")
    need(packet["remote"]["artifact_protocol"] in PROTOCOLS,"unsupported remote artifact protocol; no generic bypass")
    if packet["remote"]["head_sha"] == PR_R5D_HEAD:
        need(packet["remote"]["artifact_protocol"] == PR_R5D_PROTOCOL,
             "actual corrected PRINCIPAL head cannot use historical protocol")
    if packet["remote"]["artifact_protocol"] == PR_R5D_PROTOCOL:
        need(s["source_sha256"]==PR_R5D_SOURCE_SHA and s["first"]==0 and s["last"]==129
             and s["scene_number"]==1 and set(s["actor_ids"])=={"JAX","MOM"}
             and Fraction(s["source_time_base"])==Fraction(1,15360)
             and PR_R5D_CLOUD in s["prior_cloud_native_sha256"],
             "wrong corrected PRINCIPAL scope/source/native exclusion")
    if packet["remote"]["head_sha"]==SH_R5D_HEAD:
        need(packet["remote"]["artifact_protocol"]==SH_R5D_PROTOCOL,
             "current uniform SUPERHERO head cannot use historical profile")
    if packet["remote"]["artifact_protocol"]==SH_R5D_PROTOCOL:
        need(s["source_sha256"]==SH_R5D_SOURCE and (s["first"],s["last"],s["scene_number"])==(0,101,1)
             and set(s["actor_ids"])==set(SH_R5D_ACTORS) and Fraction(s["source_time_base"])==Fraction(1,15360)
             and SH_R5D_CLOUD in s["prior_cloud_native_sha256"],
             "wrong exact uniform SUPERHERO current source/scope")
    need(PROTOCOLS[packet["remote"]["artifact_protocol"]]["props"]<=set(s["required_prop_world_fields"]),"required source-specific actual prop fields omitted")
    return s


def contract_basis(packet):
    r=packet["remote"];return digest({"scope":packet["scope"],"remote_protocol":r["artifact_protocol"],"repository":r["repository"],"head_sha":r["head_sha"],"workflow_path":r["workflow_path"],"recipe_manifest_sha256":r["recipe_manifest_sha256"],"pinned_files":r["pinned_files"],"required_steps":r["required_steps"],"required_log_markers":r["required_log_markers"],"input_checks":r["input_checks"]})


def sha_equal(x, y, msg):
    need(is_sha(x) and x == y, msg)


def live_observation(packet, obs, root, expected_role=None):
    """Cross-check a fresh independently fetched authorized CONNECTOR observation.

    This function does NOT reach connector credentials. Never use producer-provided
    observation JSON; reviewer obtains it independently at review time.
    """
    r = packet["remote"]
    need(r["repository"] == REPO and is_sha(r["head_sha"], 40), "wrong repository/commit")
    need(obs.get("transport") == "authorized GitHub connector live read",
         "live connector observation is required; producer receipt alone is insufficient")
    role, who = obs["role"], obs["reviewer_id"]
    need(role in ("qa5", "root") and who == packet["reviewer_ids"][role] and who != packet["producer_id"],
         "observer is not independent")
    if expected_role:
        need(role == expected_role, "wrong independent observer")
    seen = utc(obs["observed_utc"])
    need(seen <= datetime.now(timezone.utc), "observation future-dated")
    a, j, ar = obs["run"], obs["job"], obs["artifact"]
    need(a["id"] == r["run_id"] and a["head_sha"] == r["head_sha"]
         and a["head_branch"] == r["branch"] and a["repository"]["full_name"] == REPO
         and a["head_repository"]["full_name"] == REPO
         and a["workflow_id"] == r["workflow_id"] and a["path"] == r["workflow_path"]
         and a["run_attempt"] == r["run_attempt"] and a["event"] == "push"
         and a["status"] == "completed" and a["conclusion"] == "success",
         "live GitHub run identity/status mismatch")
    need(utc(a["updated_at"]) <= seen, "observation before actual run completion")
    need(j["id"] == r["job_id"] and j["run_id"] == a["id"]
         and j["name"] == r["job_name"] and j["status"] == "completed"
         and j["conclusion"] == "success", "live GitHub job mismatch")
    steps = {x["name"]: x for x in j["steps"]}
    proto=PROTOCOLS[r["artifact_protocol"]]
    need(set(proto["steps"])<=set(r["required_steps"]) and len(set(r["required_steps"])) == len(r["required_steps"]),
         "required successful build/render/verification steps absent")
    need(all(n in steps and steps[n]["status"] == "completed"
             and steps[n]["conclusion"] == "success" for n in r["required_steps"]),
         "current live job did not complete required steps")
    wr = ar["workflow_run"]
    need(ar["id"] == r["artifact_id"] and ar["name"] == r["artifact_name"]
         and ar["expired"] is False and wr["id"] == a["id"]
         and wr["head_sha"] == a["head_sha"] and wr["head_branch"] == a["head_branch"]
         and ar["digest"] == "sha256:" + r["artifact"]["sha256"]
         and ar["size_in_bytes"] == r["artifact"]["bytes"],
         "live artifact identity/server digest mismatch")
    need(utc(ar["created_at"]) <= seen, "artifact observation precedes actual creation")
    need(obs["commit"]["sha"] == r["head_sha"], "live Git commit differs")
    live_files = obs["pinned_files"]
    for row in r["pinned_files"]:
        p = file_ref(root, row["local"])
        actual = live_files[row["repo_path"]]
        need(actual["ref"] == a["head_sha"] and actual["git_blob_sha"] == git_blob(p)
             and actual["sha256"] == row["local"]["sha256"],
             "live committed workflow/recipe bytes mismatch")
    pinmap = {row["repo_path"]:row for row in r["pinned_files"]}
    need(len(pinmap)==len(r["pinned_files"]) and r["workflow_path"] in pinmap and r["recipe_manifest_repo_path"] in pinmap,
         "exact workflow and recipe manifest must be read from current commit")
    prefix=str(PurePosixPath(r["recipe_manifest_repo_path"]).parent)
    manifest=get_json(file_ref(root,pinmap[r["recipe_manifest_repo_path"]]["local"]))["files"]
    need(r["adapter_repo_path"]==prefix+"/"+proto["adapter"] and isinstance(manifest,dict),
         "wrong protocol-specific adapter/manifest")
    for rel in proto["essential"]:
        repo_path=prefix+"/"+rel
        need(repo_path in pinmap and rel in manifest and
             pinmap[repo_path]["local"]["sha256"]==manifest[rel]["sha256"],
             "exact essential public source build input/adapter not verified at current commit")
    if r["artifact_protocol"] == PR_R5D_PROTOCOL:
        check_pr_r5d_contract(r,pinmap,manifest,root)
    if r["artifact_protocol"] == SH_R5D_PROTOCOL:
        check_sh_r5d_contract(r,pinmap,manifest,root)
    log = file_ref(root, r["job_log"])
    need(obs["job_log_sha256"] == r["job_log"]["sha256"], "live job log hash mismatch")
    logtext = log.read_text(encoding="utf-8")
    markers = r["required_log_markers"]
    need(set(proto["markers"])<=set(markers) and all(isinstance(x, str) and len(x) >= 12 for x in markers)
         and all(x in logtext for x in markers),
         "actual job-log reopen/render markers missing")
    need(obs.get("verified_contract_basis_sha256")==contract_basis(packet) and obs.get("verified_contract_notes"),"reviewer must independently inspect exact workflow/adapter/recipe/input contract; not producer-selected claims")
    return digest(obs)


def check_pr_r5d_contract(r,pinmap,manifest,root):
    """Exact specific current GH technical run and ordinary recipe bytes.
    Earlier live_observation already compared every local file against the
    independently fetched actual commit Git blob and byte digest.
    """
    need(r["head_sha"] == PR_R5D_HEAD and r["branch"]=="jax/principal-r5d-github-full-scene001"
         and r["run_id"]==52878194283 and r["job_id"]==163700149095
         and r["workflow_id"]==475091867 and r["run_attempt"]==1
         and r["artifact_id"]==18296450974,
         "wrong corrected PRINCIPAL actual authorized run identity")
    need(r["recipe_manifest_repo_path"]==PR_R5D_PREFIX+"/manifest.json"
         and r["recipe_manifest_sha256"]==PR_R5D_MANIFEST_SHA
         and r["adapter_repo_path"]==PR_R5D_PREFIX+"/"+PROTOCOLS[PR_R5D_PROTOCOL]["adapter"]
         and r["workflow_path"]==PR_R5D_WORKFLOW,
         "wrong corrected PRINCIPAL recipe/adapter path or manifest pin")
    need(pinmap[PR_R5D_WORKFLOW]["local"]["sha256"]==PR_R5D_WORKFLOW_SHA
         and pinmap[r["recipe_manifest_repo_path"]]["local"]["sha256"]==PR_R5D_MANIFEST_SHA,
         "wrong corrected PRINCIPAL workflow or manifest bytes")
    for rel,expected in PR_R5D_FILES.items():
        need(manifest[rel]["sha256"]==expected
             and pinmap[PR_R5D_PREFIX+"/"+rel]["local"]["sha256"]==expected,
             "wrong corrected PRINCIPAL required recipe bytes: "+rel)
    inp=get_json(file_ref(root,pinmap[PR_R5D_PREFIX+"/"+PR_R5D_REL+"public-inputs.json"]["local"]))
    expected={x["runner_relative_path"]:x["sha256"] for x in inp["inputs"]}
    actual={x["name"]:x["expected_sha256"] for x in r["input_checks"]}
    need(len(expected)==14 and len(actual)==len(r["input_checks"]) and actual==expected,
         "corrected PRINCIPAL exact 14 public input digest log checks required")


def check_sh_r5d_contract(r,pinmap,manifest,root):
    need((r["head_sha"],r["branch"],r["run_id"],r["job_id"],r["workflow_id"],r["run_attempt"],r["artifact_id"])==
         (SH_R5D_HEAD,"jax/superhero-r5d-uniform-full-scene001",52882666957,163714966287,475117368,1,18297410060)
         and r["artifact"]["sha256"]==SH_R5D_ARTIFACT_SHA and r["artifact"]["bytes"]==50352319
         and r["fresh_native_sha256"]==SH_R5D_NATIVE,
         "wrong exact uniform SUPERHERO actual run/native/artifact")
    need(r["recipe_manifest_repo_path"]==SH_R5D_PREFIX+"/manifest.json"
         and r["recipe_manifest_sha256"]==SH_R5D_MANIFEST_SHA
         and r["adapter_repo_path"]==SH_R5D_PREFIX+"/"+PROTOCOLS[SH_R5D_PROTOCOL]["adapter"]
         and r["workflow_path"]==SH_R5D_WORKFLOW,
         "wrong exact uniform SUPERHERO recipe/adapter path")
    need(pinmap[SH_R5D_WORKFLOW]["local"]["sha256"]==SH_R5D_WORKFLOW_SHA
         and pinmap[r["recipe_manifest_repo_path"]]["local"]["sha256"]==SH_R5D_MANIFEST_SHA
         and pinmap[SH_R5D_AUTH_PATH]["local"]["sha256"]==SH_R5D_AUTH_PIN_SHA,
         "wrong uniform SUPERHERO workflow/manifest/actual public authorization pin")
    for rel,expected in SH_R5D_FILES.items():
        need(manifest[rel]["sha256"]==expected and pinmap[SH_R5D_PREFIX+"/"+rel]["local"]["sha256"]==expected,
             "wrong uniform SUPERHERO required recipe bytes: "+rel)
    inputs={tuple(x["receipt_path"]):x["expected_sha256"] for x in r["input_checks"]}
    need(inputs==SH_R5D_INPUTS and len(r["input_checks"])==2,
         "exact uniform SUPERHERO original/converted CC0 input receipt pins required")

def unpack_artifact(packet, root, temp):
    r = packet["remote"]
    p = file_ref(root, r["artifact"])
    layout = r["layout"]
    required={"receipt","frame_manifest","world","master","preview"}
    if r["artifact_protocol"] in PRINCIPAL_PROTOCOLS:required|={"reconstruction","runner_identity","readme"}
    if r["artifact_protocol"]==SH_R5D_PROTOCOL:required.add("normalized_world")
    need(set(layout) == required, "artifact layout incomplete")
    names = list(layout.values())
    need(len(set(names))==len(required) and all(len(relpath(x).parts)==1 for x in names),"bad artifact names")
    need(all(PurePosixPath(layout[x]).suffix == ".json" for x in ("receipt","frame_manifest","world"))
         and all(PurePosixPath(layout[x]).suffix == ".mp4" for x in ("master","preview")),
         "artifact must contain only derived videos and compact JSON evidence")
    if r["artifact_protocol"] in PRINCIPAL_PROTOCOLS:
        need(all(PurePosixPath(layout[x]).suffix==".json" for x in ("reconstruction","runner_identity")) and PurePosixPath(layout["readme"]).suffix==".txt","bad extra proof layout")
    if r["artifact_protocol"]==SH_R5D_PROTOCOL:
        need(PurePosixPath(layout["normalized_world"]).suffix==".json","uniform SUPERHERO normalized world proof is required")
    with zipfile.ZipFile(p) as z:
        infos = z.infolist()
        need(len(infos) == len(names) and {x.filename for x in infos} == set(names),
             "full artifact allowlist mismatch (no still-only/source/native/extra artifact)")
        need(sum(x.file_size for x in infos) <= MAX_FILE, "artifact too large")
        for info in infos:
            need(not info.is_dir() and not ((info.external_attr >> 16) & 0o170000) == 0o120000
                 and 0 < info.file_size <= MAX_FILE, "unsafe/empty artifact entry")
            q = temp / info.filename
            with z.open(info) as src, q.open("xb") as out:
                while block := src.read(1 << 20):
                    out.write(block)
    return {k: temp / n for k, n in layout.items()}


def probe(path):
    p = subprocess.run(["ffprobe", "-v", "error", "-show_streams", "-show_frames",
        "-show_entries", "stream=index,codec_type,width,height,time_base:frame=media_type,stream_index,best_effort_timestamp",
        "-of", "json", str(path)], capture_output=True, text=True, timeout=180, check=False)
    need(p.returncode == 0, "actual video cannot be probed")
    q = json.loads(p.stdout)
    videos = [v for v in q["streams"] if v["codec_type"] == "video"]
    need(len(videos) == 1, "exactly one video stream required")
    v = videos[0]
    pts = [int(f["best_effort_timestamp"]) for f in q["frames"]
           if f.get("media_type") == "video" and f["stream_index"] == v["index"]]
    need(pts and all(y > x for x,y in zip(pts,pts[1:])), "missing or nonmonotone decoded PTS")
    tb = Fraction(v["time_base"])
    return {"pts": pts, "tb": tb, "elapsed": [(x-pts[0])*tb for x in pts],
            "size": (v["width"],v["height"]),
            "silent": len(q["streams"]) == 1}


def pixel_hashes(p):
    q = subprocess.run(["ffmpeg","-v","error","-threads","2","-noautorotate","-i",str(p),
                        "-map","0:v:0","-an","-fps_mode","passthrough","-pix_fmt","rgb24",
                        "-c:v","rawvideo","-threads","2","-f","framehash","-hash","sha256","-"],
                       capture_output=True,text=True,timeout=300,check=False)
    need(q.returncode == 0,"actual RGB decode failed")
    rows=[x.split(",")[-1].strip() for x in q.stdout.splitlines() if x and not x.startswith("#")]
    need(rows and all(is_sha(x) for x in rows),"missing decoded RGB hashes")
    return rows


def vector(x, n):
    return isinstance(x, list) and len(x) == n and all(type(z) in (int,float) and math.isfinite(z) for z in x)


def matrix(x):
    return isinstance(x,list) and len(x)==4 and all(vector(y,4) for y in x)


def verify_videos(a,s,pts,rgb):
    elapsed=[(x-pts[0])*Fraction(s["source_time_base"]) for x in pts]
    master=probe(a["master"]); preview=probe(a["preview"])
    need(master["silent"] and preview["silent"] and master["size"]==preview["size"]
         and master["elapsed"]==elapsed and preview["elapsed"]==elapsed,
         "full video clock/size/audio differs from exact scene")
    need(pixel_hashes(a["master"])==rgb,"lossless master decoded RGB does not match current actual native frames")
    # Compact preview is lossy; it cannot be a substitute for source comparison.
    # Reject gross unrelated decoded frames despite an otherwise identical clock.
    # This is only a generous encoding-similarity sanity bound, NOT a source/style gate.
    ms=stream_rgb(a["master"],master["size"]); ps=stream_rgb(a["preview"],master["size"]); per=[]
    try:
        for _ in rgb:
            x=next(ms,None);y=next(ps,None);need(x is not None and y is not None,"preview frame missing")
            diff=ImageChops.difference(Image.frombytes("RGB",master["size"],x),Image.frombytes("RGB",master["size"],y))
            per.append(sum(ImageStat.Stat(diff).mean)/3)
        need(next(ms,None) is None and next(ps,None) is None,"preview extra frames")
    finally:ms.close();ps.close()
    need(max(per)<=18 and sum(per)/len(per)<=12,"same-clock preview is not sufficiently related to verified master")
    return master,{"mean_8bit_abs_error":sum(per)/len(per),"max_frame_mean_8bit_abs_error":max(per),
                   "not_pixel_equivalence":True}


def tech(packet, root, out, observations):
    s=scope_fields(packet)
    r=packet["remote"]
    need(observations, "live connector observer required")
    seen={}; seen_utc={}
    for o in observations:
        need(o["role"] not in seen, "duplicate live reviewer role")
        seen[o["role"]]=live_observation(packet,o,root)
        seen_utc[o["role"]]=o["observed_utc"]
    need(len(set(packet["reviewer_ids"].values()) | {packet["producer_id"]}) == 3,
         "producer/QA5/root identities must be distinct")
    a=unpack_artifact(packet,root,out)
    if r["artifact_protocol"] in PRINCIPAL_PROTOCOLS:
        return principal_tech(packet,root,a,seen,seen_utc,observations[0]["run"]["created_at"])
    rec=get_json(a["receipt"]); man=get_json(a["frame_manifest"]); world=get_json(a["world"])
    if r["artifact_protocol"]==SH_R5D_PROTOCOL:
        from sh_r5d_uniform_evidence import check_uniform_actual
        check_uniform_actual(packet,root,a,rec,man,world)
    # Adapter uses the same output contract as the verified public SUPERHERO full
    # candidate. Other producers normalize their own real proof without inventing data.
    scope=rec["scope"]
    gh=scope["actual_github"]
    need(str(r["run_id"]) == gh["GITHUB_RUN_ID"] and str(r["run_attempt"]) == gh["GITHUB_RUN_ATTEMPT"]
         and gh["GITHUB_SHA"] == r["head_sha"] and scope["scope_range"]==[s["first"],s["last"]],
         "runner receipt not current run/scope")
    need(scope["formal_qa_pass"] is False and scope["formal_production_start"] is False
         and scope["no_private_reference_input"] is True
         and rec["same_native_binary_claim"] is False and rec["mixed_cloud_pixels"] is False
         and rec["whole_scene_source_qa_pass"] is False and rec["source_visual_qa_pending"] is True
         and rec["no_raw_source_or_native_artifact"] is True,
         "runner cannot self-approve/reuse cloud output or leak source")
    sha_equal(scope["source_identity_sha256"],s["source_sha256"],"wrong source identity")
    sha_equal(scope["docs_manifest_sha256"],r["recipe_manifest_sha256"],"wrong recipe manifest")
    recipe=[x for x in r["pinned_files"] if x["repo_path"]==r["recipe_manifest_repo_path"]]
    need(len(recipe)==1 and recipe[0]["local"]["sha256"]==r["recipe_manifest_sha256"],"recipe pin not live verified")
    need(scope["upstream_commit"]==s["upstream_commit"] and is_sha(s["upstream_commit"],40),"wrong original upstream pin")
    fresh=rec["fresh_native_sha256"]
    sha_equal(fresh,r["fresh_native_sha256"],"fresh native digest mismatch")
    need(is_sha(rec["historical_cloud_candidate_native_sha256"]) and
         fresh!=rec["historical_cloud_candidate_native_sha256"] and fresh not in s["prior_cloud_native_sha256"],
         "old cloud native is not this actual runner native")
    need(rec.get("actual_current_required_misc_clean_reopen") is True and
         (rec.get("all16_original_rig_fingerprint_equal") is True or
          rec.get("original_native_rig_fingerprint_equal") is True),
         "missing original native rig/Misc clean-reopen witness")
    pins=r["input_checks"]
    need(isinstance(pins,list) and {tuple(x.get("receipt_path",[])) for x in pins}>={("cash_raw_sha256",),("cash_compatible_sha256",)},"actual CC0 source/converted cash input pin checks absent")
    for x in pins:
        sha_equal(ptr(rec,x["receipt_path"]),x["expected_sha256"],"input asset mismatch: "+x["name"])
    for key,item in (("full_lossless_master","master"),("derived_preview","preview"),
                     ("framehash_manifest","frame_manifest"),("actual_world_track","world")):
        need(rec[key]["file"]==a[item].name and rec[key]["sha256"]==sha(a[item]),
             "artifact internal digest mismatch: "+item)
    need(man["actual_native_sha256"]==fresh and man["source_identity_sha256"]==s["source_sha256"]
         and Fraction(man["source_time_base"])==Fraction(s["source_time_base"])
         and man["decoded_master_rgb_exact_all"] is True,
         "render manifest source/native/clock mismatch")
    nums=list(range(s["first"],s["last"]+1))
    rows=man["rows"]; worlds=world["rows"]
    need(man["frame_count"]==len(nums) and [x["ordinal"] for x in rows]==nums
         and [x["ordinal"] for x in worlds]==nums and world["actual_native_sha256"]==fresh,
         "full exact ordinals/native world track required")
    pts=[x["source_pts"] for x in rows]
    need(all(type(x) is int for x in pts) and all(b>a for a,b in zip(pts,pts[1:])),
         "invalid source PTS")
    expected_elapsed=[(x-pts[0])*Fraction(s["source_time_base"]) for x in pts]
    expected_rgb=[]
    for row,w in zip(rows,worlds):
        need(row["actual_native_sha256"]==fresh and w["scene_native_sha256"]==fresh
             and w["pts"]==row["source_pts"] and w["native_raw_frame_sha256"]==row["native_raw_png_sha256"],
             "mixed provider/native/PTS/raw frame evidence")
        for key in ("native_raw_png_sha256","native_raw_rgb24_sha256","captioned_render_png_sha256",
                    "captioned_render_rgb24_sha256"):
            need(is_sha(row[key]),"missing actual frame/pixel hash")
        need(is_sha(row["native_world_json_sha256"]) and
             hashlib.sha256(json.dumps(w,indent=2).encode()).hexdigest()==row["native_world_json_sha256"],
             "actual world record bytes do not match frame producer hash")
        need(matrix(w["camera_matrix"]) and type(w["camera_lens"]) in (int,float)
             and math.isfinite(w["camera_lens"]) and w["camera_lens"]>0,
             "actual evaluated camera witness missing")
        actors=w["actor_samples"]
        need(set(s["actor_ids"]) <= set(actors),"declared scene native actor absent")
        for role in s["actor_ids"]:
            roledata=actors[role]
            need(roledata["rig_equivalent"] is True and matrix(roledata["root_world_matrix"])
                 and roledata["misc"] not in ("",None),"original rig/Misc/world transform absent")
            for side in ("left","right"):
                need(vector(roledata[side+"_hand"]["distal_endpoint_world_xyz"],3)
                     and vector(roledata[side+"_foot"]["evaluated_sole_xyz"],3),
                     "actual hand/sole world witness absent")
        # This is structural contact evidence; human phase-based native/source review required.
        need(s["required_prop_world_fields"] and all(k in w and w[k] is not None for k in s["required_prop_world_fields"]),
             "scene-specific actual prop/contact record absent")
        expected_rgb.append(row["captioned_render_rgb24_sha256"])
    master,preview_similarity=verify_videos(a,s,pts,expected_rgb)
    return {"files":a,"receipt":rec,"rows":rows,"world":worlds,"pts":pts,"render_probe":master,
            "live_hashes":seen,"live_observed_utc":seen_utc,"run_created_utc":observations[0]["run"]["created_at"],"fresh":fresh,"rgb":expected_rgb,"preview_similarity":preview_similarity}


def principal_tech(packet,root,a,seen,seen_utc,run_created):
    s=packet["scope"];r=packet["remote"];rec=get_json(a["receipt"]);m=get_json(a["frame_manifest"])
    w=get_json(a["world"]);recon=get_json(a["reconstruction"]);identity=get_json(a["runner_identity"])
    fresh=rec["actual_native_sha256"]
    need(str(r["run_id"])==str(rec["github_run_id"])==str(identity["run_id"])
         and str(r["run_attempt"])==str(identity["run_attempt"])
         and rec["github_workflow_commit"]==identity["commit"]==r["head_sha"],
         "fresh PRINCIPAL runner receipt mismatch")
    sha_equal(fresh,r["fresh_native_sha256"],"fresh principal native SHA mismatch")
    need(identity["source_visual_qa_pending"] is True and identity["same_cloud_native_binary_claim"] is False
         and identity["no_raw_source_native_or_rig_upload"] is True and rec["source_QA_pending"] is True
         and m["not_source_QA_pass"] is True and m["separate_lineage_do_not_mix"] is True
         and recon["actual_source_media_available"] is False and recon["not_source_QA_pass"] is True
         and w["production_receipt"] is None and w["not_source_QA_pass"] is True,
         "PRINCIPAL cannot claim old production approval or mixed provider")
    need(m["cloud_native_reference_sha256"]!=fresh and fresh not in s["prior_cloud_native_sha256"],
         "prior cloud native not actual remote native")
    need(identity["manifest_sha256"]==r["recipe_manifest_sha256"],"wrong PRINCIPAL recipe manifest")
    if r["artifact_protocol"]==PR_R5D_PROTOCOL:
        need(w.get("numeric_recipe_sha256")==m.get("numeric_recipe_sha256")==recon.get("current_numeric_recipe_sha256")==PR_R5D_NUMERIC_SHA
             and m.get("cloud_native_reference_sha256")==recon.get("current_cloud_native_reference_sha256")==PR_R5D_CLOUD,
             "corrected PRINCIPAL numeric recipe/native reference not current")
        need(len(w["native_original_body_rig_diff"])==12 and len(w["required_packed_native_misc_actual"])==4
             and w.get("actual_current_unintended_triangle_contacts")==0 and w.get("global_shadows") is True,
             "corrected PRINCIPAL exact actual original rig/Misc/physical proof absent")
    need(all(identity["actual_output_sha256"][v.name]==sha(v) for k,v in a.items() if k!="runner_identity")
         and set(identity["actual_output_sha256"])=={v.name for k,v in a.items() if k!="runner_identity"},
         "actual PRINCIPAL artifact envelope hash mismatch")
    for k,p in (("frame_manifest_sha256","frame_manifest"),("actual_native_readback_sha256","world"),
                ("actual_lossless_master_sha256","master"),("actual_compact_preview_sha256","preview")):
        need(rec[k]==sha(a[p]),"PRINCIPAL receipt internal hash mismatch")
    need(m["actual_native_readback_sha256"]==sha(a["world"]) and
         m["actual_lossless_master"]["sha256"]==sha(a["master"]) and
         m["actual_compact_silent_preview"]["sha256"]==sha(a["preview"]) and
         m["actual_lossless_master"]["exact_actual_raw_RGB_binding_verified"] is True and
         identity["actual_full_lossless_decoded_rgb_verified"] is True,
         "PRINCIPAL derived video/world manifest mismatch")
    need(recon["actual_pose_checks_all130"] and recon["actual_native_original_body_pivots_geometry"]
         and recon["actual_Misc_native_all130"] and w["clean_reopen_actual"] is True
         and all(x==fresh for x in (m["actual_reconstructed_native_sha256"],w["native_checkpoint_sha256"],
                                   recon["actual_reconstructed_native_sha256"],identity["actual_native_sha256"])),
         "current native pose/rig/Misc/reopen proof missing")
    need(all(x==s["source_sha256"] for x in (rec["source_reference_sha256"],m["source_sha256_metadata"],
          w["source_reference_sha256"],recon["current_cloud_source_reference_sha256"])),
         "PRINCIPAL original source identity mismatch")
    need(w["native_original_body_rig_diff"] and all(x["topology_exact"] and x["pivot_exact"] and x["parent_exact"]
         and is_sha(x["source_mesh_sha256"]) for x in w["native_original_body_rig_diff"]),"native original geometry audit absent")
    need(w["required_packed_native_misc_actual"] and all(x["packed"] and x["nonblank"] and
         is_sha(x["actual_float_pixel_digest"]) for x in w["required_packed_native_misc_actual"]),
         "actual packed original Misc proof absent")
    log=file_ref(root,r["job_log"]).read_text(encoding="utf-8")
    expected_names={"repo/assets/cast/jax/avatar.json","repo/scripts/stage.py","repo/lab/v2/face.py",
      "repo/handoff/face/RbxFacePanelRig_v0.1_MrXen0.zip","preflight/props/cc0-food/apple.glb",
      "preflight/props/cc0-food/lemon.glb","preflight/props/cc0-food/Textures/colormap.png"}
    pins=r["input_checks"];need(expected_names <= {x["name"] for x in pins},"required public donor/CC0 asset pins absent")
    for x in pins:
        d=x["expected_sha256"];need(is_sha(d) and
           ("verified existing public CI source "+x["name"]+" "+d) in log,
           "actual PRINCIPAL input digest log absent: "+x["name"])
    nums=list(range(s["first"],s["last"]+1));rows=m["actual_frames"];world=w["actual_current_all_frames"]
    need([x["ordinal"] for x in rows]==nums and [x["ordinal"] for x in world]==nums
         and rec["actual_frame_count"]==len(nums) and w["source_frames_numeric"]==len(nums),
         "PRINCIPAL all current ordinal readback required")
    rgb=[];pts=[];normalized=[]
    for row,wr in zip(rows,world):
        p=row["source_pts_numeric"];pts.append(p)
        need(wr["source_pts"]==p and Fraction(row["source_time_base"])==Fraction(s["source_time_base"])
             and is_sha(row["actual_render_sha256"]) and is_sha(row["actual_render_decoded_rgb_sha256"])
             and row["lossless_master_decoded_rgb_sha256"]==row["actual_render_decoded_rgb_sha256"],
             "PRINCIPAL current frame/time/raw hash mismatch")
        need(matrix(wr["camera_world_matrix"]) and type(wr["camera_lens"]) in (int,float)
             and math.isfinite(wr["camera_lens"]) and wr["camera_lens"]>0,"PRINCIPAL actual camera proof absent")
        for role in s["actor_ids"]:
            need(role in ("JAX","MOM") and vector(wr[role+"_root"],3),"PRINCIPAL current world actor root absent")
            prefix={"JAX":"Jax","MOM":"Mom"}[role]
            need(all(matrix(x) for x in wr["native_existing_joint_world_matrices"][prefix].values())
                 and len(wr["native_existing_joint_world_matrices"][prefix])==6
                 and all(vector(wr["feet_actual_sole_world"][role][side],3) for side in ("Left","Right")),
                 "PRINCIPAL native joints/evaluated sole absent")
        need(wr["misc_current"]==wr["misc_expected"] and type(wr["misc_MOM"]) is int
             and vector(wr["JAX_cuff_world"],3) and vector(wr["MOM_native_distal_grip"],3)
             and all(k in wr for k in s["required_prop_world_fields"]),"PRINCIPAL native hand/Misc/prop absent")
        need(isinstance(wr["overlap_candidates"],list) and isinstance(wr["actual_tooth_surface_depth_witnesses"],list),
             "PRINCIPAL actual physical surface witness absent")
        # Normalized alias from actual native-baked caption render, not fictitious raw/caption layers.
        h=row["actual_render_decoded_rgb_sha256"];rgb.append(h)
        normalized.append({"ordinal":row["ordinal"],"source_pts":p,"captioned_render_rgb24_sha256":h})
    master,similarity=verify_videos(a,s,pts,rgb)
    return {"files":a,"receipt":rec,"rows":normalized,"world":world,"pts":pts,"render_probe":master,
            "live_hashes":seen,"live_observed_utc":seen_utc,"run_created_utc":run_created,"fresh":fresh,
            "rgb":rgb,"preview_similarity":similarity}

def stream_rgb(path, size, first=None, last=None):
    args=["ffmpeg","-v","error","-threads","2","-noautorotate","-i",str(path),"-map","0:v:0","-an"]
    if first is not None:
        args += ["-vf",f"select=between(n\\,{first}\\,{last})"]
    args += ["-fps_mode","passthrough","-pix_fmt","rgb24","-c:v","rawvideo","-threads","2","-f","rawvideo","-"]
    proc=subprocess.Popen(args,stdout=subprocess.PIPE,stderr=subprocess.DEVNULL)
    count=size[0]*size[1]*3
    try:
        while data:=proc.stdout.read(count):
            need(len(data)==count,"truncated actual RGB frame")
            yield data
        need(proc.wait(timeout=120)==0,"actual RGB stream failed")
    finally:
        proc.stdout.close()
        if proc.poll() is None:
            proc.kill();proc.wait()


VISIBILITY={"VISIBLE","OCCLUDED_IN_SOURCE","SOURCE_DETAIL_UNAVAILABLE","NOT_APPLICABLE"}
PHASE_FIELDS=("cause_and_effect","actor_and_prop","hand_owner_before_contact_transfer_release_after",
 "hand_prop_relative_motion_and_deformation","native_attachment_and_distal_endpoint","root_vs_ground_background_camera",
 "left_foot_plant_lift_land_gap_slip","right_foot_plant_lift_land_gap_slip","visibility_or_source_exception")
def evidence_text(x):
    return isinstance(x,str) and bool(x.strip())

def source_spec(spec,s,source_count):
    need((spec["source_sha256"],spec["scene_id"],spec["first"],spec["last"])==
         (s["source_sha256"],s["scene_id"],s["first"],s["last"]),"exact source scene intent identity mismatch")
    need(evidence_text(spec["story_intent"]) and spec["source_viewing"],"actual source story/viewing intent missing")
    for edge,limit in (("lead_in",s["first"]-1),("payoff",s["last"]+1)):
        x=spec.get(edge)
        need(x is not None or (edge=="lead_in" and limit<0) or
             (edge=="payoff" and limit>=source_count),"actual source context edge missing")
        if x is not None:
            need(0<=x["first"]<=x["last"]<source_count and
                 (x["last"]==limit if edge=="lead_in" else x["first"]==limit),"source contextual edge not exact")
    def partition(rows,kind):
        need(rows and len({x["id"] for x in rows})==len(rows),"duplicate/empty "+kind)
        n=s["first"]
        for row in rows:
            need(row["first"]==n and row["first"]<=row["last"]<=s["last"],"source "+kind+" not contiguous")
            n=row["last"]+1
        need(n==s["last"]+1,"source "+kind+" missing range")
    shots=spec["shots"];phases=spec["phases"];partition(shots,"shots");partition(phases,"phases")
    for row in phases:
        need(row["key_ordinals"] and set(row["key_ordinals"])<=set(range(row["first"],row["last"]+1))
             and row["key_ordinals"]==sorted(set(row["key_ordinals"])) and
             set(row["actor_ids"])<=set(s["actor_ids"]) and len(set(row["actor_ids"]))==len(row["actor_ids"])
             and all(evidence_text(row[k]) for k in PHASE_FIELDS),"canonical source phase detail/key ordinals missing")
    return shots,phases

def check_source_context(doc,s,spec,src,q,root,target):
    need((doc["source_sha256"],doc["scene_id"])==(s["source_sha256"],s["scene_id"]),
         "stale original source context")
    for edge in ("lead_in","payoff"):
        interval=spec.get(edge);evidence=doc.get(edge)
        if interval is None:
            need(evidence is None,"source boundary has invented context")
            continue
        need(isinstance(evidence,dict),"actual source lead/payoff context proof missing")
        first,last=interval["first"],interval["last"]
        rows=evidence["rows"]
        need([x["ordinal"] for x in rows]==list(range(first,last+1)),"context frame coverage mismatch")
        normal=file_ref(root,evidence["normal_silent_source"]); slow=file_ref(root,evidence["slow_silent_source"])
        n=probe(normal);sl=probe(slow)
        need(n["size"] in (q["size"],target) and sl["size"]==n["size"] and n["silent"] and sl["silent"],
             "context source clip dimensions/stream mismatch")
        factor=Fraction(evidence["slow_factor"]);need(factor>1,"context slow source proof must be slowed")
        elapsed=[(x-q["pts"][first])*q["tb"] for x in q["pts"][first:last+1]]
        need(n["elapsed"]==elapsed and sl["elapsed"]==[x*factor for x in elapsed],
             "context source clip PTS mismatch")
        rgb=[];originals=stream_rgb(src,q["size"],first,last)
        try:
            for row in rows:
                data=next(originals,None);need(data is not None,"actual context original RGB missing")
                h=hashlib.sha256(data).hexdigest()
                need(row["source_pts"]==q["pts"][row["ordinal"]] and row["source_rgb_sha256"]==h,
                     "context source row differs from exact original")
                imfile=file_ref(root,row["actual_source_png"])
                with Image.open(imfile) as im:
                    need(im.size==q["size"] and hashlib.sha256(im.convert("RGB").tobytes()).hexdigest()==h,
                         "context retained source PNG differs from exact original")
                im=Image.frombytes("RGB",q["size"],data)
                if im.size!=n["size"]:im=im.resize(n["size"],Image.Resampling.LANCZOS)
                rgb.append(hashlib.sha256(im.tobytes()).hexdigest())
            need(next(originals,None) is None,"extra context source RGB frames")
        finally:originals.close()
        need(pixel_hashes(normal)==rgb and pixel_hashes(slow)==rgb,
             "context source-only normal/slow unrelated to actual original RGB")


def visible(x,label):
    need(isinstance(x,dict) and x["visibility"] in VISIBILITY and evidence_text(x["reason"]),
         label+": explicit source visibility/exception evidence required")
    return x["visibility"]=="VISIBLE"

def close_vec(a,b):
    return isinstance(a,list) and vector(b,len(a)) and all(math.isclose(x,y,rel_tol=1e-6,abs_tol=1e-4) for x,y in zip(a,b))

def actor_phase(row,w,expected,plant_refs,s):
    actors=row["actor_samples"]
    need(isinstance(actors,dict) and set(actors)==set(expected["actor_ids"]),"phase actor map must equal source phase cast")
    principal="feet_actual_sole_world" in w
    for actor,o in actors.items():
        if not visible(o,"actor "+actor):
            plant_refs.pop((actor,"left"),None);plant_refs.pop((actor,"right"),None)
            continue
        need(evidence_text(o["motion_note"]),"actual phase motion note missing")
        root=o["root_vs_camera"]
        if visible(root,"root vs camera"):
            need(all(vector(root[k],3) for k in ("root_world_xyz","ground_landmark_world_xyz","camera_world_xyz"))
                 and evidence_text(root["movement_note"]),"root-vs-camera world trajectory absent")
            representation=root.get("representation","NATIVE_ACTOR")
            if representation=="PHYSICAL_SOURCE_DISPLAY":
                need(not principal and actor=="Hero" and "portrait" in w and matrix(w["portrait"]["world_matrix"]),
                     "actual source display native representation missing")
                actual_root=[r[3] for r in w["portrait"]["world_matrix"][:3]]
            else:
                need(representation=="NATIVE_ACTOR","unsupported native root representation")
                actual_root=w[actor+"_root"] if principal else w["actor_samples"][actor]["root_world_xyz"]
            actual_camera=w["camera_world"] if principal else w["camera_world_xyz"]
            need(close_vec(root["root_world_xyz"],actual_root) and close_vec(root["camera_world_xyz"],actual_camera),
                 "phase root/camera not current actual remote world")
            if not principal:
                need(close_vec(root["ground_landmark_world_xyz"],w["ground_landmark_world_xyz"]),
                     "phase ground reference not current actual remote world")
        hp=o["hand_prop"]
        if visible(hp,"hand/prop"):
            need(hp["hand"] in ("LEFT","RIGHT","BOTH","NONE") and "owner" in hp and "prop_id" in hp
                 and all(evidence_text(hp[k]) for k in ("contact_state","relative_motion","deformation_state")),
                 "actual hand/prop ownership/contact/release/deformation record incomplete")
        att=o["native_attachment"]
        if visible(att,"native attachment"):
            need("prop_parent" in att and evidence_text(att["attachment_state"]) and
                 (vector(att.get("distal_endpoint_world_xyz"),3) or
                  (isinstance(att.get("distal_endpoints_world"),dict) and
                  bool(att["distal_endpoints_world"]) and all(vector(v,3) for v in att["distal_endpoints_world"].values()))),
                 "native attachment/distal endpoint missing")
            if not principal:
                actual_end=[w["actor_samples"][actor][side+"_hand"]["distal_endpoint_world_xyz"] for side in ("left","right")]
                supplied=([att["distal_endpoint_world_xyz"]] if "distal_endpoint_world_xyz" in att else
                          list(att["distal_endpoints_world"].values()))
                need(all(any(close_vec(v,wv) for wv in actual_end) for v in supplied),
                     "native attachment distal point differs from actual evaluated hand")
        for side in ("left","right"):
            foot=o[side+"_foot"];key=(actor,side)
            if not visible(foot,side+" foot"):
                plant_refs.pop(key,None);continue
            a=foot["evaluated_sole_xyz"];xy=foot["world_xy"];z=foot["surface_z"];gap=foot["sole_gap_z"]
            need(foot["phase"] in ("PLANTED","LIFT","SWING","LAND","OTHER") and vector(a,3) and vector(xy,2)
                 and type(z) in (int,float) and math.isfinite(z) and type(gap) in (int,float) and math.isfinite(gap)
                 and close_vec(xy,a[:2]) and math.isclose(gap,a[2]-z,rel_tol=1e-6,abs_tol=1e-4),
                 "actual evaluated sole surface/gap/world XY incomplete/inconsistent")
            actual=w["feet_actual_sole_world"][actor][side.title()] if principal else w["actor_samples"][actor][side+"_foot"]["evaluated_sole_xyz"]
            need(close_vec(a,actual),"phase sole not current actual remote world")
            if foot["phase"]=="PLANTED":
                ref=foot["plant_reference_world_xy"];drift=foot["planted_drift_xy"]
                need(vector(ref,2) and vector(drift,2) and close_vec(drift,[x-y for x,y in zip(xy,ref)]),
                     "planted sole drift arithmetic missing")
                need(key not in plant_refs or close_vec(plant_refs[key],ref),"plant reference reset mid-stance")
                plant_refs[key]=ref
            else:plant_refs.pop(key,None)

def current_ref(ordinal,byord):
    row,w,srcsha=byord[ordinal]
    return {"ordinal":ordinal,"source_pts":row["source_pts"],"source_rgb_sha256":srcsha,
            "render_rgb_sha256":row["captioned_render_rgb24_sha256"],"actual_remote_world_row_basis_sha256":digest(w)}

def check_cuts(doc,s,fresh,shots,byord):
    need((doc["source_sha256"],doc["scene_id"],doc["fresh_native_sha256"])==(s["source_sha256"],s["scene_id"],fresh),
         "stale cut evidence")
    expected=list(zip(shots,shots[1:]));rows=doc["cuts"]
    need([(x["left_shot"],x["right_shot"]) for x in rows]==[(x["id"],y["id"]) for x,y in expected],
         "missing/extra internal cut proof")
    for c,(left,right) in zip(rows,expected):
        ln=left["last"]-left["first"]+1;rn=right["last"]-right["first"]+1
        for side,a,b,k in (("before",left["first"],left["last"],ln),("after",right["first"],right["last"],rn)):
            arr=c[side];n=len(arr);need(min(3,k)<=n<=min(5,k),"actual 3–5 cut edge frames required")
            ords=list(range(b-n+1,b+1)) if side=="before" else list(range(a,a+n))
            need([{key:v[key] for key in current_ref(i,byord)} for v,i in zip(arr,ords)]==
                 [current_ref(i,byord) for i in ords],"cut not current actual source/render/world PTS")
        if ln<3 or rn<3:need(evidence_text(c["short_edge_reason"]),"short source cut edge reason missing")
        need(all(c["checks"].get(k) for k in ("camera","story_continuity","gaze","hands","feet","prop")),
             "cut continuity source state/evidence missing")

def check_issues(doc,s,fresh,byord,root,packet):
    need(doc["fresh_native_sha256"]==fresh and not doc["open_issues"],"unresolved/wrong native issue register")
    ids=s["required_prior_issue_ids"];rows=doc["issues"]
    need(isinstance(ids,list) and len(set(ids))==len(ids) and set(ids)<={x["id"] for x in rows}
         and len({x["id"] for x in rows})==len(rows),"required source issue history omitted")
    if not rows:need(not ids and evidence_text(doc["no_prior_issues_reason"]),"empty issue register requires evidence-based no-prior-issues explanation")
    for i in rows:
        n=i["ordinal"];need(n in byord and i["status"]=="FIXED","unresolved issue")
        now=current_ref(n,byord);before=i["before"];after=i["after"]
        need(all(after[k]==v for k,v in now.items()) and before["ordinal"]==n and before["source_pts"]==now["source_pts"]
             and before["source_rgb_sha256"]==now["source_rgb_sha256"] and before["render_rgb_sha256"]!=now["render_rgb_sha256"],
             "issue retest not same current source/time corrected render")
        old=file_ref(root,before["actual_before_render"])
        with Image.open(old) as im:need(hashlib.sha256(im.convert("RGB").tobytes()).hexdigest()==before["render_rgb_sha256"],
                                        "prior actual issue render digest mismatch")
        b=digest({k:v for k,v in i.items() if k!="retests"});re=i["retests"]
        need({x["role"] for x in re}=={"qa5","root"} and len(re)==2 and all(x["decision"]=="PASS"
             and x["basis_sha256"]==b and x["reviewer_id"]==packet["reviewer_ids"][x["role"]] for x in re),
             "current issue needs independent QA5/root actual retest")
        rr={x["role"]:utc(x["reviewed_utc"]) for x in re}
        need(rr["root"]>=rr["qa5"],"issue root approval precedes QA5")
        if i.get("regression"):file_ref(root,i["rollback_evidence"])
    return rows

def full_private(packet, root, t):
    s=packet["scope"]; p=packet["private"]
    need(set(t["live_hashes"])=={"qa5","root"},"final evidence requires BOTH independent live observations")
    src=file_ref(root,p["source_video"])
    sha_equal(p["source_video"]["sha256"],s["source_sha256"],"wrong original source bytes")
    q=probe(src)
    need(q["tb"]==Fraction(s["source_time_base"]) and
         q["pts"][s["first"]:s["last"]+1]==t["pts"],"actual original source PTS mismatch")
    normal=file_ref(root,p["normal_silent_pair"]); slow=file_ref(root,p["slow_silent_pair"])
    target=t["render_probe"]["size"]; expected=[]; source_rgb=[]
    mains=stream_rgb(t["files"]["master"],target)
    originals=stream_rgb(src,q["size"],s["first"],s["last"])
    try:
        for row in t["rows"]:
            orig=next(originals,None);rend=next(mains,None)
            need(orig is not None and rend is not None,"missing actual source/render frame")
            source_rgb.append(hashlib.sha256(orig).hexdigest())
            need(hashlib.sha256(rend).hexdigest()==row["captioned_render_rgb24_sha256"],
                 "actual local master frame differs")
            left=Image.frombytes("RGB",q["size"],orig)
            if left.size!=target:left=left.resize(target,Image.Resampling.LANCZOS)
            right=Image.frombytes("RGB",target,rend);both=Image.new("RGB",(target[0]*2,target[1]))
            both.paste(left,(0,0));both.paste(right,(target[0],0))
            expected.append(hashlib.sha256(both.tobytes()).hexdigest())
        need(next(originals,None) is None and next(mains,None) is None,"extra actual scene frames")
    finally:
        originals.close();mains.close()
    factor=Fraction(p["slow_factor"]);need(factor>1,"slow proof must be slowed")
    for path,f in ((normal,Fraction(1)),(slow,factor)):
        x=probe(path)
        need(x["silent"] and x["size"]==(target[0]*2,target[1])
             and x["elapsed"]==[v*f for v in t["render_probe"]["elapsed"]]
             and pixel_hashes(path)==expected,"private source/native whole-scene pair is not actual exact aligned RGB")
    spec=get_json(file_ref(root,p["source_scene_intent"]))
    shots,phases=source_spec(spec,s,len(q["pts"]))
    check_source_context(get_json(file_ref(root,p["source_context_evidence"])),s,spec,src,q,root,target)
    byord={row["ordinal"]:(row,w,srcsha) for row,w,srcsha in zip(t["rows"],t["world"],source_rgb)}
    phase=get_json(file_ref(root,p["phase_motion_evidence"]))
    need(phase["scene_id"]==s["scene_id"] and phase["source_sha256"]==s["source_sha256"]
         and phase["fresh_native_sha256"]==t["fresh"],"phase evidence not current remote candidate")
    ph=phase["rows"];need([x["ordinal"] for x in ph]==list(byord),"phase/motion evidence missing exact source ordinals")
    phase_byord={n:x for x in phases for n in range(x["first"],x["last"]+1)};plants={}
    for x in ph:
        n=x["ordinal"];need(all(x[k]==v for k,v in current_ref(n,byord).items()),"stale private phase evidence/old cloud data")
        srcphase=phase_byord[n];need(x["phase_id"]==srcphase["id"],"wrong canonical source phase")
        # Do not reset a plant at a descriptive phase boundary. Only a real
        # visible non-plant phase (or explicitly occluded observation) releases it.
        for k in ("source_visibility","action_state","contact_state","camera_state","prop_state"):
            need(isinstance(x[k],dict) and x[k],"missing structured phase evidence: "+k)
        actor_phase(x,byord[n][1],srcphase,plants,s)
    check_cuts(get_json(file_ref(root,p["cuts_continuity"])),s,t["fresh"],shots,byord)
    file_ref(root,p["recovery_plan"])
    auth=get_json(file_ref(root,p["remote_scope_authorization"]))
    need(auth["episode"]==s["episode"] and auth["scene_id"]==s["scene_id"] and
         auth["source_sha256"]==s["source_sha256"] and auth["recipe_manifest_sha256"]==packet["remote"]["recipe_manifest_sha256"]
         and auth["source_range"]==[s["first"],s["last"]] and auth["root_authorized_remote_candidate"] is True
         and auth.get("authorization_evidence"), "missing actual root-authorized remote scope; never backdate")
    file_ref(root,auth["authorization_evidence"])
    if packet["remote"]["artifact_protocol"]==SH_R5D_PROTOCOL:
        need(auth["authorization_evidence"]["sha256"]==SH_R5D_AUTH_SHA
             and auth.get("actual_authorization_utc")=="2026-12-31T01:57:20Z",
             "uniform SUPERHERO actual root pre-run scope evidence must match exact authorized hash/time")
    # Exact timestamps when actually available; otherwise a verified chronological
    # bounded interval. Never invent a precise historical signature time.
    exact=auth.get("actual_authorization_utc"); bounded=auth.get("actual_authorization_utc_interval")
    need(bool(exact) != bool(bounded), "provide actual exact timestamp OR verified bounded chronology")
    if bounded:
        need(isinstance(bounded,list) and len(bounded)==2 and auth.get("authorization_interval_evidence"), "authorization interval must be evidenced")
        file_ref(root,auth["authorization_interval_evidence"])
        low,high=map(utc,bounded);need(low<=high,"authorization interval reversed")
    else:low=high=utc(exact)
    need(high <= utc(t["run_created_utc"]),"ambiguous/late remote scope approval; cannot backdate")
    if auth.get("actual_user_intent_utc"):
        need(utc(auth["actual_user_intent_utc"])<=high,"user authorization follows remote scope")
    if s["scene_number"]>1:
        need(False,"later-scene remote final gate requires approved predecessor + inbound boundary chain; not implemented in scene-1 companion, retain canonical boundary gate")
    issue_rows=check_issues(get_json(file_ref(root,p["open_issue_register"])),s,t["fresh"],byord,root,packet)
    backup=p["editable_backup"]
    need(backup["status"] in ("distinct_private_equivalent_verified","not_available_explained"),
         "editable recovery status must be explicit")
    need(backup.get("explanation"),"editable backup limitations must be explained")
    if backup["status"]=="distinct_private_equivalent_verified":
        need(is_sha(backup["sha256"]) and backup["sha256"]!=t["fresh"] and backup.get("verification"),
             "cannot substitute old/local native as exact remote native")
    basis=digest({k:v for k,v in packet.items() if k!="reviews"})
    reviews=packet["reviews"];need({x["role"] for x in reviews}=={"qa5","root"} and len(reviews)==2,
                                   "both independent exact scene reviews required")
    rev_times={r["role"]:utc(r["reviewed_utc"]) for r in reviews}
    need(rev_times["root"]>=rev_times["qa5"],"root approval precedes QA5")
    for i in issue_rows:
        need(all(utc(x["reviewed_utc"])<=rev_times["qa5"] for x in i["retests"]),"scene reviewed before actual issue retest")
    catalog={k:p[k]["sha256"] for k in ("source_video","normal_silent_pair","slow_silent_pair",
        "phase_motion_evidence","source_scene_intent","source_context_evidence","cuts_continuity","open_issue_register","recovery_plan","remote_scope_authorization")}
    catalog.update({"remote_"+k:sha(v) for k,v in t["files"].items()})
    catalog["remote_job_log"]=packet["remote"]["job_log"]["sha256"]
    needs={1:{"source_scene_intent","source_context_evidence","source_video"},2:{"normal_silent_pair","remote_master"},
           3:{"remote_world"},4:{"remote_world","remote_receipt"},5:{"phase_motion_evidence"},
           6:{"remote_world","phase_motion_evidence"},7:{"source_scene_intent","source_context_evidence","phase_motion_evidence"},
           8:{"phase_motion_evidence"},9:{"cuts_continuity"},10:{"normal_silent_pair","slow_silent_pair","remote_preview"},
           11:{"open_issue_register","phase_motion_evidence"},12:{"remote_scope_authorization","open_issue_register"},
           13:{"remote_job_log","remote_receipt","recovery_plan"},14:{"remote_receipt"}}
    for rev in reviews:
        role=rev["role"]
        need(rev["reviewer_id"]==packet["reviewer_ids"][role] and rev["decision"]=="PASS"
             and rev["evidence_basis_sha256"]==basis and rev["live_observation_sha256"]==t["live_hashes"][role]
             and rev["fresh_native_sha256"]==t["fresh"],"stale or producer/self review")
        need(utc(t["live_observed_utc"][role])<=rev_times[role]<=datetime.now(timezone.utc),"review timestamp invalid")
        need(rev["method"] in ("real_player","decoded_sequential_plus_tracking") and rev["actual_normal_slow_and_chronology_review"] is True
             and rev.get("actual_context_chronology_review") is True
             and rev["open_issues"]==[] and rev.get("actual_preview_review") is True,"review lacks full actual motion/source/preview check")
        checks=rev["fourteen_canonical_checks"]
        need([x["number"] for x in checks]==list(range(1,15)),"canonical visual QA criteria not reviewed")
        for x in checks:
            n=x["number"];refs=x["evidence_refs"]
            need(refs and all(v["name"] in catalog and v["sha256"]==catalog[v["name"]] for v in refs)
                 and needs[n]<={v["name"] for v in refs},"canonical check not bound to current actual evidence")
            need(x["status"]=="PASS" or (x["status"]=="NA" and n in {6,14} and evidence_text(x.get("evidence_reason"))),
                 "arbitrary N/A/failed canonical check")
    return basis


def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("mode",choices=["technical","final"])
    ap.add_argument("--packet",required=True,type=Path)
    ap.add_argument("--root",required=True,type=Path)
    ap.add_argument("--live-observation",action="append",type=Path,required=True,
                    help="independent actual authorized connector capture; two for final")
    args=ap.parse_args()
    try:
        packet=get_json(args.packet)
        obs=[get_json(x) for x in args.live_observation]
        with tempfile.TemporaryDirectory(prefix="jax-remote-verify-") as d:
            t=tech(packet,args.root.resolve(),Path(d),obs)
            result={"status":"TECHNICAL_BYTE_AND_STRUCTURE_PASS_NOT_SOURCE_QA","fresh_native_sha256":t["fresh"],
                    "frames":len(t["rows"]),"observer_roles":sorted(t["live_hashes"])}
            if args.mode=="final":
                result.update(status="REMOTE_EVIDENCE_AND_DUAL_REVIEW_STRUCTURE_PASS",
                              evidence_basis_sha256=full_private(packet,args.root.resolve(),t))
            print(json.dumps(result,indent=2))
            print("Trust boundary: independent reviewers must genuinely obtain live connector observations and watch actual source/motion. This offline checker certifies neither identities nor visual quality.",file=sys.stderr)
        return 0
    except (Blocked, KeyError, TypeError, ValueError, OSError, zipfile.BadZipFile,
            subprocess.SubprocessError, StopIteration) as exc:
        print("BLOCKED:",str(exc),file=sys.stderr)
        return 2


if __name__=="__main__":
    raise SystemExit(main())
