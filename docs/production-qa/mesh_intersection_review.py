#!/usr/bin/env python3
"""Read-only Blender mesh intersection candidate scan, NOT a visual/collision PASS."""
import argparse
import hashlib
import json
import math
import sys
from itertools import product
from fractions import Fraction
from pathlib import Path

import bpy
from mathutils.bvhtree import BVHTree


def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(",", ":"),
                                    ensure_ascii=False).encode()).hexdigest()


def cast_fingerprint(objects):
    """Rest asset geometry/hierarchy/bone identity; exclude animated object/pose transforms."""
    records = []
    for obj in sorted(objects, key=lambda o: o.name):
        row = {"name": obj.name, "type": obj.type,
               "parent": obj.parent.name if obj.parent else None, "parent_type": obj.parent_type,
               "parent_bone": obj.parent_bone,
               "modifiers": [(m.name, m.type, getattr(getattr(m, "object", None), "name", None))
                             for m in obj.modifiers],
               "material_slots": [s.material.name if s.material else None for s in obj.material_slots]}
        if obj.type == "MESH":
            row["rest_mesh"] = digest({"vertices": [tuple(v.co) for v in obj.data.vertices],
                                       "polygons": [tuple(p.vertices) for p in obj.data.polygons]})
        elif obj.type == "ARMATURE":
            row["rest_bones"] = [{"name": b.name, "parent": b.parent.name if b.parent else None,
                                   "matrix_local": [list(r) for r in b.matrix_local]}
                                  for b in sorted(obj.data.bones, key=lambda b: b.name)]
        records.append(row)
    return digest(records)


def cast_registry_fingerprint(actor, objects):
    return digest({"id": actor["id"], "name": actor["name"], "root": actor["root"],
                   "asset_version": actor["asset_version"], "appearance_variant": actor["appearance_variant"],
                   "rest_identity": cast_fingerprint(objects)})


def evaluated_surface(obj, depsgraph):
    """World-space evaluated triangle surface + AABB; no saved scene mutations."""
    ev = obj.evaluated_get(depsgraph)
    mesh = ev.to_mesh()
    try:
        mesh.calc_loop_triangles()
        if not mesh.vertices or not mesh.loop_triangles:
            return None
        vertices = [ev.matrix_world @ v.co for v in mesh.vertices]
        tris = [tuple(t.vertices) for t in mesh.loop_triangles]
        bounds = tuple((min(v[i] for v in vertices), max(v[i] for v in vertices)) for i in range(3))
        return bounds, BVHTree.FromPolygons(vertices, tris, all_triangles=True, epsilon=0.0)
    finally:
        ev.to_mesh_clear()


def overlaps(a, b):
    return all(x[0] <= y[1] and y[0] <= x[1] for x, y in zip(a, b))


def contains(outer, inner):
    return all(x[0] <= y[0] and y[1] <= x[1] for x, y in zip(outer, inner))


