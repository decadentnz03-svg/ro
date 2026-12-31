import bpy as b,json,hashlib
from pathlib import Path
O=Path(__file__).parent; R=O.parents[1]; F=Path(b.data.filepath);h=lambda p:hashlib.file_digest(open(p,'rb'),'sha256').hexdigest();old=h(F);assert old==__import__('os').environ['NATIVE_CAST_INPUT_SHA256']
P=json.load(open(O/'native/actual-recovered-native-cast-rig-misc.json'))
for actor,tex in [('Jax','jax-source-black-native-uv-zipper.png'),('Brother','brother-source-native-torso-print-fourlines.png')]:
 m=b.data.objects[actor+' | Torso'].active_material; Ns=[n for n in m.node_tree.nodes if n.type=='TEX_IMAGE'];assert len(Ns)==1;im=b.data.images.load(str(O/'textures'/tex));im.pack();im.use_fake_user=True;Ns[0].image=im
for n in ['Jax','Brother','Mom','EdgeMover']:
 for part in ('Torso','Head','Left Arm','Right Arm','Left Leg','Right Leg'):
  j=b.data.objects[n+' '+part];m=b.data.objects[n+' | '+part];ref=next(x for x in P['other_actual_native_body_fingerprints'][n] if x['joint']==part);q=hashlib.sha256(json.dumps([[round(float(v),7) for v in w.co] for w in m.data.vertices],sort_keys=True,separators=(',',':')).encode()).hexdigest();assert j.parent==b.data.objects[n] and m.parent==j and q==ref['mesh_digest']
for im in P['actual_original_packed_Misc']:assert b.data.images.get(im) and b.data.images[im].packed_file and b.data.images[im].use_fake_user
assert len(b.data.objects['DAD | R6'].data.bones)==9 and h(F)==old
out=O/'native/WHOLEHOUSE-recovery-native-cast-preflight-wardrobe-corrected.blend';b.context.preferences.filepaths.save_version=0;b.ops.wm.save_as_mainfile(filepath=str(out),compress=True)
(O/'native/actual-recovered-wardrobe-repair.json').write_text(json.dumps({'before_actual_native_sha256':old,'new_actual_native_sha256':h(out),'source_exact_f0253_sha256':h(R/'source/context-native-1080/f0253.png'),'source_recovered_native_body_and_Misc_unchanged':True,'actual_uv_input_hashes':{x:h(O/'textures'/x) for x in ['jax-source-black-native-uv-zipper.png','brother-source-native-torso-print-fourlines.png']},'correction':'source existing front atlas center zipper replaces drawstrings, Brother four-line source torso print; original native mesh/pivots/rig/Misc unchanged'},indent=2));print('ACTUAL corrected native wardrobe saved',h(out),flush=True)
