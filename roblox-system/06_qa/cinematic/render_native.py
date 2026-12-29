"""Native entry point: same frozen build/pose adapter as full animatic.
No native frames without actual gate receipt produced by the successful current CI gate job.
"""
import sys,argparse,pathlib,importlib.util,os,subprocess
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from gate import *
from prop_capture import PropAudit
from prop_policy import verify_prop_evidence
import bpy
p=argparse.ArgumentParser()
for k in ['packet','receipt','review','source-root','out']:p.add_argument('--'+k,type=Path,required=True)
p.add_argument('--first',type=int,required=True);p.add_argument('--last',type=int,required=True);a=p.parse_args(sys.argv[sys.argv.index('--')+1:])
packet=a.packet.resolve();receipt=load(a.receipt);m=load(packet/'manifest.json');w=load(packet/'words.json');root=a.source_root.resolve();binding=receipt.get('binding',{})
# This check works in Blender Python (stdlib only). CI also independently recomputes all metrics in authorize.
if receipt.get('kind')!='authorized-native-v1' or receipt.get('status')!='PASS' or receipt.get('report',{}).get('pass') is not True or receipt.get('report',{}).get('errors') or not os.environ.get('GITHUB_RUN_ID') or str(receipt.get('gate_run_id'))!=os.environ['GITHUB_RUN_ID']:
 raise RuntimeError('Native render blocked: verified current CI authorization receipt required')
names={'manifest':'manifest.json','words':'words.json','telemetry':'telemetry.json','preview':'animatic.mp4','execution':'execution.json','world':'world.json','captions':'captions.srt'}
if binding.get('files')!={k:sha(packet/v) for k,v in names.items()} or receipt.get('review_sha256')!=sha(a.review):raise RuntimeError('Native render blocked: stale/missing actual packet or review')
gitsha=subprocess.check_output(['git','-C',str(root),'rev-parse','HEAD'],text=True).strip()
if gitsha!=binding['source']['commit']:raise RuntimeError('Native render blocked: source changed')
for name,v in binding['source']['files'].items():
 f=(root/name).resolve()
 if root not in f.parents or sha(f)!=v:raise RuntimeError('Native render blocked: changed approved source')
if receipt.get('policy_version')!=VERSION:raise RuntimeError('Native render blocked: old policy receipt')
prop_check=verify_prop_evidence(m,load(packet/'telemetry.json').get('prop_proof'),'animatic',range(1,m['frames']+1),Report())
if prop_check.errors:raise RuntimeError('Native render blocked: mandatory physical prop provenance missing')
if not 1<=a.first<=a.last<=m['frames']:raise RuntimeError('Incorrect native shard range')
adapter=(root/m['adapter']).resolve()
if root not in adapter.parents or m['adapter'] not in binding['source']['files']:raise RuntimeError('Native adapter not approved')
sp=importlib.util.spec_from_file_location('cinematic_episode_adapter',adapter);module=importlib.util.module_from_spec(sp);sys.path.insert(0,str(adapter.parent));sp.loader.exec_module(module)
scene=module.build(m)
if scene!=bpy.context.scene:raise RuntimeError('Native adapter did not return persistent scene')
scene.render.engine='BLENDER_EEVEE_NEXT';scene.render.resolution_x=1080;scene.render.resolution_y=1920;scene.render.resolution_percentage=100;scene.render.fps=24
# Original Kreelux final settings; no silent lowering to preview mode.
scene.eevee.taa_render_samples=16;scene.eevee.use_raytracing=True;scene.render.use_motion_blur=True
if hasattr(scene.render,'motion_blur_position'):scene.render.motion_blur_position='START'
if hasattr(scene.render,'use_lock_interface'):scene.render.use_lock_interface=True
if hasattr(scene.eevee,'volumetric_tile_size'):scene.eevee.volumetric_tile_size='8'
if hasattr(scene.eevee,'volumetric_samples'):scene.eevee.volumetric_samples=64
scene.render.image_settings.file_format='PNG';scene.render.use_overwrite=False;scene.render.use_placeholder=False;scene.render.use_persistent_data=True
props=PropAudit(m,root)
if props.catalog!=load(packet/'telemetry.json')['prop_proof']['catalog']:raise RuntimeError('Native render blocked: independent model catalog changed since approved preview')
out=a.out.resolve();out.mkdir(parents=True,exist_ok=False)
for f in range(a.first,a.last+1):
 scene.frame_set(f);module.pose(scene,f,at(m['beats'],f),at(m['shots'],f));bpy.context.view_layer.update()
 if bpy.context.scene!=scene:raise RuntimeError('Native adapter recreated scene')
 props.scan(scene,f)
 scene.render.filepath=str(out/('f_%06d.png'%f));bpy.ops.render.render(write_still=True)
 if not (out/('f_%06d.png'%f)).is_file():raise RuntimeError('Missing actual native frame')
write(out/'native-shard.json',dict(source_commit=gitsha,receipt_sha256=sha(a.receipt),first=a.first,last=a.last,frames=a.last-a.first+1,fps=24,resolution=[1080,1920],engine=scene.render.engine,prop_proof=props.finish('native-shard',range(a.first,a.last+1),require_all=False),sha256_frames={str(f):sha(out/('f_%06d.png'%f)) for f in range(a.first,a.last+1)}))