def inspect(config):
    scene = bpy.context.scene
    warnings, casts, hits = [], [], []
    claimed_objects, claimed_ids, claimed_roots = {}, set(), set()
    actor_meshes, obstacles, allowed = [], {}, {}
    mode = config["mode"]
    if mode not in ("SHOT", "SYNTHETIC_TEST"):
        raise ValueError("mode must be SHOT or SYNTHETIC_TEST")
    for field in ("episode_id", "shot_id", "progress"):
        if not isinstance(config[field], str) or not config[field].strip():
            raise ValueError(f"missing {field}")
    samples = config["samples"]
    sample_ids = {s["id"] for s in samples}
    if not samples or len(sample_ids) != len(samples):
        raise ValueError("nonempty unique sample IDs required")
    for sample in samples:
        if type(sample["frame"]) is not int or not math.isfinite(sample["subframe"]) or not 0 <= sample["subframe"] < 1:
            raise ValueError("sample needs integer frame and subframe in [0,1)")
        if mode == "SHOT":
            if (type(sample["source_ordinal"]) is not int or sample["source_ordinal"] < 0
                    or type(sample["source_pts"]) is not int or Fraction(sample["source_elapsed"]) < 0):
                raise ValueError("real SHOT sample needs source ordinal/PTS/elapsed dated from exact source")
    def warn(code, **detail):
        warnings.append({"code": code, **detail})

    for a in config["actors"]:
        actor_id, root_name = a["id"], a["root"]
        if not all(isinstance(a[k], str) and a[k].strip()
                   for k in ("id", "name", "root", "asset_version", "appearance_variant")):
            raise ValueError("actor needs stable ID/name/root/asset_version/appearance_variant")
        ident = {"actor_id": actor_id, "actor_name": a["name"]}
        if actor_id in claimed_ids:
            warn("DUPLICATE_ACTOR_ID", **ident)
        if root_name in claimed_roots:
            warn("DUPLICATE_ACTOR_ROOT", **ident, root=root_name)
        claimed_ids.add(actor_id)
        claimed_roots.add(root_name)
        names = a["objects"]
        if root_name not in names or len(names) != len(set(names)):
            warn("CAST_OBJECT_LIST_INCOMPLETE_OR_DUPLICATE", **ident)
        objects = []
        for name in sorted(set(names)):
            obj = scene.objects.get(name)
            if not obj:
                warn("CAST_OBJECT_MISSING", **ident, object=name)
                continue
            if name in claimed_objects and claimed_objects[name] != actor_id:
                warn("CAST_OBJECT_SHARED_BETWEEN_ACTORS", **ident, object=name, other=claimed_objects[name])
            claimed_objects[name] = actor_id
            objects.append(obj)
            if obj.type == "MESH":
                actor_meshes.append((a, obj))
        root = scene.objects.get(root_name)
        # Optional native property only if already present; never write one into the rig.
        if root is not None and "qa_actor_id" in root and str(root["qa_actor_id"]) != actor_id:
            warn("NATIVE_ACTOR_ID_MISMATCH", **ident, root=root_name)
        fp = cast_registry_fingerprint(a, objects)
        exp = a.get("expected_fingerprint")
        if not exp:
            warn("CAST_BASELINE_NOT_LOCKED", **ident)
        elif fp != exp:
            warn("CAST_FINGERPRINT_CHANGED", **ident, expected=exp, observed=fp)
        casts.append({**ident, "root": root_name, "asset_version": a["asset_version"],
                      "appearance_variant": a["appearance_variant"], "observed_fingerprint": fp,
                      "expected_fingerprint": exp, "objects": sorted(set(names))})
    if not actor_meshes:
        warn("NO_CAST_MESHES_CONFIGURED")

    for o in config["obstacles"]:
        name, kind = o["object"], o["kind"]
        obj = scene.objects.get(name)
        if not obj or obj.type != "MESH" or kind not in ("architecture", "small_prop", "other_prop"):
            warn("BAD_OR_MISSING_OBSTACLE", object=name)
            continue
        if name in claimed_objects:
            warn("OBSTACLE_IS_CAST_OBJECT", object=name)
            continue
        if name in obstacles:
            warn("DUPLICATE_OBSTACLE", object=name)
            continue
        obstacles[name] = (o, obj)
    if not obstacles:
        warn("NO_OBSTACLES_CONFIGURED")

    for entry in config.get("intentional_prop_overlaps", []):
        obstacle = entry["obstacle"]
        registered = obstacles.get(obstacle)
        named_actor_mesh = any(a["id"] == entry["actor_id"] and obj.name == entry["actor_mesh"]
                               for a, obj in actor_meshes)
        ids = entry["sample_ids"]
        valid = (registered and registered[0]["kind"] == "small_prop" and named_actor_mesh
                 and ids and set(ids) <= sample_ids and entry["reason"].strip() and entry["source_evidence"].strip())
        if not valid:
            warn("INVALID_INTENTIONAL_PROP_ALLOWLIST", entry=entry)
            continue
        for sample_id in ids:
            key = (entry["actor_id"], entry["actor_mesh"], obstacle, sample_id)
            if key in allowed:
                warn("DUPLICATE_ALLOWLIST_ENTRY", entry=entry)
            allowed[key] = entry

    old_frame, old_sub = scene.frame_current, scene.frame_subframe
    try:
        for sample in samples:
            scene.frame_set(sample["frame"], subframe=sample["subframe"])
            dg = bpy.context.evaluated_depsgraph_get()
            cache = {}
            def surface(obj):
                if obj.name not in cache:
                    cache[obj.name] = evaluated_surface(obj, dg)
                    if cache[obj.name] is None:
                        warn("EMPTY_EVALUATED_MESH", object=obj.name, sample=sample["id"])
                return cache[obj.name]
            for ((a, mesh), (o, obstacle)) in product(actor_meshes, obstacles.values()):
                actor_surface, obstacle_surface = surface(mesh), surface(obstacle)
                if not actor_surface or not obstacle_surface:
                    continue
                ab, av = actor_surface
                ob, ov = obstacle_surface
                if not overlaps(ab, ob):
                    continue
                pairs = av.overlap(ov)
                # Surface-only BVH can miss containment. Treat AABB containment of a
                # user-marked closed SOLID (not a hollow building shell) as a review hint.
                contained = bool(o.get("closed_solid", False) and contains(ob, ab))
                if not pairs and not contained:
                    continue
                intent = allowed.get((a["id"], mesh.name, obstacle.name, sample["id"]))
                hits.append({"episode_id": config["episode_id"], "shot_id": config["shot_id"],
                             "progress": config["progress"], **sample, "actor_id": a["id"], "actor_name": a["name"],
                             "actor_mesh": mesh.name, "obstacle": obstacle.name, "obstacle_kind": o["kind"],
                             "surface_overlap_pairs": len(pairs), "solid_bbox_containment_hint": contained,
                             "actor_hide_render": bool(mesh.hide_render), "obstacle_hide_render": bool(obstacle.hide_render),
                             "disposition": ("INTENTIONAL_SMALL_PROP_CANDIDATE_CHECK_SOURCE" if intent
                                             else "INTERSECTION_CANDIDATE_REVIEW"),
                             "declared_intent": intent})
    finally:
        scene.frame_set(old_frame, subframe=old_sub)
    return {"mode": mode, "episode_id": config["episode_id"], "shot_id": config["shot_id"],
            "progress": config["progress"], "blender": bpy.app.version_string,
            "samples": samples, "cast_identity": casts, "warnings": warnings,
            "candidates": hits, "report_status": "REVIEW_REQUIRED" if warnings or hits else "NO_CANDIDATES_IN_LISTED_SAMPLES",
            "not_visual_pass": True,
            "limitations": [
                "Conservative surface BVH/AABB hints; touching, nested bounds and marked prop grip can be intentional. Never auto-pass or auto-fix.",
                "Only explicit cast meshes, explicit obstacles and sampled frames are scanned; not continuous collision physics or complete geometry/instance/visibility verification.",
                "Closed-solid bounds can overflag; surface overlap may miss containment, occlusion or unlisted/instance-only meshes.",
                "Rest fingerprint detects named object/hierarchy/rest mesh/bone/slot identity, not all material nodes, joint-empty animated/rest distinctions, or visual appearance.",
                "QA5 and root must inspect actual source/render, confirm cast registry, exact PTS, face visibility, contact and trajectory. Synthetic test report is not real production proof."
            ]}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--config", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args(sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else [])
    report = inspect(json.loads(args.config.read_text(encoding="utf-8")))
    with args.output.open("x", encoding="utf-8") as out:
        out.write(json.dumps(report, indent=2, ensure_ascii=False)+"\n")
    print(f"{report['report_status']}: {len(report['candidates'])} candidates, {len(report['warnings'])} identity/config warnings; NOT a visual PASS")


if __name__ == "__main__":
    main()
