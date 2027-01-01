"""Strict raw measured actual provider part-level differences for exact n346; no image admission."""
import json,gzip,hashlib,sys,math
from pathlib import Path
plan,local,actual,stock,prior,output=map(Path,sys.argv[1:]);H=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest();p=json.loads(plan.read_text());L=json.loads(gzip.decompress(local.read_bytes()));A=json.loads(gzip.decompress(actual.read_bytes()));S=json.loads(stock.read_text());P=json.loads(prior.read_text())
assert H(local)==p['local_DOG03_decomposition_sha256'] and H(prior)==p['previous_actual_provider_snapshot_sha256']
assert A['native_sha256']==L['native_sha256']==S['native_sha256']==P['native_sha256']==p['native_sha256'] and A['inventory_sha256']==L['inventory_sha256']==S['inventory_sha256'] and A['stock_sha256']==H(stock)and A['stock_DOG03_digest']==S['frames']['346']['fixed']['cast']['DOG03']and L['stock_DOG03_digest']==p['previous_local_DOG03_digest']
assert (A['n'],A['F'],A['PTS'],A['camera'])==(L['n'],L['F'],L['PTS'],L['camera'])==(346,692,177152,'S03 03 · echter Hund schläft auf Jax')
assert set(A['parts'])==set(L['parts'])and len(A['parts'])==93
def differences(a,z,px=()):
 if a==z:return []
 if isinstance(a,dict)and isinstance(z,dict):return [y for k in sorted(a.keys()|z.keys())for y in differences(a.get(k),z.get(k),px+(k,))]
 if isinstance(a,list)and isinstance(z,list)and len(a)==len(z):return [y for i,(v,w) in enumerate(zip(a,z))for y in differences(v,w,px+(i,))]
 return [{'field':list(px),'local':a,'provider':z,'abs_delta':abs(float(a)-float(z))if type(a)in [int,float]and type(z)in [int,float]else None}]
def rawvec(a,z):
 if a is None or z is None:return {'shape_same':a==z,'changed_components':0,'max_abs_delta':0 if a==z else None}
 if len(a)!=len(z)or any(len(x)!=len(y)for x,y in zip(a,z)):return {'shape_same':False,'changed_components':None,'max_abs_delta':None}
 d=[abs(x-y)for a0,z0 in zip(a,z)for x,y in zip(a0,z0)if x!=y];return {'shape_same':True,'changed_components':len(d),'max_abs_delta':max(d,default=0),'mean_abs_delta_changed':sum(d)/len(d)if d else 0}
parts=[]
for n in sorted(A['parts']):
 a=L['parts'][n];z=A['parts'][n];assert a['object']==z['object'];st=differences(a['stock_state'],z['stock_state'])
 g=a.get('eval_mesh');w=z.get('eval_mesh');mesh=None
 if g is not None or w is not None:
  assert g is not None and w is not None
  mesh={'topology_exact':g['polygons']==w['polygons'],'verts':rawvec(g['vertices'],w['vertices']),'uv':rawvec(g['UV'],w['UV'])}
 matrix=rawvec(a['actual_unrounded_world'],z['actual_unrounded_world'])
 if st or matrix['changed_components']or (mesh and (not mesh['topology_exact']or mesh['verts']['changed_components']or mesh['uv']['changed_components'])):
  parts.append({'part_id':n,'object':a['object'],'state_digest_local':a['state_digest'],'state_digest_provider':z['state_digest'],'stock_field_differences':st,'world_matrix_raw':matrix,'mesh':mesh,'modifiers':a['modifiers']})
# Full explicit prior provider snapshot differences: no generic skip. Old/current actual raw and exactly determined whole cast digest comparison.
static=differences(P,S)
fixed_only=[x for x in static if x['field']!=['frames','346','fixed','cast','DOG03']]
out={'schema':1,'status':'MEASURED_PROVIDER_DOG03_STATE_NO_RENDER','native_sha256':p['native_sha256'],'previous_actual_stock_sha256':H(prior),'current_actual_stock_sha256':H(stock),'previous_actual_DOG03_digest':p['previous_actual_DOG03_digest'],'local_DOG03_digest':L['stock_DOG03_digest'],'current_actual_DOG03_digest':A['stock_DOG03_digest'],'local_raw_sha256':H(local),'current_actual_raw_sha256':H(actual),'source_n':346,'source_F':692,'source_pts':177152,'part_count':93,'changed_part_count':len(parts),'changed_parts':parts,'actual_provider_snapshot_differences':static,'other_actual_stock_fields_changed':fixed_only,'scope':'Real exact native and genuine stock raw object state; measured all numeric/topology/UV differences. No visual render, no stock or review approval, no tolerance assumed.'}
output.write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n');print('Actual DOG03 digest',A['stock_DOG03_digest'],'changed parts',len(parts),'other actual stock fields',len(fixed_only),flush=True)
for r in parts:print(r['object'],[d['field']for d in r['stock_field_differences']],r['world_matrix_raw'],r['mesh'],flush=True)
