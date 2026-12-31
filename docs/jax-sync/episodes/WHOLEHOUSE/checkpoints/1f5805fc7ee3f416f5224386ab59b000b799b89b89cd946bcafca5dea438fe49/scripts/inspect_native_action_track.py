"""Actual native authored solver witness, before render. Quantities are diagnostic, not approval or source visual parity."""
import json,math,sys,hashlib
from pathlib import Path
import numpy as np
O=Path(__file__).parent;tag=sys.argv[1] if len(sys.argv)>1 else 'A';p=O/'evidence'/f'actual-native-action-contact-camera-track-{tag}.json';d=json.load(open(p));rows=d['actual_rows'];assert len(rows)==369;report={}
for role in ['Dad','Jax']:
 active=[];last=None;bad=[];jump=[];primary=[];secondary=[]
 for r in rows:
  n=r['ordinal'];q=r['native_physical'].get(role)
  if not q or 'primary_stance' not in q:continue
  active.append(n);s=q['primary_stance'];a=q[s.lower()];opp=q['left' if s=='Right' else 'right'];primary.append((n,a['true_min_evaluated_sole_gap_m'],a['actual_plant_xy_drift_m']));secondary.append((n,opp['true_min_evaluated_sole_gap_m']))
  if last and n==last[0]+1:jump.append((n,math.dist(q['root_world'],last[1])))
  last=(n,q['root_world'])
  if abs(a['true_min_evaluated_sole_gap_m'])>.002 or a['actual_plant_xy_drift_m']>.006 or opp['true_min_evaluated_sole_gap_m']<-.004:bad.append((n,a,opp))
 report[role]={'active_source_physical_ordinals':len(active),'native_primary_max_abs_gap_m':max(abs(v[1]) for v in primary),'native_primary_max_world_anchor_drift_m':max(v[2] for v in primary),'native_secondary_min_gap_m':min(v[1] for v in secondary),'native_max_frame_world_root_displacement_m':max(jump,key=lambda x:x[1]) if jump else None,'native_diagnostic_bad_frames':[(v[0],v[1]['true_min_evaluated_sole_gap_m'],v[1]['actual_plant_xy_drift_m'],v[2]['true_min_evaluated_sole_gap_m']) for v in bad]}
held=[r['held_dad'] for r in rows if 'held_dad' in r];report['native_early_Dad_held_palm_box_gap_bounds_m']=[min(min(q['native_held_box_bottom_minus_palm_top_m']) for q in held),max(max(q['native_held_box_bottom_minus_palm_top_m']) for q in held)]
carry=[r['actual_house'] for r in rows if r['ordinal']>=165];report['native_true_house_palm_support_gap_bounds_m']=[min(min(q['native_support_gap_m']) for q in carry),max(max(q['native_support_gap_m']) for q in carry)]
co=[r['cooking'] for r in rows if 'cooking' in r];report['native_cook_handle_gap_max_m']=max(q['actual_hand_prop_handle_gap_m'] for q in co);report['actual_checkpoint_sha256']=d['actual_native_checkpoint_sha256'];report['status']='Native candidate motion diagnostic only, independent actual full source/render playback still required.';outfile=O/'evidence'/f'{tag}-native-action-contact-diagnostics.json';outfile.write_text(json.dumps(report,indent=2));print(json.dumps(report,indent=2))
