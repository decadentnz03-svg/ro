import bpy,sys,argparse,json
from pathlib import Path
E=Path(__file__).resolve().parent;sys.path.insert(0,str(E));import direct,school_repair,snow_contact,common,reference_world,lighting
p=argparse.ArgumentParser();p.add_argument('--asset-root',type=Path);p.add_argument('--out',type=Path,required=True);a=p.parse_args(sys.argv[sys.argv.index('--')+1:])
if a.asset_root:
 for mod in (common,reference_world,lighting):mod.AS=a.asset_root.resolve()
bpy.ops.wm.read_factory_settings(use_empty=True);direct.M.clear();direct.school(True);school_repair.apply();proof=snow_contact.apply();a.out.parent.mkdir(parents=True,exist_ok=True);a.out.write_text(json.dumps(proof,indent=2));print('NATIVE_TABLE_SNOW',len(proof),max(i['snow_base_max_error_m'] for i in proof))
